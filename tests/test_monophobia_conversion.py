from __future__ import annotations

import json
import os
import sys
import unittest
from typing import Any, cast

if (PROJECT_ROOT := os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.conversion.conversion_outcome import ConversionCounts, ConversionOutcome
from src.conversion.godot_validation import (
    find_godot_binary,
    validate_generated_godot_project,
)
from tests.conversion_outcome_helpers import completed_conversion_step_ledger
from tests.gamemaker_project_support import ConvertedProjectCase, sample_project_path


@unittest.skipUnless(
    sample_project_path("MONOPHOBIA_PROJECT_PATH"),
    "MONOPHOBIA_PROJECT_PATH not set or not a valid directory",
)
class TestMonophobiaConversion(ConvertedProjectCase):
    """Integration test: convert Monophobia and require clean Godot validation."""

    @classmethod
    def setUpClass(cls) -> None:
        outcome, all_keys = cls.convert_sample("MONOPHOBIA_PROJECT_PATH", "monophobia", project_name="Monophobia Probe")
        expected_outcome = ConversionOutcome(
            state="success",
            steps=completed_conversion_step_ledger(all_keys),
            resources=ConversionCounts(
                requested=450,
                executed=450,
                # Rooms whose creation-code sidecars are missing still convert:
                # GameMaker runs a missing creation-code file as empty code.
                completed=450,
                skipped=0,
            ),
        )
        if outcome != expected_outcome:
            raise AssertionError(
                "Monophobia conversion outcome was unexpected:\n"
                + outcome.summary_line()
            )
        expected_missing_sidecars = (
            "room creation code file for room r_endlessroad",
            "instance creation code file for room r_endlessroad",
            "instance creation code file for room r_house",
            "instance creation code file for room r_road2",
        )
        folded_logs = "\n".join(cls.logs).casefold()
        missing_markers = tuple(
            marker
            for marker in expected_missing_sidecars
            if marker not in folded_logs
        )
        if missing_markers:
            raise AssertionError(
                "Monophobia's expected missing sidecar warnings were not reported: "
                + ", ".join(missing_markers)
            )

    def _read_generated_file(self, *parts: str) -> str:
        with open(os.path.join(self.godot_dir, *parts), "r", encoding="utf-8") as f:
            return f.read()

    def _conversion_diagnostics(self) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            json.loads(self._read_generated_file("gm2godot", "conversion_diagnostics.json")),
        )

    def test_ending_script_functions_are_registered(self) -> None:
        registry = self._read_generated_file("gm2godot", "gml_script_registry.gd")
        ending_script = self._read_generated_file("scripts", "ending.gd")

        self.assertIn('"name": "loadending"', registry)
        self.assertIn('"name": "saveending"', registry)
        self.assertIn('"gm2godot_callable_loadending"', registry)
        self.assertIn('"gm2godot_scoped_callable_saveending"', registry)
        self.assertIn("func _gm_script_call_loadending():", ending_script)
        self.assertIn("func _gm_script_call_saveending():", ending_script)

    def test_ending_call_sites_use_script_registry(self) -> None:
        title_screen = self._read_generated_file(
            "objects",
            "title_screen",
            "o_titlescreen",
            "o_titlescreen.gd",
        )
        ending_picture = self._read_generated_file(
            "objects",
            "o_endingpicture",
            "o_endingpicture.gd",
        )

        self.assertIn(
            'GMRuntime.gml_script_call(GMRuntime.gml_asset_get_index("loadending"), [], self, other)',
            title_screen,
        )
        self.assertIn(
            'GMRuntime.gml_script_call(GMRuntime.gml_asset_get_index("saveending"), [], self, other)',
            ending_picture,
        )
        self.assertNotIn("\tloadending()", title_screen)
        self.assertNotIn("\tsaveending()", ending_picture)

    def test_ending_script_has_no_transpile_failure_diagnostic(self) -> None:
        diagnostics = self._conversion_diagnostics()
        ending_failures = [
            diagnostic
            for diagnostic in diagnostics.get("diagnostics", [])
            if diagnostic.get("resource") == "ending"
            and diagnostic.get("code") == "GM2GD-GML-TRANSPILE"
        ]

        self.assertEqual(ending_failures, [])

    def test_player_background_layer_calls_have_no_transpile_failure_diagnostic(self) -> None:
        diagnostics = self._conversion_diagnostics()
        player_background_failures = [
            diagnostic
            for diagnostic in diagnostics.get("diagnostics", [])
            if diagnostic.get("resource") == "o_player"
            and diagnostic.get("code") == "GM2GD-GML-TRANSPILE"
            and diagnostic.get("api") == "layer_background_get_id"
        ]

        self.assertEqual(player_background_failures, [])

    def test_conversion_diagnostics_match_expected_missing_sidecars(self) -> None:
        diagnostics = self._conversion_diagnostics()
        diagnostic_entries = cast(list[dict[str, Any]], diagnostics.get("diagnostics", []))
        warnings = [
            diagnostic
            for diagnostic in diagnostic_entries
            if diagnostic.get("severity") == "warning"
        ]
        info_messages = [
            str(diagnostic.get("message", ""))
            for diagnostic in diagnostic_entries
            if diagnostic.get("severity") == "info"
        ]

        warning_signatures = sorted(
            (
                str(diagnostic.get("code", "")),
                str(diagnostic.get("resource", "")),
                str(diagnostic.get("event", "")),
            )
            for diagnostic in warnings
        )
        self.assertEqual(
            warning_signatures,
            [
                (
                    "GM2GD-ROOM-CREATION-MISSING",
                    "r_endlessroad",
                    "instance creation code for inst_7CD70322",
                ),
                (
                    "GM2GD-ROOM-CREATION-MISSING",
                    "r_endlessroad",
                    "room creation code",
                ),
                (
                    "GM2GD-ROOM-CREATION-MISSING",
                    "r_house",
                    "instance creation code for inst_392002BE",
                ),
                (
                    "GM2GD-ROOM-CREATION-MISSING",
                    "r_road2",
                    "instance creation code for inst_66085D2F",
                ),
            ],
        )
        self.assertTrue(any("Unsupported GameMaker project option" in message for message in info_messages))

    def test_named_collision_event_files_are_transpiled(self) -> None:
        player = self._read_generated_file("objects", "o_player", "o_player.gd")
        bullet = self._read_generated_file("objects", "o_bullet", "o_bullet.gd")

        self.assertIn('{"target_object": "o_enemyroad", "method": "_on_collision_o_enemyroad"}', player)
        self.assertIn("func _on_collision_o_enemyroad():", player)
        self.assertIn('GMRuntime.gml_audio_play_sound(GMRuntime.gml_asset_get_index("snd_carstop"), 0, 0)', player)
        self.assertIn("func _on_collision_o_murderer():", player)
        self.assertIn('GMRuntime.gml_selector_set(GMRuntime.gml_global_scope(), "gas", 0)', player)
        self.assertIn('{"target_object": "o_girl", "method": "_on_collision_o_girl"}', bullet)
        self.assertIn("func _on_collision_o_girl():\n\tGMRuntime.gml_instance_destroy(self)", bullet)

    def test_generated_project_has_no_godot_warnings_or_errors(self) -> None:
        self.assertIsNotNone(
            find_godot_binary(),
            "Godot binary is required for Monophobia strict validation.",
        )
        report = validate_generated_godot_project(self.godot_dir, timeout=180, boot_frames=2)

        self.assertEqual(report.status, "passed", report.message + "\n" + report.output)
        self.assertEqual(report.boot_returncode, 0, report.boot_output)
        self.assertEqual(report.output_issues, (), report.message + "\n" + report.output)


if __name__ == "__main__":
    unittest.main()
