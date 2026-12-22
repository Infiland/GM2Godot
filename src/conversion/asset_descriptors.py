"""Shared scalar conversions and Godot serialization for particle and sequence descriptors."""

import json
import math
from typing import Literal

from src.conversion.json_values import JsonObject, JsonValue


def render_descriptor(
    name: str,
    source_path: str,
    descriptor: JsonObject,
    resource_type: Literal["GMParticleSystem", "GMSequence"],
) -> str:
    kind = "particle" if resource_type == "GMParticleSystem" else "sequence"
    literal = json.dumps(descriptor, allow_nan=False, indent=2, sort_keys=True)
    return (
        '[gd_resource type="Resource" format=3]\n\n'
        "[resource]\n"
        f"resource_name = {json.dumps(name)}\n"
        f'metadata/gamemaker_resource_type = "{resource_type}"\n'
        f"metadata/gamemaker_source_path = {json.dumps(source_path)}\n"
        f"metadata/gamemaker_{kind}_descriptor = {literal}\n"
    )


def reference_name(value: JsonValue) -> str:
    if isinstance(value, str):
        return value
    if not isinstance(value, dict):
        return ""
    name = value.get("name")
    return name if isinstance(name, str) else ""


def number(value: JsonValue, default: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return default
    try:
        number = float(value)
    except ValueError:
        return default
    return number if math.isfinite(number) else default


def integer(value: JsonValue, default: int) -> int:
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return default
    try:
        return int(value)
    except (OverflowError, ValueError):
        return default


def boolean(value: JsonValue, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        normalized = value.strip().casefold()
        if normalized in {"true", "1", "yes"}:
            return True
        if normalized in {"false", "0", "no"}:
            return False
    return default


def string(value: JsonValue, default: str, *, allow_empty: bool = False) -> str:
    return value if isinstance(value, str) and (value or allow_empty) else default
