from __future__ import annotations

import json
import os
import threading
from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import Any, Literal

from src.conversion.conversion_outcome import (
    ConversionStepResult,
    ResourceOutcomeTracker,
)
from src.conversion.diagnostics import DiagnosticCollector
from src.conversion.gamemaker_json import decode_gamemaker_json
from src.conversion.generated_paths import generated_subfolder_path
from src.conversion.json_values import JsonObject
from src.conversion.manifest_resources import DeclaredResource
from src.conversion.project_manifest import GameMakerProjectManifest
from src.conversion.project_source_paths import (
    ProjectSourcePathError,
    ResolvedProjectSourcePath,
    resolve_project_filesystem_source_path,
    resolve_project_sidecar_source_path,
    resolve_project_source_path,
    validate_project_resource_source_path,
)
from src.conversion.resource_parent_metadata import (
    parse_gamemaker_resource_parent_metadata,
)
from src.conversion.type_defs import (
    ConversionRunning,
    LogCallback,
    ProgressCallback,
    StrPath,
)
from src.localization import get_localized


class BaseConverter(ABC):
    """Base class for all GM2Godot converters."""

    def __init__(self, gm_project_path: StrPath, godot_project_path: StrPath,
                 log_callback: LogCallback = print, progress_callback: ProgressCallback | None = None,
                 conversion_running: ConversionRunning | None = None,
                 update_log_callback: LogCallback | None = None, compact_logging: bool = False,
                 max_workers: int | None = None,
                 diagnostics: DiagnosticCollector | None = None) -> None:
        self.gm_project_path = os.fspath(gm_project_path)
        self.godot_project_path = os.fspath(godot_project_path)
        self.log_callback: LogCallback = log_callback
        self.progress_callback = progress_callback
        self.conversion_running: ConversionRunning = conversion_running or (lambda: True)
        self.update_log_callback: LogCallback = update_log_callback or log_callback
        self.compact_logging = compact_logging
        self.max_workers = max_workers or os.cpu_count() or 1
        self.diagnostics = diagnostics
        self._lock = threading.Lock()
        self._resource_outcomes = ResourceOutcomeTracker()

    def _reset_resource_outcomes(self) -> None:
        """Start a fresh resource-outcome run for a reusable converter."""
        with self._lock:
            self._resource_outcomes = ResourceOutcomeTracker()

    def _resource_requested(self, key: str) -> None:
        """Record a resource selected for this converter run."""
        with self._lock:
            self._resource_outcomes.request(key)

    def _resource_started(self, key: str) -> None:
        """Record the start of a requested resource conversion."""
        with self._lock:
            self._resource_outcomes.start(key)

    def _resource_completed(self, key: str) -> None:
        """Record a successfully completed resource conversion."""
        with self._lock:
            self._resource_outcomes.complete(key)

    def _resource_skipped(self, key: str) -> None:
        """Record a requested resource that produced no converted output."""
        with self._lock:
            self._resource_outcomes.skip(key)

    def _resource_failed(self, key: str) -> None:
        """Record a resource conversion that failed."""
        with self._lock:
            self._resource_outcomes.fail(key)

    def _conversion_step_result(
        self,
        cancelled: bool | None = None,
        finalize_unfinished_as: Literal["skipped", "failed"] | None = "skipped",
    ) -> ConversionStepResult:
        """Return this converter's resource counts and cancellation state."""
        was_cancelled = (
            not self.conversion_running()
            if cancelled is None
            else cancelled
        )
        with self._lock:
            resources = self._resource_outcomes.counts(
                finalize_unfinished_as=finalize_unfinished_as,
            )
        return ConversionStepResult(resources=resources, cancelled=was_cancelled)

    def conversion_step_result(
        self,
        cancelled: bool | None = None,
        finalize_unfinished_as: Literal["skipped", "failed"] | None = "skipped",
    ) -> ConversionStepResult:
        """Expose resource outcomes after a legacy ``convert_all()`` call."""
        return self._conversion_step_result(
            cancelled=cancelled,
            finalize_unfinished_as=finalize_unfinished_as,
        )

    def _safe_log(self, message: str) -> None:
        """Thread-safe wrapper for log_callback. Use in multi-threaded converters."""
        with self._lock:
            if self.diagnostics is not None:
                self.diagnostics.add_from_log_message(message)
            self.log_callback(message)

    def _safe_progress(self, value: int | float) -> None:
        """Thread-safe wrapper for progress_callback. Use in multi-threaded converters."""
        with self._lock:
            if self.progress_callback:
                self.progress_callback(value)

    def _resolve_project_source(
        self,
        source_path: str,
        *,
        owner_source_path: StrPath | None = None,
        resource: str | None = None,
        resource_type: str | None = None,
        field: str | None = None,
    ) -> ResolvedProjectSourcePath | None:
        """Resolve metadata-owned input and report a structured rejection."""
        try:
            if owner_source_path is None:
                return resolve_project_source_path(
                    self.gm_project_path,
                    source_path,
                )
            return resolve_project_sidecar_source_path(
                self.gm_project_path,
                owner_source_path,
                source_path,
            )
        except ProjectSourcePathError as exc:
            self._report_source_path_rejection(
                source_path,
                exc,
                owner_source_path=owner_source_path,
                resource=resource,
                resource_type=resource_type,
                field=field,
            )
            return None

    def _resolve_discovered_project_source(
        self,
        filesystem_path: StrPath,
        *,
        owner_source_path: StrPath | None = None,
        resource: str | None = None,
        resource_type: str | None = None,
        field: str | None = None,
    ) -> ResolvedProjectSourcePath | None:
        """Revalidate a disk-scan candidate before any source-side access."""
        try:
            return resolve_project_filesystem_source_path(
                self.gm_project_path,
                filesystem_path,
            )
        except ProjectSourcePathError as exc:
            self._report_source_path_rejection(
                os.fspath(filesystem_path),
                exc,
                owner_source_path=owner_source_path,
                resource=resource,
                resource_type=resource_type,
                field=field,
            )
            return None

    def _resource_directories(
        self,
        root: ResolvedProjectSourcePath,
        resource_type: Literal["font", "note", "shader", "sound"],
    ) -> Iterator[tuple[ResolvedProjectSourcePath, list[ResolvedProjectSourcePath]]]:
        """Walk in sorted depth-first order. Each scanner supplies the contained children to visit."""
        pending = [root]
        visited: set[str] = set()
        while pending:
            directory = pending.pop()
            # Fonts validate the root and each child on discovery. The other scanners
            # also recheck a queued directory immediately before processing it.
            if resource_type != "font":
                resolved = self._resolve_discovered_project_source(
                    directory.filesystem_path,
                    owner_source_path=directory.source_path,
                    resource=None if resource_type == "note" else os.path.basename(directory.source_path),
                    resource_type=resource_type,
                    field=f"discovered {resource_type} directory",
                )
                if resolved is None or not os.path.isdir(resolved.filesystem_path):
                    continue
                directory = resolved
            canonical = os.path.normcase(os.path.realpath(directory.filesystem_path))
            if canonical in visited:
                continue
            visited.add(canonical)
            children: list[ResolvedProjectSourcePath] = []
            yield directory, children
            pending.extend(reversed(children))

    def _disk_metadata_file(
        self,
        entry: os.DirEntry[str],
        directory: ResolvedProjectSourcePath,
        children: list[ResolvedProjectSourcePath],
        resource_type: Literal["font", "sound"],
        *,
        sidecar_extensions: tuple[str, ...] = (),
    ) -> str | None:
        """Classify a font or sound candidate only after resolving its source boundary."""
        filename = entry.name
        lower = filename.casefold()
        metadata = lower.endswith(".yy") and not lower.endswith(".old.yy")
        try:
            is_directory = entry.is_dir(follow_symlinks=False)
            is_link = entry.is_symlink()
        except OSError:
            return None
        # A bundled font is checked when its owning YY references it.
        if not metadata:
            if not (is_link or is_directory):
                return None
            if is_link and lower.endswith(sidecar_extensions):
                return None
        resource = os.path.splitext(filename)[0] if metadata else filename
        if resource_type == "font":
            field = "discovered font .yy" if metadata else "discovered font directory"
        else:
            field = "discovered .yy" if metadata else "discovered sound entry"
        resolved = self._resolve_discovered_project_source(
            entry.path, owner_source_path=directory.source_path,
            resource=resource, resource_type=resource_type, field=field,
        )
        if resolved is None:
            return None
        if os.path.isdir(resolved.filesystem_path):
            # Reject escaping links above, and never descend through directory links.
            if not is_link and not (metadata and resource_type == "font"):
                children.append(resolved)
            return None
        if not metadata or not os.path.isfile(resolved.filesystem_path):
            return None
        if not self._source_has_resource_kind(
            resolved, resource_type + "s", resource_type=resource_type,
            rejected_path=entry.path, owner_source_path=directory.source_path, resource=resource, field=field,
        ):
            return None
        return resolved.filesystem_path

    def _source_has_resource_kind(
        self,
        resolved: ResolvedProjectSourcePath,
        resource_kind: str,
        *,
        resource_type: str,
        rejected_path: str,
        owner_source_path: StrPath | None,
        resource: str,
        field: str | None,
    ) -> bool:
        # A converter can also resolve other families, e.g. a tileset's sprite.
        try:
            validate_project_resource_source_path(resolved, resource_kind)
            return True
        except ProjectSourcePathError as error:
            self._report_source_path_rejection(
                rejected_path, error, owner_source_path=owner_source_path,
                resource=resource, resource_type=resource_type, field=field,
            )
            return False

    def _resolve_declared_metadata(
        self, resource_type: Literal["font", "note", "object", "shader", "sound"], resource: DeclaredResource,
    ) -> tuple[ResolvedProjectSourcePath | None, str]:
        """Return a usable .yy or the reason this candidate failed.

        A converter can try another declaration before reporting an unavailable asset.
        Path rejections are always reported immediately.
        """
        if resource.source_path is None:
            return None, "its manifest source path was rejected"
        resolved = self._resolve_project_source(
            resource.source_path, owner_source_path=resource.owner_source_path, resource=resource.name,
            resource_type=resource_type, field=resource.manifest_field,
        )
        if resolved is None:
            return None, "its manifest source path is unavailable"

        owner = resource.owner_source_path
        field = resource.manifest_field
        if resource_type == "object":
            owner = owner or self.gm_project_path
            field = field or "object.yy"
        family = resource_type + "s"
        if not self._source_has_resource_kind(
            resolved, family, resource_type=resource_type, rejected_path=resource.source_path,
            owner_source_path=owner, resource=resource.name, field=field,
        ):
            if resource_type == "font":
                return None, "its manifest source path was rejected"
            if resource_type == "object":
                return None, "its manifest source path is unavailable"
            reason = f"its manifest source path is outside the {family} resource family"
            if resource_type != "sound":
                reason += " or is not .yy metadata"
            return None, reason
        if not os.path.isfile(resolved.filesystem_path):
            return None, f"metadata is missing at {resolved.source_path!r}"
        return resolved, ""

    def _report_unavailable_resource(self, resource_type: str, resource: DeclaredResource, *, reason: str) -> None:
        message = f"Warning: Skipping manifest-declared GameMaker {resource_type} {resource.name!r} because {reason}."
        if self.diagnostics is not None:
            workaround = {
                "note": (
                    "Restore the declared GameMaker note .yy metadata and its companion .txt file "
                    "inside the project root, or remove the stale YYP declaration."
                ),
                "shader": (
                    "Restore the declared GameMaker shader .yy metadata and at least one .vsh or .fsh "
                    "stage inside the project root, or remove the stale YYP declaration."
                ),
            }.get(
                resource_type,
                f"Restore the declared GameMaker {resource_type} .yy metadata inside the project root "
                "or remove the stale YYP declaration.",
            )
            self.diagnostics.add(
                "warning", f"GM2GD-{resource_type.upper()}-SOURCE-UNAVAILABLE", message,
                source_path=self._diagnostic_source_path(resource.owner_source_path),
                resource=resource.name, resource_type=resource_type,
                manifest_entry=resource.manifest_field, workaround=workaround,
            )
        self._safe_log(message)

    def _report_source_path_rejection(
        self,
        rejected_path: str,
        error: ProjectSourcePathError,
        *,
        owner_source_path: StrPath | None,
        resource: str | None,
        resource_type: str | None,
        field: str | None,
    ) -> None:
        owner_label = (
            os.fspath(owner_source_path)
            if owner_source_path is not None
            else "the selected GameMaker project"
        )
        field_label = f" field {field}" if field else ""
        message = (
            "Warning: Rejected GameMaker source path "
            f"{rejected_path!r} from {owner_label}{field_label}: {error}"
        )
        diagnostic_owner = self._diagnostic_source_path(owner_source_path)
        with self._lock:
            if self.diagnostics is not None:
                self.diagnostics.add(
                    "warning",
                    "GM2GD-SOURCE-PATH-REJECTED",
                    message,
                    source_path=diagnostic_owner,
                    resource=resource,
                    resource_type=resource_type,
                    manifest_entry=field,
                    workaround=(
                        "Keep GameMaker resource and sidecar files inside the "
                        "selected project root and reference them with contained "
                        "project-relative paths."
                    ),
                )
            self.log_callback(message)

    def _record_project_manifest_source_path_diagnostics(
        self,
        manifest: GameMakerProjectManifest,
        *,
        resource_type: str | None = None,
        include_project_sources: bool = False,
    ) -> frozenset[str]:
        """Forward manifest-level source-path rejections to conversion output."""
        rejected_fields: set[str] = set()
        for diagnostic in manifest.diagnostics:
            if diagnostic.code != "GM2GD-SOURCE-PATH-REJECTED":
                continue
            source = diagnostic.source
            field = (
                source.field_path
                if source is not None and source.field_path
                else None
            )
            # Dedicated converters already report their own discovered roots,
            # options, and YYP candidates. This bridge exists for raw resource
            # entries that manifest kind inference would otherwise discard.
            if field is None:
                continue
            is_resource_field = field.startswith("resources[")
            if not is_resource_field and not include_project_sources:
                continue
            if (
                is_resource_field
                and resource_type is not None
                and diagnostic.resource_kind is not None
                and not self._manifest_kind_matches_resource_type(
                    diagnostic.resource_kind,
                    resource_type,
                )
            ):
                continue
            rejected_fields.add(field)
            source_path = (
                self._diagnostic_source_path(source.path)
                if source is not None
                else None
            )
            if self.diagnostics is not None:
                if any(
                    existing.code == diagnostic.code
                    and existing.source_path == source_path
                    and existing.manifest_entry == field
                    for existing in self.diagnostics.diagnostics()
                ):
                    continue
                self.diagnostics.add(
                    diagnostic.severity,
                    diagnostic.code,
                    diagnostic.message,
                    source_path=source_path,
                    line=source.line if source is not None else None,
                    resource=diagnostic.resource,
                    resource_type=(
                        (
                            resource_type
                            if is_resource_field
                            and diagnostic.resource_kind is not None
                            else None
                        )
                        or diagnostic.resource_type
                        or "project"
                    ),
                    manifest_entry=field,
                    workaround=(
                        "Keep GameMaker resource and sidecar files inside the "
                        "selected project root and reference them with contained "
                        "project-relative paths."
                    ),
                )
            self.log_callback(diagnostic.message)
        return frozenset(rejected_fields)

    @staticmethod
    def _manifest_kind_matches_resource_type(
        resource_kind: str,
        resource_type: str,
    ) -> bool:
        expected_kind = {
            "animation_curve": "animcurves",
            "audio_group": "audiogroups",
            "font": "fonts",
            "included_file": "datafiles",
            "note": "notes",
            "object": "objects",
            "particle_system": "particlesystems",
            "path": "paths",
            "room": "rooms",
            "script": "scripts",
            "sequence": "sequences",
            "shader": "shaders",
            "sound": "sounds",
            "sprite": "sprites",
            "tileset": "tilesets",
            "timeline": "timelines",
        }.get(resource_type, resource_type)
        return resource_kind.casefold() == expected_kind.casefold()

    def _diagnostic_source_path(
        self,
        owner_source_path: StrPath | None,
    ) -> str | None:
        if owner_source_path is None:
            return None
        owner_text = os.fspath(owner_source_path)
        try:
            resolved = (
                resolve_project_filesystem_source_path(
                    self.gm_project_path,
                    owner_text,
                )
                if os.path.isabs(owner_text)
                else resolve_project_source_path(
                    self.gm_project_path,
                    owner_text,
                )
            )
        except ProjectSourcePathError:
            return None
        return resolved.source_path

    def _log_progress(self, item_name: str, current: int, total: int) -> None:
        """Log compact progress. First item appends a line; subsequent items update it in place."""
        msg = get_localized("Console_Compact_Progress").format(
            name=item_name, current=current, total=total)
        if current == 1:
            self.log_callback(msg)
        else:
            self.update_log_callback(msg)

    def _safe_log_progress(self, item_name: str, current: int, total: int) -> None:
        """Thread-safe version of _log_progress."""
        with self._lock:
            self._log_progress(item_name, current, total)

    def _read_yy_file(self, yy_path: StrPath) -> JsonObject | None:
        """Read and parse a GameMaker .yy file, cleaning trailing commas."""
        try:
            resolved = resolve_project_filesystem_source_path(
                self.gm_project_path,
                yy_path,
            )
            with open(resolved.filesystem_path, 'r', encoding='utf-8') as f:
                content = f.read()
            data = decode_gamemaker_json(
                content,
                source_path=resolved.filesystem_path,
            ).value
            return data if isinstance(data, dict) else None
        except (
            OSError,
            ProjectSourcePathError,
            json.JSONDecodeError,
            KeyError,
            TypeError,
            ValueError,
        ):
            return None

    @staticmethod
    def _parent_subfolder(parent_path: str) -> str:
        if parent_path.startswith("folders/"):
            parent_path = parent_path[len("folders/"):]
        if parent_path.endswith(".yy"):
            parent_path = parent_path[:-len(".yy")]
        parts = parent_path.split("/")
        return generated_subfolder_path("/".join(parts[1:])) if len(parts) > 1 else ""

    def _get_subfolder_from_yy(self, yy_path: StrPath) -> str:
        """Extract the IDE subfolder path from a resource's .yy file.

        Reads parent.path (e.g. "folders/Objects/Game/Abilities.yy"),
        strips "folders/" prefix, ".yy" suffix, and the first path component
        (resource type), returning the remaining subfolder (e.g. "Game/Abilities").

        Returns "" for root-level resources or on any parse failure.
        """
        data = self._read_yy_file(yy_path)
        if data is None:
            return ""
        try:
            metadata = parse_gamemaker_resource_parent_metadata(data)
            if not metadata.has_parent_path:
                return ""
            return self._parent_subfolder(metadata.parent_path)
        except (KeyError, TypeError, AttributeError):
            return ""

    @abstractmethod
    def convert_all(self) -> Any:
        """Run the full conversion for this converter type."""
        pass
