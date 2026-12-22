from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.conversion.gml_runtime import write_gml_runtime
from tests.godot_test_support import (
    checked_smoke_script,
    require_smoke_godot,
    run_logged_scene,
    smoke_scene_text,
    write_fixture_text as _write_text,
)


def _write_smoke_scene(project_dir: Path) -> None:
    smoke_script = checked_smoke_script(
        "Node2D",
        """\
        func _ready():
        \tGMRuntime.gml_draw_begin(self, "_draw")
        \tvar surf = GMRuntime.gml_surface_create(16, 8)
        \tif not _check(GMRuntime.gml_surface_exists(surf), "surface was not created"):
        \t\treturn
        \tif not _check(GMRuntime.gml_surface_get_width(surf) == 16, "surface width mismatch"):
        \t\treturn
        \tif not _check(GMRuntime.gml_surface_get_height(surf) == 8, "surface height mismatch"):
        \t\treturn
        \tif not _check(GMRuntime.gml_surface_set_target(surf), "surface target was not set"):
        \t\treturn
        \tGMRuntime.gml_draw_clear(0x0000ff)
        \tvar surf_data = GMRuntime._gml_surface_resolve(surf)
        \tvar pixel = surf_data["image"].get_pixel(0, 0)
        \tif not _check(pixel.r > 0.95 and pixel.a > 0.95, "surface clear did not write to active target"):
        \t\treturn
        \tif not _check(GMRuntime._gml_surface_has_active_target(), "surface target stack was not active"):
        \t\treturn
        \tif not _check(GMRuntime.gml_surface_reset_target(), "surface target was not reset"):
        \t\treturn
        \tif not _check(not GMRuntime._gml_surface_has_active_target(), "surface target stack did not reset"):
        \t\treturn
        \tvar copy = GMRuntime.gml_surface_create(16, 8)
        \tGMRuntime.gml_surface_copy(copy, 0, 0, surf)
        \tvar copy_pixel = GMRuntime._gml_surface_resolve(copy)["image"].get_pixel(0, 0)
        \tif not _check(copy_pixel.r > 0.95 and copy_pixel.a > 0.95, "surface copy did not copy pixels"):
        \t\treturn
        \tGMRuntime.gml_draw_surface_ext(surf, 0, 0, 1, 1, 0, 0xffffff, 1)
        \tGMRuntime.gml_application_surface_enable(false)
        \tGMRuntime.gml_application_surface_draw_enable(false)
        \tif not _check(not GMRuntime.gml_application_surface_is_enabled(), "application surface enabled state mismatch"):
        \t\treturn
        \tif not _check(not GMRuntime.gml_application_surface_is_draw_enabled(), "application surface draw state mismatch"):
        \t\treturn
        \tvar app_pos = GMRuntime.gml_application_get_position()
        \tif not _check(app_pos.size() == 4 and app_pos[2] > app_pos[0] and app_pos[3] > app_pos[1], "application position invalid"):
        \t\treturn
        \tGMRuntime.gml_surface_free(surf)
        \tif not _check(not GMRuntime.gml_surface_exists(surf), "freed surface still exists"):
        \t\treturn
        \tGMRuntime.gml_surface_free(copy)
        \tGMRuntime.gml_draw_end()
        \tprint("DRAW_SURFACE_SMOKE_OK")
        \tget_tree().quit(0)
        """
    )
    smoke_scene = smoke_scene_text("Node2D", script_id="1")
    _write_text(project_dir / "smoke.gd", smoke_script)
    _write_text(project_dir / "smoke.tscn", smoke_scene)


class TestDrawSurfacesGodotSmoke(unittest.TestCase):
    def test_surface_runtime_handles_targets_and_application_surface(self) -> None:
        godot_binary = require_smoke_godot()

        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = Path(tmpdir)
            _write_text(
                project_dir / "project.godot",
                '[application]\nconfig/name="DrawSurfaceSmoke"\nrun/main_scene="res://smoke.tscn"\n',
            )
            write_gml_runtime(str(project_dir))
            _write_smoke_scene(project_dir)

            result = run_logged_scene(godot_binary, project_dir)
            output = result.stdout + result.stderr

        self.assertEqual(result.returncode, 0, output)
        self.assertIn("DRAW_SURFACE_SMOKE_OK", output)


if __name__ == "__main__":
    unittest.main()
