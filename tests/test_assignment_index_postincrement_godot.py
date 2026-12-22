from __future__ import annotations

import tempfile
import textwrap
import unittest
from pathlib import Path

from src.conversion.gml_runtime import write_gml_runtime
from src.conversion.gml_transpiler import transpile_gml_code
from src.conversion.godot_validation import find_godot_binary
from tests.godot_test_support import require_godot_build, run_smoke_scene, write_fixture_text as _write_text


class TestAssignmentIndexPostincrementGodotSmoke(unittest.TestCase):
    def test_array_index_postincrement_executes_on_exact_godot_4_7_2(self) -> None:
        godot_binary = find_godot_binary()
        if godot_binary is None:
            self.skipTest("Godot binary not available")

        require_godot_build(self, godot_binary)

        converted = transpile_gml_code(
            textwrap.dedent(
                """\
                var index = 0;
                var values = [];
                values[@ index++] = "first";
                values[@ index++] = "second";
                return [index, values];
                """
            ),
            indent="\t",
            return_depth=1,
        )
        smoke_script = textwrap.dedent(
            """\
            extends Node

            const GMRuntime = preload("res://gm2godot/gml_runtime.gd")

            func _run_converted():
            __CONVERTED__

            func _ready():
            \tvar result = _run_converted()
            \tif result != [2, ["first", "second"]]:
            \t\tpush_error("postincrement array index semantics mismatch: " + str(result))
            \t\tget_tree().quit(1)
            \t\treturn
            \tprint("ASSIGNMENT_INDEX_POSTINCREMENT_OK")
            \tget_tree().quit(0)
            """
        ).replace("__CONVERTED__", converted)
        smoke_scene = textwrap.dedent(
            """\
            [gd_scene load_steps=2 format=3]

            [ext_resource type="Script" path="res://smoke.gd" id="1_smoke"]

            [node name="Smoke" type="Node"]
            script = ExtResource("1_smoke")
            """
        )

        with tempfile.TemporaryDirectory() as godot_tmp:
            project_dir = Path(godot_tmp)
            _write_text(
                project_dir / "project.godot",
                '[application]\nconfig/name="AssignmentIndexPostincrementSmoke"\n'
                'run/main_scene="res://smoke.tscn"\n'
                '[rendering]\nrenderer/rendering_method="gl_compatibility"\n',
            )
            write_gml_runtime(str(project_dir))
            _write_text(project_dir / "smoke.gd", smoke_script)
            _write_text(project_dir / "smoke.tscn", smoke_scene)

            result = run_smoke_scene(
                self, godot_binary, project_dir, "assignment-index postincrement", scene="res://smoke.tscn", scene_flag=True,
            )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("ASSIGNMENT_INDEX_POSTINCREMENT_OK", result.stdout)
        self.assertNotIn("Parse Error:", result.stdout)
        self.assertNotIn("SCRIPT ERROR:", result.stdout)


if __name__ == "__main__":
    unittest.main()
