"""Shared acquisition, text fixtures and runner for Godot smoke tests."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path
from typing import Literal

from PIL import Image, ImageChops


def find_smoke_godot_binary() -> str | None:
    env_path = os.environ.get("GODOT_BIN")
    if env_path and os.path.isfile(env_path):
        return env_path

    path_binary = shutil.which("godot")
    if path_binary is not None:
        return path_binary

    mac_binary = "/Applications/Godot.app/Contents/MacOS/Godot"
    if os.path.isfile(mac_binary):
        return mac_binary
    return None


def write_fixture_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_object_scene(project_dir: Path, name: str, script: str) -> None:
    """Attach a generated object script to a Node2D in its own scene."""
    directory = project_dir / "objects" / name
    write_fixture_text(directory / f"{name}.gd", script)
    scene = f"""[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://objects/{name}/{name}.gd" id="1"]

[node name="{name}" type="Node2D"]
script = ExtResource("1")
"""
    write_fixture_text(directory / f"{name}.tscn", scene)


def run_headless_scene(
    godot_binary: str,
    project_dir: Path,
    scene_name: str,
    *,
    timeout: float,
    scene_flag: bool = False,
) -> subprocess.CompletedProcess[str]:
    scene_args = ["--scene", scene_name] if scene_flag else [scene_name]
    return subprocess.run(
        [godot_binary, "--headless", "--path", str(project_dir), *scene_args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=timeout,
    )


def require_smoke_godot() -> str:
    binary = find_smoke_godot_binary()
    if binary is None:
        raise unittest.SkipTest("Godot binary not available")
    return binary


def require_godot_build(case: unittest.TestCase, godot_binary: str) -> None:
    version = subprocess.run(
        [godot_binary, "--version"], check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=10
    )
    case.assertEqual(version.returncode, 0, version.stdout)
    if version.stdout.strip() != "4.7.2.stable.official.ed1daf0bf":
        case.skipTest("Exact Godot 4.7.2 required; found " + version.stdout.strip())


type _SmokeNode = Literal["Node", "Node2D"]


def smoke_scene_text(node_type: _SmokeNode, *, script_id: str = "smoke_script") -> str:
    return f"""[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://smoke.gd" id="{script_id}"]

[node name="Smoke" type="{node_type}"]
script = ExtResource("{script_id}")
"""


def checked_smoke_script(node_type: _SmokeNode, body: str) -> str:
    """Supply the runtime and the common check that exits Godot on a failed assertion."""
    return f"""extends {node_type}

const GMRuntime = preload("res://gm2godot/gml_runtime.gd")

func _check(condition, message):
\tif not condition:
\t\tpush_error(str(message))
\t\tget_tree().quit(1)
\t\treturn false
\treturn true

""" + textwrap.dedent(body)


def run_smoke_scene(
    case: unittest.TestCase,
    godot_binary: str,
    project_dir: Path,
    label: str,
    *,
    scene: str = "smoke.tscn",
    timeout: float = 30,
    scene_flag: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Report partial output when a probe times out."""
    try:
        return run_headless_scene(godot_binary, project_dir, scene, timeout=timeout, scene_flag=scene_flag)
    except subprocess.TimeoutExpired as exc:
        output = exc.output.decode("utf-8", errors="replace") if isinstance(exc.output, bytes) else str(exc.output or "")
        case.fail(f"Godot {label} smoke timed out\n" + output)


def run_godot(home: Path, command: list[str], timeout: float) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, capture_output=True, text=True, timeout=timeout, check=False, env={**os.environ, "HOME": str(home)}
    )


def run_logged_scene(
    godot_binary: str,
    project_dir: Path,
    *,
    scene: str = "res://smoke.tscn",
    quit_after: int = 10,
    timeout: float = 20,
) -> subprocess.CompletedProcess[str]:
    """Run a fixed number of frames with project-local logs and separate output streams."""
    return run_godot(
        project_dir,
        [
            godot_binary, "--headless", "--log-file", str(project_dir / "godot.log"),
            "--path", str(project_dir), "--scene", scene, "--quit-after", str(quit_after),
        ],
        timeout,
    )


def opengl_command(godot_binary: str, width: int = 1024, height: int = 768) -> list[str] | None:
    """Use the native display on macOS and a virtual display where Xvfb is installed."""
    if sys.platform == "darwin":
        return [godot_binary, "--audio-driver", "Dummy"]
    if shutil.which("xvfb-run"):
        return ["xvfb-run", "-a", "-s", f"-screen 0 {width}x{height}x24", godot_binary]
    return None


def render_frame(
    godot_binary: str, project_dir: Path, output_dir: Path, width: int, height: int
) -> Image.Image:
    """Capture the last of three fixed-rate frames with a real OpenGL renderer."""
    command = opengl_command(godot_binary, width + 64, height + 64)
    if command is None:
        raise unittest.SkipTest("xvfb-run is not available for an OpenGL render")
    movie_dir = output_dir / "movie"
    movie_dir.mkdir(exist_ok=True)
    completed = run_godot(
        output_dir,
        [
            *command, "--path", str(project_dir), "--rendering-driver", "opengl3",
            "--write-movie", str(movie_dir / "frame.png"), "--fixed-fps", "60", "--quit-after", "3",
        ],
        timeout=300,
    )
    output = completed.stdout + completed.stderr
    if "SCRIPT ERROR" in output:
        raise AssertionError(output)
    frames = sorted(movie_dir.glob("frame*.png"))
    if not frames:
        raise unittest.SkipTest("OpenGL rendering is unavailable: " + output[-2000:])
    with Image.open(frames[-1]) as frame:
        return frame.convert("RGB")


def assert_font_pixels(case: unittest.TestCase, actual: Image.Image, expected: Image.Image) -> None:
    case.assertEqual(actual.size, expected.size)
    difference = ImageChops.difference(actual, expected.convert("RGB"))
    # Drivers can round blending by one or two levels. A misplaced glyph exceeds that tolerance.
    worst = 0
    for band in difference.split():
        high = band.getextrema()[1]
        if isinstance(high, (int, float)):
            worst = max(worst, int(high))
    case.assertLessEqual(worst, 2, f"render differs from GameMaker by up to {worst} levels in {difference.getbbox()}")
