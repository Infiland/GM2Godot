from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal, TypeAlias

from src.conversion.gml_transpiler_parts.gml_api_manifest import (
    GAMEMAKER_LTS_MANUAL_ROOT,
    GMLAPISupportStatus,
    category_issue_numbers,
    gamemaker_lts_manual_url,
    reference_page,
    support_counts_by_section,
)

GMLManualDiagnosticPolicy: TypeAlias = Literal[
    "none",
    "compatibility_report",
    "source_diagnostic",
    "explicit_unsupported",
    "out_of_scope",
]


@dataclass(frozen=True)
class GMLManualScopeEntry:
    key: str
    title: str
    section: str
    status: GMLAPISupportStatus
    issue_number: int
    owner_area: str
    diagnostic_policy: GMLManualDiagnosticPolicy
    docs_url: str
    manifest_categories: tuple[str, ...]
    test_paths: tuple[str, ...]
    notes: str


@dataclass(frozen=True)
class GMLManualScopeCategoryReport:
    section: str
    implemented: int
    partial: int
    planned: int
    unsupported: int
    out_of_scope: int

    @property
    def total(self) -> int:
        return (
            self.implemented
            + self.partial
            + self.planned
            + self.unsupported
            + self.out_of_scope
        )


_OVERVIEW = "GameMaker_Language/GML_Overview/"
_REFERENCE = "GameMaker_Language/GML_Reference/"
_ASSETS = "GML Reference: Asset Management"


def _entry(
    key: str,
    title: str,
    issue_number: int,
    owner_area: str,
    manifest_categories: tuple[str, ...],
    test_paths: tuple[str, ...],
    notes: str,
    *,
    section: str = "GML Code Overview",
    docs: str = _OVERVIEW + "GML_Overview.htm",
    status: GMLAPISupportStatus = "partial",
    policy: GMLManualDiagnosticPolicy = "compatibility_report",
) -> GMLManualScopeEntry:
    return GMLManualScopeEntry(
        key=key,
        title=title,
        section=section,
        status=status,
        issue_number=issue_number,
        owner_area=owner_area,
        diagnostic_policy=policy,
        docs_url=gamemaker_lts_manual_url(docs),
        manifest_categories=manifest_categories,
        test_paths=test_paths,
        notes=notes,
    )


