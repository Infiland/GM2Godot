from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Pattern, TypeAlias

RuntimeSymbolKind: TypeAlias = Literal["class", "const", "static_func", "static_var"]

RUNTIME_SEGMENT_DIR = Path(__file__).with_name("segments")
RUNTIME_SEGMENT_MODULE_PREFIX = "src.conversion.gml_runtime_parts.segments."


@dataclass(frozen=True)
class RuntimeSegmentDefinition:
    file_name: str
    description: str
    depends_on: tuple[str, ...] = ()
    test_modules: tuple[str, ...] = ()

    @property
    def module_name(self) -> str:
        return f"{RUNTIME_SEGMENT_MODULE_PREFIX}{self.file_name.removesuffix('.gd')}"

    @property
    def path(self) -> Path:
        return RUNTIME_SEGMENT_DIR / self.file_name


@dataclass(frozen=True)
class RuntimeProvidedSymbol:
    name: str
    kind: RuntimeSymbolKind
    segment_name: str
    line: int


@dataclass(frozen=True)
class RuntimeAPIIndexEntry:
    api_name: str
    category: str
    status: str
    runtime_support: str
    smoke_coverage: str
    docs_url: str
    issue_number: int
    owner_module: str
    segment_name: str | None
    segment_path: str | None
    runtime_symbol: str | None
    test_modules: tuple[str, ...]


# Some segments share a numeric prefix. Refer to dependencies by their full filename.
_PRELUDE = "00_prelude.gd"
_ASSETS = "15_asset_registry.gd"
_HANDLES = "10_handles_and_instances.gd"
_LAYERS = "11_layers.gd"
_METHODS = "20_methods_and_exceptions.gd"
_ARITHMETIC = "30_numeric_arithmetic.gd"
_MATHS = "35_maths_numbers.gd"
_ARRAYS = "40_arrays_structs_variables.gd"
_COLLISION = "45_collision_queries.gd"
_MOTION = "46_motion_helpers.gd"
_PATHS = "47_paths_motion_planning.gd"
_DRAWING = "48_drawing_basic_forms.gd"
_SURFACES = "49_drawing_surfaces.gd"
_PIPELINE = "50_draw_pipeline.gd"
_PARTICLES = "51_particles.gd"
_CAMERAS = "52_cameras_display.gd"
_INPUT = "53_game_input.gd"
_AUDIO = "54_audio_runtime.gd"
_ROOMS = "55_room_game_flow.gd"
_TIME = "56_time_alarms.gd"
_COLLECTIONS = "57_ds_lists_stacks_queues.gd"
_STATIC_TYPES = "50_static_types_and_clone.gd"
_CONVERSION = "60_conversion_helpers.gd"
_SEQUENCES = "61_sequences_timelines.gd"
_BUFFERS = "66_buffers.gd"
_ASYNC = "67_async_runtime.gd"
_HANDLE_STRINGS = "70_handle_string_helpers.gd"
_OS = "72_os_debug_gc.gd"
_GAME_STEP = "74_game_step.gd"


def _segment(
    file_name: str,
    description: str,
    *tests: str,
    depends_on: tuple[str, ...] = (_PRELUDE,),
) -> RuntimeSegmentDefinition:
    return RuntimeSegmentDefinition(
        file_name=file_name,
        description=description,
        depends_on=depends_on,
        test_modules=tuple(f"tests/test_{name}.py" for name in tests),
    )


