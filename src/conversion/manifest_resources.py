"""Conversion candidates from YYP declarations, including rejected source paths."""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

from src.conversion.project_manifest import GameMakerProjectManifest, ProjectManifestDiagnostic

type _GroupedType = Literal["font", "note", "shader"]
type _SingleType = Literal["object", "script", "sound"]


@dataclass(frozen=True)
class DeclaredResource:
    name: str
    source_path: str | None
    owner_source_path: str | None
    manifest_field: str | None

    @property
    def source_key(self) -> str:
        return self.name if self.source_path is None else self.source_path


def has_malformed_yyp(manifest: GameMakerProjectManifest) -> bool:
    return any(issue.code == "GM2GD-PROJECT-YYP-MALFORMED" for issue in manifest.diagnostics)


def _matches_rejection(diagnostic: ProjectManifestDiagnostic, resource_type: str, gm_type: str) -> bool:
    kind = diagnostic.resource_kind
    label = diagnostic.resource_type
    return (
        isinstance(kind, str) and kind.casefold() == resource_type + "s"
        or isinstance(label, str) and label.casefold() in (resource_type, gm_type)
    )


def _declarations(
    manifest: GameMakerProjectManifest, resource_type: _GroupedType | _SingleType
) -> Iterator[DeclaredResource]:
    """Visit valid declarations before rejected ones, preserving order within each set."""
    kind = resource_type + "s"
    gm_type = "gmnotes" if resource_type == "note" else "gm" + resource_type
    for resource in manifest.resources:
        if not resource.name:
            continue
        if resource.kind.casefold() != kind and not (
            resource_type in ("note", "shader") and resource.resource_type.casefold() == gm_type
        ):
            continue
        if resource_type == "font":
            path = resource.path.casefold()
            if not path.endswith(".yy") or path.endswith(".old.yy"):
                continue
        field = resource.source.field_path if resource.source is not None else ""
        yield DeclaredResource(
            resource.name, resource.path, manifest.yyp_path, f"{field}.id.path" if field else "resources[].id.path"
        )

    for diagnostic in manifest.diagnostics:
        if (
            diagnostic.code == "GM2GD-SOURCE-PATH-REJECTED"
            and diagnostic.resource
            and _matches_rejection(diagnostic, resource_type, gm_type)
        ):
            source = diagnostic.source
            yield DeclaredResource(
                diagnostic.resource, None,
                source.path if source is not None else manifest.yyp_path,
                source.field_path if source is not None else None,
            )


def grouped_declarations(
    manifest: GameMakerProjectManifest, resource_type: _GroupedType
) -> tuple[tuple[DeclaredResource, ...], ...]:
    """Keep each distinct candidate path for a name so a converter can try the next one."""
    groups: dict[str, dict[str | None, DeclaredResource]] = {}
    for resource in _declarations(manifest, resource_type):
        groups.setdefault(resource.name, {}).setdefault(resource.source_path, resource)
    return tuple(tuple(group.values()) for group in groups.values())


def selected_declarations(
    manifest: GameMakerProjectManifest, resource_type: _SingleType
) -> tuple[DeclaredResource, ...]:
    """Objects and scripts use the first declaration per name. Sounds use the normalized path."""
    selected: dict[str | tuple[bool, str], DeclaredResource] = {}
    for resource in _declarations(manifest, resource_type):
        # Rejected sound names and valid sound paths occupy distinct namespaces.
        key = (resource.source_path is None, resource.source_key) if resource_type == "sound" else resource.name
        selected.setdefault(key, resource)
    return tuple(selected.values())
