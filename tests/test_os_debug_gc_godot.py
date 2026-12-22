from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.conversion.gml_runtime import write_gml_runtime
from tests.godot_test_support import (
    checked_smoke_script,
    require_smoke_godot,
    run_smoke_scene,
    smoke_scene_text,
    write_fixture_text as _write_text,
)


class TestOSDebugGCGodotSmoke(unittest.TestCase):
    def test_os_debug_gc_runtime_helpers_emit_and_return_stable_values(self) -> None:
        godot_binary = require_smoke_godot()

        smoke_script = checked_smoke_script(
            "Node",
            """\
            func _ready():
            \tcall_deferred("_run")

            func _run():
            \tvar os_type = GMRuntime.gml_os_type()
            \tif not _check(os_type == GMRuntime.gml_builtin_global("os_type"), "os_type builtin mismatch"):
            \t\treturn
            \tvar info = GMRuntime.gml_os_get_info()
            \tif not _check(GMRuntime.gml_selector_get(info, "os_type") == os_type, "os_get_info os_type mismatch"):
            \t\treturn
            \t# GameMaker's os_type and os_browser hold numbers: os_linux is 6 and
            \t# browser_not_a_browser is -1 (HTML5 runner Globals.js).
            \tif not _check(typeof(os_type) == TYPE_INT and (OS.get_name() != "Linux" or os_type == 6), "os_type is not GameMaker's number: " + str(os_type)):
            \t\treturn
            \tif not _check(GMRuntime.gml_string(os_type) == str(os_type), "os_type does not print as a number"):
            \t\treturn
            \tif not _check(GMRuntime.gml_builtin_global("os_browser") == -1, "os_browser is not browser_not_a_browser (-1)"):
            \t\treturn
            \tif not _check(GMRuntime.gml_os_get_language().length() <= 2, "language code too long"):
            \t\treturn
            \tGMRuntime.gml_clipboard_set_text("gm2godot clipboard smoke")
            \tif not _check(GMRuntime.gml_clipboard_has_text(), "clipboard_has_text failed"):
            \t\treturn
            \tif not _check(GMRuntime.gml_clipboard_get_text() == "gm2godot clipboard smoke", "clipboard_get_text failed"):
            \t\treturn
            \tGMRuntime.gml_clipboard_set_text("")

            \t# Godot editor runs are debug builds; GameMaker's debug_mode is only
            \t# true under its debugger, unless the project opts in.
            \tif not _check(GMRuntime.gml_builtin_global("debug_mode") == false, "debug_mode is not false by default"):
            \t\treturn
            \tProjectSettings.set_setting("application/config/gm2godot_debug_mode", true)
            \tif not _check(GMRuntime.gml_builtin_global("debug_mode") == true, "debug_mode setting ignored"):
            \t\treturn
            \tGMRuntime.gml_show_debug_message_ext("OS_DEBUG_VALUE {0}", [os_type])
            \tGMRuntime.gml_show_debug_message_ext("SHOW_DEBUG_VARIADIC {0}/{1}", ["alpha", 7])
            \tGMRuntime.gml_gc_enable(false)
            \tif not _check(GMRuntime.gml_gc_is_enabled() == false, "gc_enable false failed"):
            \t\treturn
            \tGMRuntime.gml_gc_target_frame_time(50)
            \tif not _check(GMRuntime.gml_gc_get_target_frame_time() == 50, "gc target failed"):
            \t\treturn
            \tGMRuntime.gml_gc_collect()
            \tvar stats = GMRuntime.gml_gc_get_stats()
            \tif not _check(GMRuntime.gml_selector_get(stats, "gc_frame") == 1, "gc frame failed"):
            \t\treturn

            \tvar weak = GMRuntime.gml_weak_ref_create({"value": 1})
            \tif not _check(GMRuntime.gml_weak_ref_alive(weak), "weak ref alive failed"):
            \t\treturn
            \tif not _check(GMRuntime.gml_weak_ref_any_alive([weak], 0, 1), "weak ref any alive failed"):
            \t\treturn
            \tvar stack = GMRuntime.gml_debug_get_callstack(1)
            \tif not _check(stack.size() >= 1, "callstack missing sentinel"):
            \t\treturn

            \tprint("OS_DEBUG_GC_SMOKE_OK")
            \tget_tree().quit(0)
            """
        )

        smoke_scene = smoke_scene_text("Node")

        with tempfile.TemporaryDirectory() as godot_tmp:
            project_dir = Path(godot_tmp)
            _write_text(project_dir / "project.godot", "[application]\n")
            write_gml_runtime(str(project_dir))
            _write_text(project_dir / "smoke.gd", smoke_script)
            _write_text(project_dir / "smoke.tscn", smoke_scene)

            result = run_smoke_scene(self, godot_binary, project_dir, "OS/debug/GC")

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("OS_DEBUG_VALUE", result.stdout)
        self.assertIn("SHOW_DEBUG_VARIADIC alpha/7", result.stdout)
        self.assertIn("OS_DEBUG_GC_SMOKE_OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