RUNTIME_SEGMENTS: tuple[RuntimeSegmentDefinition, ...] = (
    _segment(
        _PRELUDE, "Core GML value classes, constants, and primitive type predicates.",
        "gml_runtime",
        depends_on=(),
    ),
    _segment(
        _ASSETS, "Asset lookup, legacy ids, dynamic asset registration, and asset tags.",
        "asset_registry", "gml_runtime",
    ),
    _segment(
        _HANDLES, "Generic handles, instance registry, selectors, and built-in globals.",
        "gml_runtime", "instance_registry_godot",
    ),
    _segment(
        _LAYERS, "Layer and layer-element handles backed by Godot scene nodes.",
        "layers_runtime_godot",
        depends_on=(_PRELUDE, _HANDLES),
    ),
    _segment(
        _METHODS, "Method binding, script calling, exceptions, and unsupported-call helpers.",
        "gml_runtime",
    ),
    _segment(
        _ARITHMETIC, "GML arithmetic, comparison, nullish, and boolean operators.",
        "gml_runtime", "gml_value_semantics_godot",
    ),
    _segment(
        _MATHS, "Math, number conversion, random, and geometry helpers.",
        "gml_runtime", "math_random_godot", "gml_value_semantics_godot",
        depends_on=(_PRELUDE, _ARITHMETIC),
    ),
    _segment(
        _ARRAYS, "Array, struct, static, dynamic variable, and selector access helpers.",
        "gml_runtime", "objects",
        depends_on=(_PRELUDE, _HANDLES, _METHODS, _ARITHMETIC),
    ),
    _segment(
        _COLLISION, "GameMaker bounding boxes, collision masks, collision queries and collision events.",
        "collision_queries_godot", "collision_events_godot", "precise_collision_masks_godot",
        depends_on=(_PRELUDE, _HANDLES, _ASSETS, _MATHS, _ARRAYS),
    ),
    _segment(
        "45_collision_tilemaps.gd", "GameMaker collision queries against tilemap elements and their tiles.",
        "tilemap_collisions_godot",
        depends_on=(_PRELUDE, _HANDLES, _LAYERS, _COLLISION),
    ),
    _segment(
        _MOTION, "Motion, direction, friction, and wrapping helpers.",
        "motion_helpers_godot",
        depends_on=(_PRELUDE, _ARITHMETIC, _MATHS, _COLLISION),
    ),
    _segment(
        _PATHS, "Path asset state, path following, and route planning helpers.",
        "paths_motion_godot",
        depends_on=(_PRELUDE, _MATHS, _MOTION),
    ),
    _segment(
        "47_motion_planning_steps.gd", "move_and_collide, mp_linear_step, mp_potential_step and mp_grid_add_instances.",
        "motion_planning_steps_godot", "move_and_collide_tilemaps_godot",
        depends_on=(_PRELUDE, _HANDLES, _MATHS, _COLLISION, _MOTION, _PATHS),
    ),
    _segment(
        _DRAWING, "Draw state, primitive drawing, sprite, text, texture, and video helpers.",
        "draw_basic_godot", "draw_sprite_text_godot", "font_text_godot", "font_view_render_godot",
        depends_on=(_PRELUDE, _HANDLES, _ASSETS),
    ),
    _segment(
        _SURFACES, "Surface handles, application surface state, and surface draw targets.",
        "draw_surfaces_godot",
        depends_on=(_PRELUDE, _HANDLES, _DRAWING),
    ),
    _segment(
        _PIPELINE, "Draw event dispatch, RenderingServer draw sinks, GPU state segments, and depth ordering.",
        "draw_event_dispatch_godot", "draw_pipeline_godot",
        depends_on=(_PRELUDE, _HANDLES, _DRAWING, _SURFACES),
    ),
    _segment(
        _PARTICLES, "Particle system, type, emitter, and built-in effect helpers.",
        "particles_runtime_godot",
        depends_on=(_PRELUDE, _HANDLES, _DRAWING),
    ),
    _segment(
        _CAMERAS, "Camera, view, window, display, cursor, and GUI metric helpers.",
        "cameras_display_godot",
        depends_on=(_PRELUDE, _HANDLES),
    ),
    _segment(
        _INPUT, "Keyboard, mouse, gamepad, gesture, and virtual-keyboard helpers.",
        "game_input_godot",
    ),
    _segment(
        _AUDIO, "Audio bus, emitter, listener, sync-group, and playback helpers.",
        "audio_runtime_godot", "audio_gain_fades_godot",
        depends_on=(_PRELUDE, _HANDLES, _ASSETS),
    ),
    _segment(
        _ROOMS, "Room order, game flow, transitions, and restart/end behavior.",
        "room_game_flow_godot",
        depends_on=(_PRELUDE, _HANDLES, _LAYERS, _ASSETS, _PARTICLES, _CAMERAS),
    ),
    _segment(
        _TIME, "Date, time, delta-time, and alarm helpers.",
        "time_alarms_godot",
        depends_on=(_PRELUDE, _ARITHMETIC),
    ),
    _segment(
        "56_dates.gd", "Date functions, the local time zone's rules, and date_set_timezone.",
        "dates_godot",
        depends_on=(_PRELUDE, _MATHS),
    ),
    _segment(
        "56_object_variable_definitions.gd",
        "Object Variable Definitions and room instance overrides run before the Create event.",
        "variable_definitions_godot",
        depends_on=(_PRELUDE, _HANDLES, _ROOMS, _TIME),
    ),
    _segment(
        _COLLECTIONS, "List, stack, queue, and priority data structure handles with destroyed-handle guards.",
        "ds_collections_godot",
        depends_on=(_PRELUDE, _HANDLES),
    ),
    _segment(
        "58_ds_maps.gd",
        "Map data structure handles, accessors, destroyed-handle guards, JSON bridges, and persistence.",
        "ds_collections_godot",
        depends_on=(_PRELUDE, _HANDLES, _COLLECTIONS),
    ),
    _segment(
        "59_ds_grids.gd",
        "Grid data structure handles, accessors, regions, math operations, and destroyed-handle guards.",
        "ds_collections_godot",
        depends_on=(_PRELUDE, _HANDLES),
    ),
    _segment(
        _STATIC_TYPES, "Deep clone helpers, equality and ordering value semantics, and static type metadata.",
        "gml_runtime", "gml_value_semantics_godot",
        depends_on=(_PRELUDE, _METHODS, _MATHS, _ARRAYS),
    ),
    _segment(
        _CONVERSION, "String, real, integer, boolean, and cross-type conversion helpers.",
        "gml_runtime",
        depends_on=(_PRELUDE, _STATIC_TYPES),
    ),
    _segment(
        _SEQUENCES, "Sequence and timeline asset/runtime lifecycle helpers.",
        "sequences_timelines_godot",
        depends_on=(_PRELUDE, _HANDLES, _ASSETS, _TIME),
    ),
    _segment(
        "62_authored_sequence_tracks.gd",
        "Authored sequence track, keyframe, nested playback, effect, and broadcast evaluation.",
        "sequences_timelines_godot",
        depends_on=(_HANDLES, _DRAWING, _AUDIO, _TIME, _SEQUENCES),
    ),
    _segment(
        "65_files_ini_json.gd", "Filesystem, text file, binary file, INI, and JSON helpers.",
        "files_ini_json_godot",
        depends_on=(_PRELUDE, _HANDLES, _CONVERSION),
    ),
    _segment(
        _BUFFERS, "Buffer handles, binary read/write, compression, hashing, and checksums.",
        "buffers_godot",
        depends_on=(_PRELUDE, _HANDLES, _CONVERSION),
    ),
    _segment(
        _ASYNC, "Async queue, async_load payload, HTTP request, and dispatch helpers.",
        "async_http_godot",
        depends_on=(_PRELUDE, _HANDLES, _BUFFERS),
    ),
    _segment(
        "68_networking.gd", "TCP/UDP socket handles and async networking payload helpers.",
        "networking_godot",
        depends_on=(_PRELUDE, _HANDLES, _BUFFERS, _ASYNC),
    ),
    _segment(
        "69_physics.gd", "Physics world/body/fixture/joint compatibility helpers.",
        "physics_runtime_godot",
        depends_on=(_PRELUDE, _HANDLES),
    ),
    _segment(
        _HANDLE_STRINGS, "Handle parsing, Unicode codepoint string helpers, hashing, and value serialization helpers.",
        "gml_runtime",
        depends_on=(_PRELUDE, _HANDLES, _CONVERSION),
    ),
    _segment(
        "71_flex_panels.gd", "Flex panel node registry, layout properties, and compatibility diagnostics.",
        "flex_panels_godot",
        depends_on=(_PRELUDE, _HANDLES),
    ),
    _segment(
        _OS, "OS, environment, clipboard, debug, weak-reference, and GC helpers.",
        "os_debug_gc_godot",
        depends_on=(_PRELUDE, _METHODS, _CONVERSION),
    ),
    _segment(
        "73_platform_services.gd", "Platform service bridge hooks for Steam, achievements, media, and OS services.",
        "platform_services_godot",
        depends_on=(_PRELUDE, _ASYNC, _OS),
    ),
    _segment(
        _GAME_STEP, "GameMaker step loop: frame pump, image animation, Other events, and room-change abort.",
        "game_step_godot", "event_scheduler_godot",
        depends_on=(_PRELUDE, _ASSETS, _COLLISION, _CAMERAS, _INPUT, _ROOMS, _TIME, _ASYNC),
    ),
    _segment(
        "75_instance_activation.gd",
        "Instance deactivation and activation: active lists, regions, layers, and node processing.",
        "instance_deactivation_godot",
        depends_on=(_PRELUDE, _HANDLES, _LAYERS, _COLLISION, _PIPELINE, _STATIC_TYPES),
    ),
    _segment(
        "76_instance_change.gd",
        "instance_change: Destroy, Clean Up and Create events, the node's switch to the new object's script "
        "and the rest of the calling event.",
        "instance_change_godot",
        depends_on=(_PRELUDE, _HANDLES, _COLLISION, _PIPELINE, _INPUT, _ROOMS, _TIME, _HANDLE_STRINGS, _GAME_STEP),
    ),
    _segment(
        "80_static_hash_clone_error.gd", "Late compatibility wrappers for static, hash, clone, and error helpers.",
        "gml_runtime",
        depends_on=(_PRELUDE, _METHODS, _STATIC_TYPES, _CONVERSION),
    ),
)

