"""Temporary projects and shared checks for resource converters."""

import shutil
import tempfile
import unittest

from src.conversion.base_converter import BaseConverter
from src.conversion.conversion_outcome import ConversionCounts
from src.conversion.diagnostics import ConversionDiagnostic, DiagnosticCollector
from src.conversion.type_defs import LogCallback


class ProjectDirectoryCase(unittest.TestCase):
    def setUp(self) -> None:
        self.gm_dir = tempfile.mkdtemp()
        self.godot_dir = tempfile.mkdtemp()
        self.logs: list[str] = []

    def tearDown(self) -> None:
        shutil.rmtree(self.gm_dir)
        shutil.rmtree(self.godot_dir)

    def make_converter[T: BaseConverter](
        self,
        converter: type[T],
        *,
        log_callback: LogCallback | None = None,
        max_workers: int | None = None,
        diagnostics: DiagnosticCollector | None = None,
    ) -> T:
        return converter(
            self.gm_dir,
            self.godot_dir,
            log_callback=log_callback if log_callback is not None else lambda message: self.logs.append(message),
            progress_callback=lambda _value: None,
            conversion_running=lambda: True,
            max_workers=max_workers,
            diagnostics=diagnostics,
        )


class ProjectBoundaryCase(ProjectDirectoryCase):
    """Keep the outside directory alive until both project roots are removed."""

    def setUp(self) -> None:
        super().setUp()
        self.outside_dir = tempfile.mkdtemp()

    def tearDown(self) -> None:
        super().tearDown()
        shutil.rmtree(self.outside_dir)


def assert_resource_counts(
    case: unittest.TestCase,
    converter: BaseConverter,
    *,
    requested: int,
    executed: int = 0,
    completed: int = 0,
    skipped: int = 0,
    failed: int = 0,
) -> None:
    """Read the actual ledger without silently classifying unfinished work as skipped."""
    case.assertEqual(
        converter.conversion_step_result(finalize_unfinished_as=None).resources,
        ConversionCounts(requested=requested, executed=executed, completed=completed, skipped=skipped, failed=failed),
    )


def diagnostics_for(collector: DiagnosticCollector, code: str) -> list[ConversionDiagnostic]:
    return [diagnostic for diagnostic in collector.diagnostics() if diagnostic.code == code]