_MANUAL_SCOPE_ENTRIES: tuple[GMLManualScopeEntry, ...] = (
    _entry(
        "overview_basic_code_structure", "Basic Code Structure", 579, "compiler frontend",
        ("Foundation", "Runtime Function Dispatch"), ("tests/test_gml_transpiler.py",),
        "Parsing and emission exist, but full source mapping is tracked by #579.",
        policy="source_diagnostic",
    ),
    _entry(
        "overview_runtime_functions", "Runtime Functions", 578, "API manifest and function dispatch",
        ("Runtime Function Dispatch",), ("tests/test_gml_api_manifest.py",),
        "Runtime dispatch is broad but still split from the manifest source of truth.",
    ),
    _entry(
        "overview_variables_scope", "Variables And Variable Scope", 582, "scope analysis and runtime variables",
        ("Foundation", "Cross-Instance Addressing"), ("tests/test_gml_transpiler.py",),
        "Lookup precedence is encoded for locals, globals, assets, builtins, statics, and scoped instance "
        "targets; unresolved dynamic lookup edge cases remain partial.",
        policy="source_diagnostic",
    ),
    _entry(
        "overview_data_types", "Data Types", 581, "runtime value model",
        ("Foundation", "Maths and Numbers", "Strings"), ("tests/test_gml_runtime.py",),
        "Runtime helpers centralize truthiness, equality, ordering, NaN, infinity, undefined, and string "
        "conversion semantics; exact string and handle edge cases remain partial.",
    ),
    _entry(
        "overview_conditionals", "if / else and Conditional Operators", 581,
        "expression parser and runtime value model",
        ("Foundation",), ("tests/test_gml_transpiler.py",),
        "Conditional expression output routes through runtime truthiness helpers; uncovered expression contexts "
        "remain partial.",
        policy="source_diagnostic",
    ),
    _entry(
        "overview_cross_instance_addressing", "Addressing Variables In Other Instances", 582,
        "cross-instance addressing",
        ("Cross-Instance Addressing", "Instances"),
        ("tests/test_gml_transpiler.py", "tests/test_instance_registry_godot.py"),
        "Selectors exist, but parent targeting and nested self/other parity remain open.",
        policy="source_diagnostic",
    ),
    _entry(
        "overview_expressions_operators", "Expressions And Operators", 580, "expression parser and emitter",
        ("Foundation", "Arrays", "Accessors"), ("tests/test_gml_transpiler.py",),
        "Mutation expressions and assignment result semantics are tracked by #580.",
        policy="source_diagnostic",
    ),
    _entry(
        "overview_script_functions", "Script Functions And Variables", 584, "script/function lowering",
        ("Script Functions",), ("tests/test_scripts.py", "tests/test_script_runtime_godot.py"),
        "Script wrappers preserve callable identity for registry/global lookups; unsupported multi-function "
        "current-script assets emit migration diagnostics.",
    ),
    _entry(
        "overview_methods", "Method Variables", 584, "method binding runtime",
        ("Script Functions", "Foundation"), ("tests/test_gml_transpiler.py",),
        "Bound methods expose self/index helpers and compare identity by bound self plus method index.",
    ),
    _entry(
        "overview_statics_constructors", "Static Variables, Structs, Constructors, Arrays, Accessors", 584,
        "structs, constructors, statics, arrays, and accessors",
        ("Arrays", "Accessors", "Foundation", "Script Functions"),
        ("tests/test_gml_transpiler.py", "tests/test_gml_runtime.py"),
        "Constructor static chains, inherited statics, closure-backed function literals, and accessor edge "
        "cases have focused runtime coverage.",
    ),
    _entry(
        "language_control_flow", "Control Flow Statements", 585, "statement parser and event inheritance",
        ("Foundation",), ("tests/test_gml_transpiler.py", "tests/test_objects.py"),
        "Finally preserves abrupt control flow, switch continue targets outer loops, delete covers "
        "member/accessor targets, and event inheritance has generated callback coverage.",
        section="GML Language Features", docs=_OVERVIEW + "Language_Features.htm", policy="source_diagnostic",
    ),
    _entry(
        "language_preprocessor_macros", "Preprocessor, Macros, And Directives", 586, "preprocessor",
        ("Preprocessor",), ("tests/test_gml_transpiler.py", "tests/test_scripts.py", "tests/test_objects.py"),
        "The LTS topic documents #macro and configuration overrides. Boolean/comparison conditionals and other "
        "C-style directives are GM2Godot compatibility extensions with explicit unsupported-directive "
        "diagnostics.",
        section="GML Language Features", docs=_OVERVIEW + "Variables/Constants.htm", policy="source_diagnostic",
    ),
    _entry(
        "reference_variable_functions", "Variable Functions", 582, "runtime variable helpers",
        ("Foundation", "Cross-Instance Addressing"), ("tests/test_gml_runtime.py",),
        "Dynamic variable helpers are partial and should be cross-checked with manifest coverage.",
        section="GML Reference: Variable And Array Functions", docs=reference_page("Variable_Functions"),
    ),
    _entry(
        "reference_array_functions", "Array Functions", 583, "array/accessor runtime",
        ("Arrays", "Accessors"), ("tests/test_gml_runtime.py",),
        "Array helpers and nested accessor mutation caching exist; exact copy/reference behavior remains partial.",
        section="GML Reference: Variable And Array Functions",
        docs=_REFERENCE + "Variable_Functions/Array_Functions.htm",
    ),
    _entry(
        "reference_asset_management", "General Asset Management", 587, "project graph and asset registry",
        ("Asset Management",), ("tests/test_asset_registry.py",),
        "Asset registry exists; full project graph, tags, configs, groups, and dynamic assets remain open.",
        section=_ASSETS, docs=reference_page("Asset_Management"),
    ),
    _entry(
        "reference_animation_curves", "Animation Curves", 591, "animation curve converter",
        ("Asset Management", "Sequences and Timelines"), (),
        "Animation curve conversion is planned with paths, tilesets, tilemaps, and curves.",
        section=_ASSETS, docs=reference_page("Asset_Management/Animation_Curves"), status="planned",
    ),
    _entry(
        "reference_audio", "Audio And Sounds", 601, "audio converter and runtime",
        ("Audio",), ("tests/test_audio_runtime_godot.py", "tests/test_sounds.py"),
        "Playback subset exists; emitters, listeners, groups, recording, sync groups, and async payloads remain open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Audio"),
    ),
    _entry(
        "reference_extensions", "Extensions", 593, "extension import and mappings",
        ("Extensions", "Platform Services"), ("tests/test_gml_transpiler.py",),
        "Extension functions require mappings today; metadata and native/plugin stubs are tracked by #593.",
        section=_ASSETS, docs=reference_page("Asset_Management/Extensions"), policy="explicit_unsupported",
    ),
    _entry(
        "reference_fonts", "Fonts", 602, "font converter and text runtime",
        ("Asset Management", "Drawing Sprites Text Fonts"),
        (
            "tests/test_fonts.py", "tests/test_font_atlas.py", "tests/test_font_text_godot.py",
            "tests/test_font_view_render_godot.py", "tests/test_draw_sprite_text_godot.py",
        ),
        "Baked font atlases convert to fixed-size bitmap fonts with GameMaker glyph metrics, kerning, and text "
        "layout; sprite fonts, runtime font functions, and SDF effects remain open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Fonts"),
    ),
    _entry(
        "reference_instances_objects", "Instances And Objects", 604, "object converter and instance runtime",
        ("Instances", "Cross-Instance Addressing"),
        ("tests/test_objects.py", "tests/test_instance_registry_godot.py"),
        "Object and instance basics exist; lifecycle, activation, parent targeting, and dynamic APIs remain open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Instances"),
    ),
    _entry(
        "reference_particles", "Particle Systems", 707, "particle asset converter and runtime",
        ("Particles GPU Effects",),
        ("tests/test_particles_runtime_godot.py", "tests/test_authored_particles_godot.py"),
        "Authored systems, embedded types, emitters, room elements, and common visual properties convert; "
        "legacy field modifiers remain diagnostic-only.",
        section=_ASSETS, docs=reference_page("Asset_Management/Particle_Systems"),
    ),
    _entry(
        "reference_paths", "Paths", 591, "path converter and runtime",
        ("Paths and Motion Planning", "Motion Helpers"),
        ("tests/test_path_registry.py", "tests/test_paths_godot.py", "tests/test_paths_motion_godot.py"),
        "Path assets, path_add editing and path following match the runner; draw_path remains open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Paths"),
    ),
    _entry(
        "reference_rooms_layers", "Rooms, Layers, Tilesets, And Tilemaps", 590, "room/layer/tilemap converters",
        ("Rooms and Layers", "Cameras and Display", "Asset Management"),
        ("tests/test_rooms.py", "tests/test_layers_runtime_godot.py", "tests/test_tilesets.py"),
        "Room/layer basics exist; dynamic elements, inheritance, views, filters, and full tile data remain open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Rooms"),
    ),
    _entry(
        "reference_sequences_timelines", "Sequences And Timelines", 592, "sequence/timeline converter and runtime",
        ("Sequences and Timelines",), ("tests/test_sequences_timelines_godot.py",),
        "Supported authored tracks, keyframes, transforms, effects, moments, broadcasts, nesting, and timeline "
        "GML scheduling are converted; runtime track authoring, object overrides, curves, and unsupported track "
        "families remain explicit non-goals.",
        section=_ASSETS, docs=reference_page("Asset_Management/Sequences"),
    ),
    _entry(
        "reference_shaders", "Shaders", 602, "shader converter and runtime",
        ("Shaders",), ("tests/test_shaders.py", "tests/test_shader_runtime_godot.py"),
        "Basic source conversion exists; full GLSL ES to Godot shader translation remains open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Shaders"),
    ),
    _entry(
        "reference_sprites_textures", "Sprites, Textures, And Texture Groups", 602,
        "sprite converter and texture runtime",
        ("Sprites and Textures", "Drawing Sprites Text Fonts", "Particles GPU Effects"),
        ("tests/test_sprites.py", "tests/test_draw_sprite_text_godot.py"),
        "Sprite conversion is broad; dynamic sprite/texture APIs, skeletal, masks, and texture groups remain open.",
        section=_ASSETS, docs=reference_page("Asset_Management/Sprites"),
    ),
    _entry(
        "reference_game_control", "General Game Control", 604, "room/game flow runtime",
        ("General Game Control", "Time"), ("tests/test_room_game_flow_godot.py", "tests/test_time_alarms_godot.py"),
        "Room flow subset exists; lifecycle ordering, persistence, and full timing are tracked by #604/#595.",
        section="GML Reference: General Game Control", docs=reference_page("General_Game_Control"),
    ),
    _entry(
        "reference_movement_collisions", "Movement, Collisions, And Motion Planning", 605,
        "movement, collision, path, and physics runtime",
        ("Movement and Collisions", "Motion Helpers", "Paths and Motion Planning"),
        ("tests/test_motion_helpers_godot.py", "tests/test_collision_queries_godot.py"),
        "Movement and query subsets exist; exact masks, parent matching, MP grids, and physics integration "
        "remain open.",
        section="GML Reference: Movement And Collisions", docs=reference_page("Movement_And_Collisions"),
    ),
    _entry(
        "reference_drawing", "Drawing, GPU, Surfaces, Text, Particles, Textures, And Video", 602,
        "draw, GPU, surface, sprite, and video runtime",
        (
            "Drawing Basic Forms", "Drawing Sprites Text Fonts", "Drawing Surfaces", "Particles GPU Effects",
            "Shaders", "Sprites and Textures",
        ),
        (
            "tests/test_draw_basic_godot.py", "tests/test_draw_surfaces_godot.py",
            "tests/test_gpu_draw_state_godot.py",
        ),
        "Many draw subsets exist; advanced GPU state, primitives, video, surfaces, and texture fidelity remain open.",
        section="GML Reference: Drawing", docs=reference_page("Drawing"),
    ),
    _entry(
        "reference_cameras_display", "Cameras, Display, Window, Views, And GUI", 603, "camera/display runtime",
        ("Cameras and Display",), ("tests/test_cameras_display_godot.py",),
        "Camera/display subset exists; multi-view, view surfaces, window APIs, and GUI edge cases remain open.",
        section="GML Reference: Cameras And Display", docs=reference_page("Cameras_And_Display"),
    ),
    _entry(
        "reference_game_input", "Device, Gamepad, Gesture, Keyboard, Mouse, And Virtual Input", 596,
        "input runtime and event dispatch",
        ("Game Input",), ("tests/test_game_input_godot.py", "tests/conversion/events/test_keyboard_events.py"),
        "Polling subset exists; event dispatch, gestures, touch, IME, and exact pressed/released timing remain open.",
        section="GML Reference: Game Input", docs=reference_page("Game_Input"),
    ),
    _entry(
        "reference_data_structures", "Data Structures", 600, "data structure runtime",
        ("Data Structures Sequential", "Data Structures Maps", "Data Structures Grids", "Accessors"),
        ("tests/test_ds_collections_godot.py",),
        "Core DS operations exist; accessor reads/writes return undefined for missing or destroyed handles, "
        "while serialization, sorting, and handle reuse remain partial.",
        section="GML Reference: Data Structures", docs=reference_page("Data_Structures"),
    ),
    _entry(
        "reference_strings", "Strings", 581, "string runtime",
        ("Strings",), ("tests/test_gml_runtime.py",),
        "String helpers use Godot Unicode codepoint operations; byte length, formatting, locale case mapping, "
        "and template interpolation remain partial.",
        section="GML Reference: Strings", docs=reference_page("Strings"),
    ),
    _entry(
        "reference_maths_numbers", "Maths, Numbers, Date, Time, And Matrices", 581, "maths and number runtime",
        ("Maths and Numbers", "Time"), ("tests/test_math_random_godot.py", "tests/test_time_alarms_godot.py"),
        "Math/random subsets exist; determinism, date/time encoding, matrix APIs, and edge values remain open.",
        section="GML Reference: Maths And Numbers", docs=reference_page("Maths_And_Numbers"),
    ),
    _entry(
        "reference_flex_time_sources", "Flex Panels And Time Sources", 594, "flex panel and time source runtime",
        ("Flex Panels", "Time"), ("tests/test_flex_panels_godot.py", "tests/test_time_alarms_godot.py"),
        "Runtime subsets exist; full Yoga-equivalent layout and time-source lifecycle remain open.",
        section="GML Reference: Flex Panels And Time Sources", docs=reference_page("Flex_Panels"),
    ),
    _entry(
        "reference_physics", "Physics", 605, "physics runtime and object fixture import",
        ("Physics", "Movement and Collisions"), ("tests/test_physics_runtime_godot.py",),
        "Physics subset exists; fixture import, world scale, collision filters, joints, particles, and "
        "callbacks remain open.",
        section="GML Reference: Physics", docs=reference_page("Physics"),
    ),
    _entry(
        "reference_async_network_files_buffers", "Async, Networking, Web, Files, And Buffers", 600,
        "async, networking, files, and buffer runtime",
        ("Asynchronous Functions", "Networking", "Files INI JSON", "Buffers"),
        (
            "tests/test_async_http_godot.py", "tests/test_networking_godot.py",
            "tests/test_files_ini_json_godot.py", "tests/test_buffers_godot.py",
        ),
        "Core subsets exist; async payload lifecycles, web, binary fidelity, and full file/network APIs remain open.",
        section="GML Reference: Async, Networking, Web, Files, Buffers",
        docs=reference_page("Asynchronous_Functions"),
    ),
    _entry(
        "reference_platform_os_debug_gc", "Platform, OS, Debug, GC, Media, And Services", 606,
        "platform hooks and OS/debug runtime",
        ("OS Compiler Debug GC", "OS and Device Media", "Platform Services"),
        ("tests/test_os_debug_gc_godot.py", "tests/test_platform_services_godot.py"),
        "Hook-backed subset exists; media/device APIs and SDK integrations remain open.",
        section="GML Reference: Platform, OS, Debug, GC", docs=reference_page("OS_And_Compiler"),
    ),
    _entry(
        "generated_godot_architecture", "Generated Godot Architecture And Validation", 607,
        "Godot project generation",
        ("Full-Game Fixtures",), ("tests/test_project_godot.py", "tests/test_simple_topdown_conversion.py"),
        "Generated projects exist; deterministic paths/resources and headless validation are tracked by #607/#609.",
        section="Generated Godot Architecture", docs=_REFERENCE + "GML_Reference.htm",
    ),
)