_SEGMENT_BY_NAME = {segment.file_name: segment for segment in RUNTIME_SEGMENTS}
_SYMBOL_PATTERNS: tuple[tuple[RuntimeSymbolKind, Pattern[str]], ...] = (
    ("class", re.compile(r"^class\s+([A-Za-z_][A-Za-z0-9_]*)\b")),
    ("const", re.compile(r"^const\s+([A-Za-z_][A-Za-z0-9_]*)\b")),
    ("static_var", re.compile(r"^static\s+var\s+([A-Za-z_][A-Za-z0-9_]*)\b")),
    ("static_func", re.compile(r"^static\s+func\s+([A-Za-z_][A-Za-z0-9_]*)\b")),
)


def runtime_segment_names() -> tuple[str, ...]:
    return tuple(segment.file_name for segment in RUNTIME_SEGMENTS)


def runtime_segment_for_owner_module(owner_module: str) -> RuntimeSegmentDefinition | None:
    if not owner_module.startswith(RUNTIME_SEGMENT_MODULE_PREFIX):
        return None
    segment_name = f"{owner_module.removeprefix(RUNTIME_SEGMENT_MODULE_PREFIX)}.gd"
    return _SEGMENT_BY_NAME.get(segment_name)


def iter_runtime_segment_symbols(
    segments: tuple[RuntimeSegmentDefinition, ...] = RUNTIME_SEGMENTS,
) -> tuple[RuntimeProvidedSymbol, ...]:
    symbols: list[RuntimeProvidedSymbol] = []
    for segment in segments:
        if not segment.path.is_file():
            continue
        for line_number, line in enumerate(segment.path.read_text(encoding="utf-8").splitlines(), start=1):
            for kind, pattern in _SYMBOL_PATTERNS:
                match = pattern.match(line)
                if match is not None:
                    symbols.append(
                        RuntimeProvidedSymbol(
                            name=match.group(1),
                            kind=kind,
                            segment_name=segment.file_name,
                            line=line_number,
                        )
                    )
                    break
    return tuple(symbols)


