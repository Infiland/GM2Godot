from __future__ import annotations

import os
import sys
import unittest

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
    sample_project_path("SIMPLE_TOPDOWN_PROJECT_PATH"),
    "SIMPLE_TOPDOWN_PROJECT_PATH not set or not a valid directory",
)
class TestSimpleTopDownConversion(ConvertedProjectCase):
    """Integration test: convert the SimpleTopDown GameMaker test project."""

    @classmethod
    def setUpClass(cls) -> None:
        outcome, all_keys = cls.convert_sample("SIMPLE_TOPDOWN_PROJECT_PATH", "simple_topdown")
        expected_outcome = ConversionOutcome(
            state="partial",
            steps=completed_conversion_step_ledger(all_keys),
            resources=ConversionCounts(
                requested=10,
                executed=10,
                completed=9,
                skipped=1,
            ),
        )
        if outcome != expected_outcome:
            raise AssertionError(
                "SimpleTopDown conversion outcome was unexpected:\n"
                + outcome.summary_line()
            )
        if not any(
            "icon" in log.casefold() and "not found" in log.casefold()
            for log in cls.logs
        ):
            raise AssertionError(
                "SimpleTopDown's expected missing-icon skip was not reported."
            )
        unexpected_icons = tuple(
            icon_name
            for icon_name in ("icon.ico", "icon.png")
            if os.path.exists(os.path.join(cls.godot_dir, icon_name))
        )
        if unexpected_icons:
            raise AssertionError(
                "SimpleTopDown unexpectedly generated icons from missing input: "
                + ", ".join(unexpected_icons)
            )

    def _find_generated_file(self, resource_dir: str, filename: str) -> str:
        root_dir = os.path.join(self.godot_dir, resource_dir)
        for root, _dirs, files in os.walk(root_dir):
            if filename in files:
                return os.path.join(root, filename)
        self.fail(f"Expected {filename} somewhere under {resource_dir}/")

    def _read_generated_file(self, resource_dir: str, filename: str) -> str:
        path = self._find_generated_file(resource_dir, filename)
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def test_player_step_transpiles_keyboard_movement(self):
        content = self._read_generated_file("objects", "o_player.gd")

        self.assertIn("func _on_step():", content)
        self.assertIn("if GMRuntime.gml_keyboard_check(37):", content)
        self.assertIn("if GMRuntime.gml_keyboard_check(39):", content)
        self.assertIn("if GMRuntime.gml_keyboard_check(38):", content)
        self.assertIn("if GMRuntime.gml_keyboard_check(40):", content)
        self.assertNotIn("func _process(delta):", content)
        self.assertNotRegex(content, r"(?<!gml_)keyboard_check\(")
        self.assertNotIn("vk_left", content)
        self.assertNotIn("vk_shift", content)

        if "superSpeed" in content or "faster" in content:
            self.assertIn("var faster", content)
            self.assertIn("var superSpeed", content)
            self.assertIn("func _ready():", content)
            self.assertIn("\tsuperSpeed = 0", content)
            self.assertIn("\tfaster = false", content)
            self.assertNotIn("func _ready():\n\tpass", content)
            self.assertIn("\tif GMRuntime.gml_keyboard_check(16):", content)
            self.assertIn("\t\tfaster = true", content)
            self.assertIn("\telse:\n\t\tfaster = false", content)
            self.assertIn("\tif GMRuntime.gml_eq(faster, true):", content)
            self.assertIn("\t\tsuperSpeed = 20", content)
            self.assertIn("position.x = GMRuntime.gml_sub(position.x, superSpeed)", content)
            self.assertIn("position.x = GMRuntime.gml_add(position.x, superSpeed)", content)
            self.assertIn("position.y = GMRuntime.gml_sub(position.y, superSpeed)", content)
            self.assertIn("position.y = GMRuntime.gml_add(position.y, superSpeed)", content)
            self.assertIn("\tsuperSpeed = 10", content)
        else:
            self.assertIn("position.x = GMRuntime.gml_sub(position.x, 10)", content)
            self.assertIn("position.x = GMRuntime.gml_add(position.x, 10)", content)
            self.assertIn("position.y = GMRuntime.gml_sub(position.y, 10)", content)
            self.assertIn("position.y = GMRuntime.gml_add(position.y, 10)", content)

    def test_player_object_instances_sprite(self):
        content = self._read_generated_file("objects", "o_player.tscn")

        self.assertIn('type="Node2D"', content)
        self.assertIn('res://sprites/s_player/s_player.tscn', content)
        self.assertIn('script = ExtResource', content)

    def test_starting_room_instantiates_player(self):
        content = self._read_generated_file("rooms", "r_starting_room.tscn")

        self.assertIn('metadata/gamemaker_room_width = 1366', content)
        self.assertIn('metadata/gamemaker_room_height = 768', content)
        self.assertIn('o_player.tscn', content)
        self.assertIn('position = Vector2(704, 384)', content)

    def test_startup_scene_points_to_starting_room(self):
        with open(os.path.join(self.godot_dir, "project.godot"), "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn('run/main_scene=', content)
        self.assertIn('r_starting_room.tscn', content)
        self.assertIn('GMEvents="*res://gm2godot/managers/gm_events.gd"', content)

    def test_no_tracebacks_in_logs(self):
        joined = "\n".join(str(msg) for msg in self.logs)
        self.assertNotIn("Traceback", joined, "Conversion produced a Python traceback")
        self.assertNotIn("Could not transpile GameMaker event code", joined)

    @unittest.skipIf(find_godot_binary() is None, "Godot binary not available")
    def test_generated_project_has_no_godot_warnings_or_errors(self) -> None:
        report = validate_generated_godot_project(self.godot_dir, boot_frames=2)

        self.assertEqual(report.status, "passed", report.output)
        self.assertEqual(report.boot_returncode, 0, report.boot_output)
        self.assertEqual(report.output_issues, (), report.output)


if __name__ == "__main__":
    unittest.main()