_MANUAL_SCOPE_ENTRY_BY_KEY = {entry.key: entry for entry in _MANUAL_SCOPE_ENTRIES}


def iter_gml_manual_scope_entries() -> Iterable[GMLManualScopeEntry]:
    return _MANUAL_SCOPE_ENTRIES


def get_gml_manual_scope_entry(key: str) -> GMLManualScopeEntry | None:
    return _MANUAL_SCOPE_ENTRY_BY_KEY.get(key)


def generate_gml_manual_scope_report() -> tuple[GMLManualScopeCategoryReport, ...]:
    totals = support_counts_by_section((entry.section, entry.status) for entry in _MANUAL_SCOPE_ENTRIES)
    return tuple(
        GMLManualScopeCategoryReport(
            section=section,
            implemented=counts["implemented"],
            partial=counts["partial"],
            planned=counts["planned"],
            unsupported=counts["unsupported"],
            out_of_scope=counts["out_of_scope"],
        )
        for section, counts in totals.items()
    )


def render_gml_manual_scope_markdown() -> str:
    lines = [
        "# GML Manual Scope Coverage",
        "",
        "| Manual category | Implemented | Partial | Planned | Unsupported | Out of scope | Total |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in generate_gml_manual_scope_report():
        lines.append(
            f"| {row.section} | {row.implemented} | {row.partial} | "
            f"{row.planned} | {row.unsupported} | {row.out_of_scope} | {row.total} |"
        )

    lines.extend(["", "## Entries"])
    current_section = ""
    for entry in _MANUAL_SCOPE_ENTRIES:
        if entry.section != current_section:
            current_section = entry.section
            lines.extend(["", f"### {current_section}"])
        tests = ", ".join(f"`{path}`" for path in entry.test_paths) or "No direct test path yet"
        manifest_categories = ", ".join(f"`{category}`" for category in entry.manifest_categories)
        lines.append(
            f"- **{entry.title}**: `{entry.status}`, issue #{entry.issue_number}, "
            f"owner `{entry.owner_area}`, diagnostics `{entry.diagnostic_policy}`, "
            f"manifest {manifest_categories}, tests {tests}. {entry.docs_url}"
        )
    return "\n".join(lines)


def validate_gml_manual_scope_against_manifest() -> tuple[str, ...]:
    problems: list[str] = []
    seen_keys: set[str] = set()
    manifest_categories = set(category_issue_numbers())
    covered_manifest_categories: set[str] = set()

    for entry in _MANUAL_SCOPE_ENTRIES:
        if entry.key in seen_keys:
            problems.append(f"Duplicate manual scope key: {entry.key}")
        seen_keys.add(entry.key)

        if not entry.docs_url.startswith(GAMEMAKER_LTS_MANUAL_ROOT):
            problems.append(f"Manual scope entry {entry.key} has non-GameMaker docs URL")
        if not entry.owner_area:
            problems.append(f"Manual scope entry {entry.key} has no owner area")
        if not entry.manifest_categories:
            problems.append(f"Manual scope entry {entry.key} has no manifest categories")

        for category in entry.manifest_categories:
            if category not in manifest_categories:
                problems.append(
                    f"Manual scope entry {entry.key} references unknown manifest category {category}"
                )
            else:
                covered_manifest_categories.add(category)

    for category in sorted(manifest_categories - covered_manifest_categories):
        problems.append(f"Manifest category {category} has no manual scope entry")

    return tuple(problems)