def runtime_symbol_index() -> dict[str, RuntimeProvidedSymbol]:
    return {symbol.name: symbol for symbol in iter_runtime_segment_symbols()}


def duplicate_runtime_symbols() -> dict[str, tuple[RuntimeProvidedSymbol, ...]]:
    symbols_by_name: dict[str, list[RuntimeProvidedSymbol]] = {}
    for symbol in iter_runtime_segment_symbols():
        symbols_by_name.setdefault(symbol.name, []).append(symbol)
    return {
        name: tuple(symbols)
        for name, symbols in sorted(symbols_by_name.items())
        if len(symbols) > 1
    }


def runtime_api_index() -> dict[str, RuntimeAPIIndexEntry]:
    from src.conversion.gml_transpiler_parts.gml_api_manifest import (
        iter_gml_api_entries,
    )

    symbol_index = runtime_symbol_index()
    entries: dict[str, RuntimeAPIIndexEntry] = {}
    for api_entry in iter_gml_api_entries():
        segment = runtime_segment_for_owner_module(api_entry.owner_module)
        runtime_symbol = _runtime_symbol_for_api(api_entry.name, symbol_index)
        if segment is None and runtime_symbol is not None:
            segment = _SEGMENT_BY_NAME.get(runtime_symbol.segment_name)
        entries[api_entry.name] = RuntimeAPIIndexEntry(
            api_name=api_entry.name,
            category=api_entry.category,
            status=api_entry.status,
            runtime_support=api_entry.runtime_support,
            smoke_coverage=api_entry.smoke_coverage,
            docs_url=api_entry.docs_url,
            issue_number=api_entry.issue_number,
            owner_module=api_entry.owner_module,
            segment_name=segment.file_name if segment is not None else None,
            segment_path=str(segment.path) if segment is not None else None,
            runtime_symbol=runtime_symbol.name if runtime_symbol is not None else None,
            test_modules=segment.test_modules if segment is not None else (),
        )
    return entries


