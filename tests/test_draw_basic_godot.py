from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.conversion.asset_registry import (
    AssetRegistryEntry,
    render_asset_registry_script,
)
from src.conversion.gml_runtime import write_gml_runtime
from src.conversion.gml_transpiler import transpile_gml_code
from src.conversion.script_generator import ObjectRuntimeConfig, generate_script_content
from tests.godot_test_support import (
    checked_smoke_script,
    require_smoke_godot,
    run_logged_scene,
    smoke_scene_text,
    write_fixture_text as _write_text,
    write_object_scene,
)


def _write_object(project_dir: Path, name: str) -> None:
    draw_source = (
        "draw_set_color(c_red);"
        "draw_set_alpha(0.5);"
        "draw_set_line_width(2);"
        "draw_clear(c_black);"
        "draw_rectangle(0, 0, 16, 16, false);"
        "draw_line(0, 0, 16, 16);"
        "draw_circle(8, 8, 4, true);"
        "draw_triangle(0, 16, 8, 0, 16, 16, false);"
        "draw_point(2, 2);"
        "draw_ok = draw_get_alpha();"
    )
    write_object_scene(
        project_dir,
        name,
        generate_script_content(
            [{"eventType": 8, "eventNum": 0}],
            code_bodies={"_on_draw": transpile_gml_code(draw_source)},
            instance_variables={"draw_ok"},
            object_runtime=ObjectRuntimeConfig(object_name=name),
        ),
    )


def _write_registry(project_dir: Path) -> None:
    entries = (
        AssetRegistryEntry(
            id=100,
            name="o_drawer",
            kind="objects",
            asset_type="object",
            type_name="Object",
            source_path="objects/o_drawer/o_drawer.yy",
            godot_path="res://objects/o_drawer/o_drawer.tscn",
            legacy_id="objects/o_drawer/o_drawer.yy",
        ),
    )
    _write_text(project_dir / "gm2godot" / "gml_asset_registry.gd", render_asset_registry_script(entries))


def _write_smoke_scene(project_dir: Path) -> None:
    smoke_script = checked_smoke_script(
        "Node2D",
        """\
        func _ready():
        \tvar layer = Node2D.new()
        \tlayer.name = "Instances"
        \tadd_child(layer)
        \tvar handle = GMRuntime.gml_instance_create_layer(0, 0, "Instances", GMRuntime.gml_asset_get_index("o_drawer"), self)
        \tif not _check(GMRuntime.gml_handle_is_valid(handle), "drawer was not created"):
        \t\treturn
        \tvar drawer = GMRuntime.gml_handle_resolve(handle)
        \tGMRuntime.gml_draw_event_dispatch_frame()
        \tif not _check(abs(float(drawer.draw_ok) - 0.5) <= 0.01, "draw event did not execute through runtime helpers"):
        \t\treturn
        \tvar sink = GMRuntime.gm2godot_draw_debug_sink_for(drawer, "draw")
        \tif not _check(int(sink.get("commands", 0)) >= 6, "draw commands did not reach the instance canvas item: " + str(sink)):
        \t\treturn
        \tif not _check(sink["parent"] == drawer.get_canvas_item(), "instance draw sink is not parented to the instance"):
        \t\treturn
        \tvar stream = VideoStreamTheora.new()
        \tGMRuntime.gml_video_open(stream)
        \tif not _check(GMRuntime.gml_video_get_status() == 2, "video_open did not enter playing compatibility state"):
        \t\treturn
        \tGMRuntime.gml_video_set_volume(0.25)
        \tif not _check(abs(GMRuntime.gml_video_get_volume() - 0.25) <= 0.001, "video volume state did not update"):
        \t\treturn
        \tGMRuntime.gml_video_enable_loop(true)
        \tif not _check(GMRuntime.gml_video_is_looping(), "video loop state did not update"):
        \t\treturn
        \tGMRuntime.gml_video_pause()
        \tif not _check(GMRuntime.gml_video_get_status() == 3, "video_pause did not enter paused state"):
        \t\treturn
        \tGMRuntime.gml_video_resume()
        \tif not _check(GMRuntime.gml_video_get_status() == 2, "video_resume did not enter playing state"):
        \t\treturn
        \tGMRuntime.gml_video_seek_to(1.25)
        \tvar frame = GMRuntime.gml_video_draw()
        \tif not _check(frame.size() == 2 and frame[0] == 0 and GMRuntime.gml_surface_exists(frame[1]), "video_draw did not return a surface payload"):
        \t\treturn
        \tif not _check(GMRuntime.gml_video_get_format() == 0, "video format should default to RGBA"):
        \t\treturn
        \tGMRuntime.gml_video_close()
        \tif not _check(GMRuntime.gml_video_get_status() == 0, "video_close did not reset status"):
        \t\treturn
        \tprint("DRAW_SMOKE_OK")
        \tget_tree().quit(0)
        """
    )
    smoke_scene = smoke_scene_text("Node2D", script_id="1")
    _write_text(project_dir / "smoke.gd", smoke_script)
    _write_text(project_dir / "smoke.tscn", smoke_scene)


class TestDrawBasicGodotSmoke(unittest.TestCase):
    def test_generated_draw_event_uses_basic_draw_runtime(self) -> None:
        godot_binary = require_smoke_godot()

        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = Path(tmpdir)
            _write_text(
                project_dir / "project.godot",
                '[application]\nconfig/name="DrawSmoke"\nrun/main_scene="res://smoke.tscn"\n',
            )
            write_gml_runtime(str(project_dir))
            _write_registry(project_dir)
            _write_object(project_dir, "o_drawer")
            _write_smoke_scene(project_dir)

            result = run_logged_scene(godot_binary, project_dir)
            output = result.stdout + result.stderr

        self.assertEqual(result.returncode, 0, output)
        self.assertIn("DRAW_SMOKE_OK", output)
        self.assertNotIn("Drawing is only allowed", output)
        self.assertNotIn("SCRIPT ERROR", output)


if __name__ == "__main__":
    unittest.main()