def validate_runtime_segment_files(
    segments: tuple[RuntimeSegmentDefinition, ...] = RUNTIME_SEGMENTS,
) -> tuple[str, ...]:
    declared_names = {segment.file_name for segment in segments}
    disk_names = {path.name for path in RUNTIME_SEGMENT_DIR.glob("*.gd")}
    errors: list[str] = []
    for file_name in sorted(declared_names - disk_names):
        errors.append(f"Runtime segment is declared but missing on disk: {file_name}")
    for file_name in sorted(disk_names - declared_names):
        errors.append(f"Runtime segment exists on disk but is not declared: {file_name}")
    return tuple(errors)


def validate_runtime_segment_dependencies(
    segments: tuple[RuntimeSegmentDefinition, ...] = RUNTIME_SEGMENTS,
) -> tuple[str, ...]:
    declared_names = [segment.file_name for segment in segments]
    declared_set = set(declared_names)
    seen: set[str] = set()
    errors: list[str] = []
    for segment in segments:
        if declared_names.count(segment.file_name) > 1:
            errors.append(f"Runtime segment is declared more than once: {segment.file_name}")
        for dependency in segment.depends_on:
            if dependency not in declared_set:
                errors.append(f"{segment.file_name} depends on unknown runtime segment {dependency}")
            elif dependency not in seen:
                errors.append(f"{segment.file_name} depends on {dependency}, which is ordered after it")
        seen.add(segment.file_name)
    return tuple(errors)


def validate_runtime_segments() -> tuple[str, ...]:
    errors: list[str] = []
    errors.extend(validate_runtime_segment_files())
    errors.extend(validate_runtime_segment_dependencies())
    for name, symbols in duplicate_runtime_symbols().items():
        locations = ", ".join(f"{symbol.segment_name}:{symbol.line}" for symbol in symbols)
        errors.append(f"Runtime symbol {name} is provided more than once: {locations}")
    return tuple(errors)


def assert_runtime_segments_valid() -> None:
    errors = validate_runtime_segments()
    if errors:
        raise RuntimeError("Invalid GML runtime segment manifest:\n" + "\n".join(errors))


def _runtime_symbol_for_api(
    api_name: str, symbol_index: dict[str, RuntimeProvidedSymbol]
) -> RuntimeProvidedSymbol | None:
    for candidate in (f"gml_{api_name}", api_name):
        symbol = symbol_index.get(candidate)
        if symbol is not None:
            return symbol
    return None
