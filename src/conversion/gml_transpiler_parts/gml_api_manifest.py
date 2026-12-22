from __future__ import annotations

from collections import Counter
from dataclasses import KW_ONLY, dataclass
from typing import Iterable, Literal, TypeAlias

from .constants import DATE_RUNTIME_FUNCTIONS

GMLAPISupportStatus: TypeAlias = Literal[
    "implemented",
    "partial",
    "planned",
    "unsupported",
    "out_of_scope",
]
GMLAPISupportFlag: TypeAlias = Literal["yes", "partial", "no", "n/a"]


@dataclass(frozen=True)
class GMLAPIEntry:
    name: str
    category: str
    status: GMLAPISupportStatus
    issue_number: int
    owner_module: str
    parser_support: GMLAPISupportFlag
    emitter_support: GMLAPISupportFlag
    runtime_support: GMLAPISupportFlag
    smoke_coverage: GMLAPISupportFlag
    docs_url: str
    notes: str


@dataclass(frozen=True)
class GMLAPICategoryReport:
    category: str
    issue_number: int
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


GAMEMAKER_LTS_MANUAL_ROOT = "https://manual.gamemaker.io/lts/en/"
_GODOT_DOCS = "https://docs.godotengine.org/en/stable"

_CATEGORY_ISSUE_NUMBERS = {
    "Foundation": 482,
    "Runtime Function Dispatch": 483,
    "Asset Management": 484,
    "Instances": 485,
    "Cross-Instance Addressing": 486,
    "Movement and Collisions": 487,
    "Motion Helpers": 488,
    "Paths and Motion Planning": 489,
    "Drawing Basic Forms": 490,
    "Drawing Sprites Text Fonts": 491,
    "Drawing Surfaces": 492,
    "Cameras and Display": 493,
    "Game Input": 494,
    "Audio": 495,
    "General Game Control": 496,
    "Rooms and Layers": 566,
    "Sequences and Timelines": 567,
    "Time": 497,
    "Data Structures Sequential": 498,
    "Data Structures Maps": 499,
    "Data Structures Grids": 500,
    "Accessors": 501,
    "Arrays": 502,
    "Strings": 503,
    "Maths and Numbers": 504,
    "Files INI JSON": 505,
    "Buffers": 506,
    "Asynchronous Functions": 507,
    "Networking": 508,
    "Particles GPU Effects": 509,
    "Shaders": 510,
    "Physics": 511,
    "Script Functions": 512,
    "Preprocessor": 513,
    "Sprites and Textures": 568,
    "Flex Panels": 514,
    "OS Compiler Debug GC": 515,
    "OS and Device Media": 569,
    "Platform Services": 570,
    "Extensions": 517,
    "Full-Game Fixtures": 518,
}


def gamemaker_lts_manual_url(path: str) -> str:
    return GAMEMAKER_LTS_MANUAL_ROOT + path.lstrip("/")


_REFERENCE = "GameMaker_Language/GML_Reference/"
_OVERVIEW = "GameMaker_Language/GML_Overview/"
_SEGMENT = "src.conversion.gml_runtime_parts.segments."
_TRANSPILER = "src.conversion.gml_transpiler_parts."


def reference_page(topic: str) -> str:
    """A reference section and its landing page share the same name."""
    return f"{_REFERENCE}{topic}/{topic.rsplit('/', 1)[-1]}.htm"


def _pages(topic: str) -> str:
    return _REFERENCE + topic + "/{name}.htm"


@dataclass(frozen=True)
class _API:
    """One or more adjacent names sharing notes and any overrides to a section."""

    names: str | tuple[str, ...]
    notes: str
    _: KW_ONLY
    smoke: GMLAPISupportFlag | None = None
    status: GMLAPISupportStatus | None = None
    parser: GMLAPISupportFlag | None = None
    emitter: GMLAPISupportFlag | None = None
    runtime: GMLAPISupportFlag | None = None
    topic: str | None = None


@dataclass(frozen=True)
class _Section:
    """Common manual location, owner and support defaults for a run of APIs."""

    category: str
    owner: str
    topic: str
    _: KW_ONLY
    smoke: GMLAPISupportFlag = "yes"
    status: GMLAPISupportStatus = "implemented"
    parser: GMLAPISupportFlag = "n/a"
    emitter: GMLAPISupportFlag = "yes"
    runtime: GMLAPISupportFlag = "yes"

    def entries(self, *rows: _API) -> Iterable[GMLAPIEntry]:
        for row in rows:
            names = (row.names,) if isinstance(row.names, str) else row.names
            for name in names:
                yield GMLAPIEntry(
                    name=name,
                    category=self.category,
                    status=row.status or self.status,
                    issue_number=_CATEGORY_ISSUE_NUMBERS[self.category],
                    owner_module=self.owner,
                    parser_support=row.parser or self.parser,
                    emitter_support=row.emitter or self.emitter,
                    runtime_support=row.runtime or self.runtime,
                    smoke_coverage=row.smoke or self.smoke,
                    docs_url=gamemaker_lts_manual_url((row.topic or self.topic).format(name=name)),
                    notes=row.notes,
                )


_COLLISION_NOTES = (
    "Supports selectors, arrays, tilemap elements and notme; prec=true tests mask pixels and prec=false "
    "the bounding box, with GameMaker edge rules."
)
_DS_READ_NOTES = (
    "Round-trips GM2Godot canonical JSON-backed DS snapshots; legacy GameMaker dump strings are not "
    "parsed."
)
_TEXT_FILE_NOTES = "Implemented through GMRuntime sandbox path resolution and text file handles."
_BUFFER_NOTES = (
    "Handle-backed PackedByteArray compatibility wrapper with cursor, alignment, path-resolved save/load, "
    "and hash helpers."
)
_SHADER_NOTES = (
    "Resolves converted shader assets through the registry and applies ShaderMaterial state/uniforms "
    "through the draw runtime."
)
_CONDITIONAL_NOTES = "Configuration and defined-symbol conditionals skip inactive source before tokenization."
_LAYER_NOTES = (
    "Implemented through a GMRuntime layer registry that maps converted room layer metadata and "
    "runtime-created Node2D layers to stable handles."
)
_TIMELINE_NOTES = (
    "Timeline asset lookup, deterministic authored GML moment conversion, and frame-ordered runtime "
    "scheduling are supported; dynamic timeline creation/deletion remains outside this authored-asset "
    "slice."
)
_SEQUENCE_NOTES = (
    "Sequence object/instance state and supported authored sprite, instance, audio, text, "
    "nested-sequence, effect, moment, and broadcast tracks use deterministic generated descriptors and "
    "runtime evaluation; unsupported track/key types are diagnosed."
)
_TEXTURE_NOTES = (
    "Exposes stable texture-page compatibility metadata over Godot Texture2D resources; texture group "
    "load/unload APIs are deterministic no-ops over imported resources."
)
_FLEX_NODE_NOTES = "Implemented through the GMRuntime Flex Panel node tree compatibility layer."
_FLEX_LAYOUT_NOTES = (
    "Lowered to a deterministic custom single-line Flex Panel layout pass; full Yoga semantics remain "
    "outside this compatibility subset."
)

_GML_API_ENTRIES: tuple[GMLAPIEntry, ...] = (
    *_Section("Foundation", _TRANSPILER + "gml_api_manifest",
              _REFERENCE + "GML_Reference.htm", smoke="no", emitter="n/a", runtime="n/a").entries(
        _API("gml_api_compatibility_report",
            "Python-side manifest/reporting surface for tracking GML Reference coverage."),
    ),

    *_Section("Runtime Function Dispatch", _TRANSPILER + "emitter",
              _REFERENCE + "GML_Reference.htm", smoke="no", runtime="n/a").entries(
        _API("unsupported_gml_api_diagnostic",
            "Known but unimplemented GML built-ins fail before they are emitted as raw GDScript calls."),
    ),

    *_Section("Asset Management", "src.conversion.asset_registry", reference_page("Asset_Management"), smoke="no").entries(
        _API("asset_get_index", "Implemented through the generated GMRuntime asset registry."),
        _API("asset_get_type", "Implemented through stable registry ids and type metadata."),
        _API("asset_get_ids", "Returns generated legacy ids from the runtime asset registry."),
        _API("asset_get_type_name", "Maps registry asset types to stable display names."),
        _API("asset_get_index_from_id", "Resolves generated legacy ids back to stable runtime asset indices."),
    ),
    *_Section("Asset Management", _SEGMENT + "15_asset_registry",
              _pages("Asset_Management/Sprites/Sprite_Information")).entries(
        _API("sprite_get_name",
            "Returns the sprite's name from the runtime asset registry, or an empty string when the index is not a "
            "sprite."),
        _API("sprite_exists",
            "Whether the value is a sprite in the runtime asset registry, sprites added while the game runs "
            "included until deleted; false for undefined.",
            topic=_pages("Asset_Management/Sprites/Sprite_Manipulation")),
        _API("object_get_name",
            "Returns the object's name from the runtime asset registry, or an empty string when the value is not an "
            "object.", topic=_pages("Asset_Management/Objects")),
    ),
    *_Section("Asset Management", "src.conversion.asset_registry", reference_page("Asset_Management"), smoke="no").entries(
        _API("asset_has_any_tag", "Uses generated tag metadata when GameMaker resources include it."),
    ),

    *_Section("Instances", "src.conversion.gml_runtime_parts",
              reference_page("Asset_Management/Instances"), smoke="no").entries(
        _API("instance_create_layer",
            "Instantiates generated object scenes and registers live instances through GMRuntime; the optional "
            "var_struct's variables are set before the Create event."),
        _API("instance_create_depth",
            "Instantiates generated object scenes with depth metadata and registry handles; the optional "
            "var_struct's variables are set before the Create event."),
        _API("instance_destroy",
            "Runs the Destroy event (unless execute_event_flag is false) and the Clean Up event, unregisters "
            "instances, and queues Godot nodes for deletion."),
        _API("instance_exists", "Queries live instance registry entries by instance id, object selector, or keyword."),
        _API("instance_find", "Returns stable handles from creation-ordered object selector matches."),
        _API("instance_number", "Counts live registry matches including inherited object selectors."),
        _API("instance_nearest", "Selects the nearest live instance using Godot Node2D positions."),
        _API("instance_furthest", "Selects the furthest live instance using Godot Node2D positions."),
        _API("instance_id_get", "Returns creation-ordered live instance handles from the runtime registry."),
    ),
    *_Section("Instances", "src.conversion.gml_runtime_parts",
              _pages("Asset_Management/Objects/Object_Events")).entries(
        _API("event_user", "Runs the instance's generated User Event method at once with the caller's self and other."),
        _API("event_perform",
            "Runs the instance's generated event method for the type and number at once with the caller's self and "
            "other; performing the Create event also resets xstart, ystart, xprevious and yprevious.",
            status="partial"),
    ),
    *_Section("Instances", "src.conversion.gml_runtime_parts",
              _pages("Asset_Management/Instances/Deactivating_Instances"), smoke="no").entries(
        _API("instance_deactivate_all",
            "Moves every active instance (the caller too unless notme) to the deactivated list; the collision_space "
            "argument is ignored."),
        _API("instance_deactivate_object",
            "Moves the active instances of an object (children included), one instance or all to the deactivated "
            "list; the collision_space argument is ignored."),
        _API("instance_deactivate_region",
            "Deactivates the instances whose bounding box (or x/y) is inside or outside the region, notme sparing "
            "the caller; the collision_space argument is ignored."),
        _API("instance_deactivate_layer", "Deactivates every instance on a layer given by name or id."),
        _API("instance_activate_all",
            "Lists every deactivated instance again at the end of the active list; the collision_space argument is "
            "ignored."),
        _API("instance_activate_object",
            "Activates the deactivated instances of an object (children included), one instance or all; the "
            "collision_space argument is ignored."),
        _API("instance_activate_region",
            "Activates the deactivated instances whose bounding box (or x/y) is inside or outside the region; the "
            "collision_space argument is ignored."),
        _API("instance_activate_layer", "Activates every instance on a layer given by name or id."),
    ),
    *_Section("Instances", _SEGMENT + "76_instance_change", _pages("Asset_Management/Instances")).entries(
        _API("instance_change",
            "Runs Destroy and Clean Up (perf), gives the node the new object's script, identity and sprite while "
            "keeping its id and variables, then runs Create (perf). A statement of the Create, Step, Alarm, "
            "collision, input, Game Start, Room Start and Animation End events (also one that a macro stands for, "
            "and one in an ancestor's event reached through event_inherited()) runs the rest of the event on the "
            "new object after the change, as in GameMaker. In a loop, with, switch or try statement, in a script "
            "function or in the other events the switch happens once the calling event returns, with the event's "
            "later assignments that change a variable made again after it; the converter warns about the code after "
            "such a call, also after a call of a project script function or macro that runs instance_change."),
    ),

    *_Section("Cross-Instance Addressing", _TRANSPILER + "statement_parser",
              _OVERVIEW + "Language_Features.htm", smoke="no", status="partial", parser="yes",
              emitter="partial", runtime="partial").entries(
        _API("with", "Basic with-target execution exists; object selector and parent-chain dispatch is planned."),
    ),
    *_Section("Cross-Instance Addressing", _SEGMENT + "40_arrays_structs_variables",
              reference_page("Variable_Functions"), smoke="no").entries(
        _API("variable_instance_get", "Implemented through instance keyword and runtime variable helpers."),
        _API("variable_instance_exists",
            "True for built-in instance variables and for variables code has assigned; a declared variable that was "
            "never assigned does not exist yet."),
        _API("variable_instance_set",
            "Creates or updates dynamic instance/global-scope members through selector helpers."),
        _API("variable_instance_get_names",
            "Lists the variables code has assigned on the first selected instance (not the built-in ones), or the "
            "global variables."),
        _API("variable_instance_names_count",
            "Counts the variables code has assigned on the first selected instance, or the global variables; 0 when "
            "nothing is selected."),
        _API("variable_global_exists", "Checks members in the shared generated global scope."),
        _API("variable_global_get", "Reads members from the shared generated global scope."),
        _API("variable_global_set", "Creates or updates members in the shared generated global scope."),
    ),

    *_Section("Foundation", _SEGMENT + "40_arrays_structs_variables",
              reference_page("Variable_Functions"), smoke="no").entries(
        _API("struct_exists", "Checks dictionary-backed struct and Godot object properties by name."),
        _API("struct_get", "Returns undefined for missing struct/object members."),
        _API("struct_set", "Creates or updates dictionary-backed struct and Godot object members."),
        _API("struct_remove", "Removes mutable dictionary-backed struct members."),
        _API("struct_get_names", "Lists a struct's members; for an instance, the variables its code has assigned."),
        _API("struct_names_count",
            "Counts a struct's members; for an instance, the variables its code has assigned (0 when nothing is "
            "selected)."),
        _API("variable_struct_exists", "Alias wrapper for struct_exists on dynamic struct members."),
        _API("variable_struct_get", "Alias wrapper for struct_get on dynamic struct members."),
        _API("variable_struct_set", "Alias wrapper for struct_set on dynamic struct members."),
        _API("variable_struct_remove", "Alias wrapper for struct_remove on dynamic struct members."),
        _API("variable_struct_get_names", "Alias wrapper for struct_get_names on dynamic struct members."),
        _API("variable_struct_names_count", "Alias wrapper for struct_names_count on dynamic struct members."),
    ),

    *_Section("Movement and Collisions", _SEGMENT + "45_collision_queries",
              reference_page("Movement_And_Collisions"), status="partial", parser="yes", runtime="partial").entries(
        _API("distance_to_object",
            "Returns the gap between the instances' bounding boxes (GameMaker bbox rules, the calling instance "
            "included), or 10000000000 when nothing matches.", status="implemented", runtime="yes"),
        _API("place_meeting",
            "GameMaker bounding boxes and masks: collision compatibility mode, pixel-centre rules, precise, "
            "ellipse, diamond and rotated masks, mask_index and per-frame masks. Tilemap elements test their tiles "
            "through the tileset sprite's mask (first tile frame)."),
        _API("position_meeting",
            "Checks the target's GameMaker mask at the point (precise when the sprite has precise masks)."),
        _API("instance_place",
            "Returns the first matching instance handle (or tilemap element) using GameMaker bounding boxes and "
            "masks."),
        _API("instance_position", "Returns the first instance whose GameMaker mask contains the point."),
        _API(("collision_point", "collision_rectangle", "collision_line", "collision_circle"), _COLLISION_NOTES),
        _API("collision_point_list",
            "Adds point matches to a DS list, nearest first when ordered is true; returns the number of matches."),
        _API("collision_rectangle_list",
            "Adds rectangle matches to a DS list, nearest to the rectangle centre first when ordered is true."),
        _API("collision_line_list",
            "Adds line matches to a DS list, nearest to the line start first when ordered is true."),
        _API("collision_circle_list",
            "Adds circle matches to a DS list, nearest to the centre first when ordered is true."),
        _API("collision_ellipse", _COLLISION_NOTES),
        _API("collision_ellipse_list",
            "Adds ellipse matches to a DS list, nearest to the ellipse centre first when ordered is true."),
        _API("distance_to_point", "Returns the gap between the instance's bounding box and the point.",
            status="implemented", runtime="yes"),
        _API("instance_place_list",
            "Adds every matching instance at the position to a DS list, nearest to the position first when ordered "
            "is true."),
        _API("instance_position_list",
            "Adds every instance whose mask contains the point to a DS list, nearest first when ordered is true."),
        _API("place_empty",
            "True when the instance at the position meets no instance of the object (any instance when the object "
            "is omitted)."),
        _API("place_free", "True when the instance at the position meets no solid instance."),
        _API("position_empty", "True when no instance's mask contains the point."),
    ),

    *_Section("Motion Helpers", _SEGMENT + "46_motion_helpers",
              reference_page("Movement_And_Collisions"), parser="yes").entries(
        _API("motion_set",
            "Sets direction then speed; hspeed/vspeed follow GameMaker's six-decimal cos/sin and whole-number "
            "snapping."),
        _API("motion_add", "Adds a vector to hspeed/vspeed and recomputes speed and direction the way GameMaker does."),
        _API("move_towards_point",
            "Sets hspeed/vspeed towards the point, then the speed, keeping GameMaker's motion synchronisation."),
        _API("move_contact_solid",
            "Moves one pixel at a time until the next step would meet a solid instance; does not move an instance "
            "that already collides."),
        _API("move_contact_all", "Moves one pixel at a time until the next step would meet any instance."),
        _API("move_outside_solid", "Moves one pixel at a time until the instance no longer meets a solid instance."),
        _API("move_outside_all", "Moves one pixel at a time until the instance no longer meets any instance."),
        _API("move_bounce_solid", "GameMaker's simple and advanced (10 degree search) bounce against solid instances."),
        _API("move_bounce_all", "GameMaker's simple and advanced (10 degree search) bounce against all instances."),
        _API("move_random",
            "Picks up to 99 random snapped positions inside the room (bounding box kept inside) and moves to the "
            "first free one.", status="partial"),
        _API("move_snap", "Rounds the position to the grid (halves to even, like GameMaker)."),
        _API("move_wrap", "Wraps the position to the other side of the room once it is more than margin outside."),
        _API("place_snapped", "Checks whether x/y are within 0.001 of the grid."),
    ),
    *_Section("Motion Helpers", _SEGMENT + "47_motion_planning_steps",
              _pages("Movement_And_Collisions/Movement"), parser="yes").entries(
        _API("move_and_collide",
            "Moves in num_iterations steps, sliding perpendicular to the move (or towards xoff/yoff) around "
            "instances of obj, within max_x_move/max_y_move, and returns the instances it met; tile maps are not "
            "collision targets in the runtime."),
    ),

    *_Section("Paths and Motion Planning", _SEGMENT + "47_motion_planning_steps",
              _pages("Movement_And_Collisions/Motion_Planning"), parser="yes").entries(
        _API("mp_linear_step",
            "Takes one step straight towards the goal when the position is free of solid instances (or of all "
            "instances with checkall), setting direction; returns whether the goal is reached."),
        _API("mp_linear_step_object", "Like mp_linear_step, with only instances of obj as obstacles."),
        _API("mp_potential_step",
            "Steps towards the goal in the free direction closest to it that turns by at most maxrot and stays free "
            "ahead steps away, or turns on the spot; returns whether the goal is reached."),
        _API("mp_potential_step_object", "Like mp_potential_step, with only instances of obj as obstacles."),
        _API("mp_potential_settings",
            "Sets maxrot, rotstep, ahead (each at least 1) and onspot for every mp_potential_step call."),
    ),
    *_Section("Paths and Motion Planning", _SEGMENT + "47_paths_motion_planning",
              _pages("Asset_Management/Paths"), parser="yes").entries(
        _API("path_start",
            "Follows the path like the runner's Assign_Path/Adapt_Path: all four end actions, applied before Path "
            "End."),
        _API("path_end", "Sets path_index to -1; path_position, path_speed and the position are kept."),
        _API("path_exists", "Whether a path asset or path_add path exists.",
            topic=_pages("Asset_Management/Paths/Path_Manipulation")),
    ),
    *_Section("Paths and Motion Planning", _SEGMENT + "47_paths_motion_planning",
              _pages("Asset_Management/Paths"), parser="yes").entries(
        _API("path_get_name", "The path's asset name; \"\" for paths made with path_add or missing paths."),
        _API("path_get_length", "Length along the internal points GameMaker follows, curves and closing leg included."),
        _API("path_get_kind", "0 for straight, 1 for smooth paths."),
        _API("path_get_closed", "Whether the path is closed; true for a missing path, like GameMaker."),
        _API("path_get_precision", "Smooth path precision; 8 for a missing path, like GameMaker."),
        _API("path_get_number", "Number of defining points."),
        _API("path_get_point_x", "x of a defining point; 0 for a missing path or point."),
        _API("path_get_point_y", "y of a defining point; 0 for a missing path or point."),
        _API("path_get_point_speed", "Speed factor of a defining point; 0 for a missing path or point."),
        _API("path_get_x", "x at a position along the path, interpolated like yyPath.GetPosition."),
        _API("path_get_y", "y at a position along the path, interpolated like yyPath.GetPosition."),
        _API("path_get_speed", "Speed factor at a position along the path, interpolated between internal points."),
    ),
    *_Section("Paths and Motion Planning", _SEGMENT + "47_paths_motion_planning",
              _pages("Asset_Management/Paths/Path_Manipulation"), parser="yes").entries(
        _API("path_add", "New empty path (closed, straight, precision 4, no name) with a dynamic asset id."),
        _API("path_delete", "Removes the path; instances following it stop moving and keep path_index."),
        _API("path_duplicate", "New path with the source's points, settings and name; -1 for a missing path."),
        _API("path_assign", "Copies the source's points, settings and name into the path."),
        _API("path_append", "Adds copies of the source's points to the end of the path."),
        _API("path_add_point", "Adds a point (x, y, speed factor) and rebuilds the path."),
        _API("path_insert_point", "Inserts a point before point n (0 to the number of points)."),
        _API("path_change_point", "Changes point n; out-of-range points are ignored."),
        _API("path_delete_point", "Deletes point n; out-of-range points are ignored."),
        _API("path_clear_points", "Removes every point; the path then has length 0."),
        _API("path_set_kind", "1 is smooth; anything but 0 or 1 is straight."),
        _API("path_set_closed", "Opens or closes the path and rebuilds it."),
        _API("path_set_precision", "Precision clamped to 0..8, as the runner does."),
        _API("path_shift", "Moves every point by the offset."),
        _API("path_rescale", "Scales the points around the centre of their bounding box."),
        _API("path_rotate", "Turns the points counterclockwise around the centre of their bounding box."),
        _API("path_reverse", "Reverses the order of the points."),
        _API("path_flip", "Flips the points vertically around the centre of their bounding box."),
        _API("path_mirror", "Mirrors the points horizontally around the centre of their bounding box."),
    ),
    *_Section("Paths and Motion Planning", _SEGMENT + "47_paths_motion_planning",
              reference_page("Movement_And_Collisions"), status="partial", parser="yes", runtime="partial").entries(
        _API("mp_grid_create", "Creates handle-backed 2D occupancy grids for deterministic path search."),
        _API("mp_grid_destroy", "Invalidates handle-backed mp_grid data."),
        _API("mp_grid_clear_all", "Clears all blocked cells from handle-backed mp_grid data."),
        _API("mp_grid_add_cell", "Marks a single mp_grid cell as blocked."),
        _API("mp_grid_clear_cell", "Clears a single mp_grid cell."),
        _API("mp_grid_add_rectangle", "Marks cells covered by an axis-aligned rectangle as blocked."),
    ),
    *_Section("Paths and Motion Planning", _SEGMENT + "47_paths_motion_planning",
              _pages("Movement_And_Collisions/Motion_Planning"), parser="yes").entries(
        _API("mp_grid_path",
            "The runner's breadth-first search; writes start, cell centres and goal (whole numbers) as an open "
            "path."),
    ),
    *_Section("Paths and Motion Planning", _SEGMENT + "47_motion_planning_steps",
              _pages("Movement_And_Collisions/Motion_Planning"), parser="yes").entries(
        _API("mp_grid_add_instances",
            "Marks the cells under the bounding boxes of obj's instances, or with prec only the cells the masks "
            "touch."),
    ),

    *_Section("Drawing Basic Forms", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/Colour_And_Alpha"), parser="yes").entries(
        _API("draw_set_color", "Stores draw color in the active CanvasItem draw context."),
        _API("draw_get_color", "Returns the active draw context color value."),
        _API("draw_set_alpha", "Stores alpha for subsequent basic draw helper calls."),
        _API("draw_get_alpha", "Returns the active draw context alpha value."),
    ),
    *_Section("Drawing Basic Forms", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/Basic_Forms"), parser="yes").entries(
        _API("draw_clear", "Fills a large CanvasItem rect in the active draw context.",
            status="partial", runtime="partial"),
        _API("draw_set_line_width", "Stores line width for subsequent outline and line draw helper calls."),
        _API("draw_get_line_width", "Returns the active draw context line width."),
        _API("draw_line", "Draws through the active CanvasItem draw context using current color/alpha/line width."),
        _API("draw_line_width", "Draws a line through the active CanvasItem draw context using an explicit width."),
        _API("draw_rectangle", "Supports filled and outlined axis-aligned rectangles in the active draw context."),
        _API("draw_rectangle_color", "Draws per-corner colour gradients with the draw alpha, filled or outlined."),
        _API("draw_circle", "Supports filled circles and arc-based outlines in the active draw context."),
        _API("draw_triangle", "Supports filled and outlined triangles in the active draw context."),
        _API("draw_point", "Draws a minimum-size point using the active draw color."),
    ),
    *_Section("Drawing Basic Forms", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/Colour_And_Alpha"), parser="yes").entries(
        _API("draw_set_colour", "British spelling of draw_set_color."),
        _API("draw_get_colour", "British spelling of draw_get_color."),
        _API("draw_clear_alpha", "Fills the current draw target with a colour and alpha, ignoring blend state."),
    ),
    *_Section("Drawing Basic Forms", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/Basic_Forms"), parser="yes").entries(
        _API("draw_set_circle_precision",
            "Sets the segment count of circles, ellipses and rounded rectangles (4 to 64, multiple of 4)."),
        _API("draw_line_color", "Draws a line whose colour blends from the start colour to the end colour."),
        _API("draw_line_colour", "British spelling of draw_line_color."),
        _API("draw_line_width_color", "Draws a line of the given width whose colour blends from start to end."),
        _API("draw_line_width_colour", "British spelling of draw_line_width_color."),
        _API("draw_rectangle_colour", "British spelling of draw_rectangle_color."),
        _API("draw_roundrect", "Draws a rounded rectangle with the default corner radius."),
        _API("draw_roundrect_ext", "Draws a rounded rectangle with explicit corner radii."),
        _API("draw_roundrect_color", "Draws a rounded rectangle blending from a centre colour to an edge colour."),
        _API("draw_roundrect_colour", "British spelling of draw_roundrect_color."),
        _API("draw_roundrect_color_ext", "Draws a coloured rounded rectangle with explicit corner radii."),
        _API("draw_roundrect_colour_ext", "British spelling of draw_roundrect_color_ext."),
        _API("draw_circle_color", "Draws a circle blending from a centre colour to an edge colour."),
        _API("draw_circle_colour", "British spelling of draw_circle_color."),
        _API("draw_ellipse", "Draws an ellipse inside a bounding rectangle with the circle precision."),
        _API("draw_ellipse_color", "Draws an ellipse blending from a centre colour to an edge colour."),
        _API("draw_ellipse_colour", "British spelling of draw_ellipse_color."),
        _API("draw_triangle_color", "Draws a triangle with a colour per vertex."),
        _API("draw_triangle_colour", "British spelling of draw_triangle_color."),
        _API("draw_point_color", "Draws a one-pixel point in the given colour."),
        _API("draw_point_colour", "British spelling of draw_point_color."),
        _API("draw_arrow", "Draws a line with a filled arrow head scaled by the size argument."),
        _API("draw_healthbar",
            "Draws a background, a colour-blended filled bar and a border in any of four directions."),
    ),

    *_Section("Drawing Sprites Text Fonts", _SEGMENT + "48_drawing_basic_forms",
              _pages("Drawing/Sprites_And_Tiles"), parser="yes").entries(
        _API("draw_self", "Draws the current instance sprite through draw runtime state and converted sprite assets."),
        _API("draw_sprite", "Draws converted sprite frames through the runtime asset registry."),
        _API("draw_sprite_ext", "Supports scale, rotation, blend, alpha, origin, and subimage selection."),
        _API("draw_sprite_part", "Draws source regions without applying the sprite origin."),
        _API("draw_sprite_part_ext", "Adds scale, colour, and alpha to sprite part drawing.", smoke="no"),
        _API("draw_sprite_general",
            "Preserves the signature and transform; per-corner colour gradients are approximated.",
            smoke="no", status="partial", runtime="partial"),
        _API("draw_sprite_pos", "Draws the selected sprite frame into a four-corner textured polygon."),
        _API("draw_sprite_tiled", "Tiles converted sprite frames across the room or viewport."),
        _API("draw_sprite_tiled_ext", "Adds scale, colour, and alpha to sprite tiling.", smoke="no"),
        _API("draw_sprite_stretched", "Stretches a sprite frame over a rectangle with white and the draw alpha."),
        _API("draw_sprite_stretched_ext", "Stretches a sprite frame over a rectangle with its own colour and alpha."),
        _API("draw_tile", "Draws atlas-backed converted TileSet tiles for the common static tile case.",
            smoke="no", status="partial", runtime="partial"),
        _API("draw_tilemap", "Compiles tilemap draw calls and draws CanvasItem tilemap nodes when available.",
            smoke="no", status="partial", runtime="partial"),
    ),
    *_Section("Drawing Sprites Text Fonts", _SEGMENT + "48_drawing_basic_forms",
              _pages("Drawing/Text"), parser="yes").entries(
        _API("draw_text", "Draws strings using draw colour, alpha, font, and text alignment state."),
        _API("draw_text_ext", "Supports explicit line separation and width wrapping for draw text."),
        _API("draw_text_transformed", "Applies local scale and angle transforms while preserving alignment state."),
        _API("draw_text_ext_transformed",
            "Wraps and separates lines like draw_text_ext, then scales and rotates like draw_text_transformed."),
    ),
    *_Section("Drawing Sprites Text Fonts", _SEGMENT + "48_drawing_basic_forms",
              _pages("Drawing/Text"), status="partial", parser="yes", runtime="partial").entries(
        _API("draw_text_color",
            "Draws text with its own alpha and a colour gradient over the text box (approximated by the average "
            "colour).", topic=_REFERENCE + "Drawing/Text/draw_text_colour.htm"),
        _API("draw_text_colour", "British spelling of draw_text_color."),
        _API("draw_text_ext_color", "Wrapped draw_text_color.",
            topic=_REFERENCE + "Drawing/Text/draw_text_ext_colour.htm"),
        _API("draw_text_ext_colour", "British spelling of draw_text_ext_color."),
        _API("draw_text_transformed_color", "Scaled and rotated draw_text_color.",
            topic=_REFERENCE + "Drawing/Text/draw_text_transformed_colour.htm"),
        _API("draw_text_transformed_colour", "British spelling of draw_text_transformed_color."),
        _API("draw_text_ext_transformed_color", "Wrapped, scaled and rotated draw_text_color.",
            topic=_REFERENCE + "Drawing/Text/draw_text_ext_transformed_colour.htm"),
    ),
    *_Section("Drawing Sprites Text Fonts", _SEGMENT + "48_drawing_basic_forms",
              _pages("Drawing/Text"), parser="yes").entries(
        _API("draw_text_ext_transformed_colour", "British spelling of draw_text_ext_transformed_color.",
            status="partial", runtime="partial"),
        _API("draw_set_font", "Stores converted font asset ids with fallback to ThemeDB default font."),
        _API("draw_get_font", "Returns the active font asset id or -1 for the default font.", smoke="no"),
        _API("draw_set_halign", "Tracks fa_left, fa_center, and fa_right text alignment state."),
        _API("draw_get_halign", "Returns the active horizontal text alignment constant.", smoke="no"),
        _API("draw_set_valign", "Tracks fa_top, fa_middle, and fa_bottom text alignment state."),
        _API("draw_get_valign", "Returns the active vertical text alignment constant.", smoke="no"),
    ),
    *_Section("Drawing Sprites Text Fonts", _SEGMENT + "48_drawing_basic_forms",
              _pages("Strings"), parser="yes").entries(
        _API("string_width", "Measures text using the current draw font."),
        _API("string_height", "Measures text height using the current draw font."),
        _API("string_width_ext", "Measures wrapped text using the current draw font."),
        _API("string_height_ext", "Measures wrapped text height using the current draw font."),
    ),

    *_Section("Drawing Surfaces", _SEGMENT + "49_drawing_surfaces", _pages("Drawing/Surfaces"), parser="yes").entries(
        _API("surface_create",
            "Creates handle-backed RGBA image/texture surfaces; depth/stencil and alternate formats are recorded "
            "but not rendered.", status="partial", runtime="partial"),
        _API("surface_exists", "Checks handle validity and freed/volatile surface state."),
        _API("surface_free", "Invalidates user-created surface handles and removes active target-stack entries."),
        _API("surface_set_target",
            "Maintains a render target stack and redirects clear/copy/surface draw operations to active surfaces.",
            status="partial", runtime="partial"),
        _API("surface_reset_target", "Pops the active surface target stack."),
        _API("surface_get_width", "Returns stored surface width or 0 for invalid surfaces."),
        _API("surface_get_height", "Returns stored surface height or 0 for invalid surfaces."),
        _API("surface_resize",
            "Recreates a surface at the new size; the application surface (the root viewport's base size) changes "
            "when the next frame starts drawing."),
        _API("draw_surface", "Draws or blits surface textures while preventing self-draws.",
            status="partial", runtime="partial"),
        _API("draw_surface_ext", "Preserves scale, rotation, blend, and alpha arguments for screen draws.",
            status="partial", runtime="partial"),
        _API("surface_copy", "Copies the source surface image into a destination surface at local coordinates.",
            status="partial", runtime="partial"),
        _API("surface_save", "Saves RGBA surfaces to PNG; relative paths map to user:// in Godot.",
            smoke="no", status="partial", runtime="partial"),
        _API("application_surface_enable",
            "Tracks application-surface enabled state without taking over the full Godot frame pipeline.",
            status="partial", runtime="partial"),
        _API("application_surface_is_enabled", "Returns runtime application-surface enabled state."),
        _API("application_surface_draw_enable",
            "Tracks automatic application-surface draw state for converted post-processing code.",
            status="partial", runtime="partial"),
        _API("application_surface_is_draw_enabled", "Returns runtime application-surface draw-enabled state."),
        _API("application_get_position",
            "Returns the application surface rectangle in window pixels as [left, top, right, bottom], including "
            "keep-aspect letterbox offsets."),
    ),

    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display/Cameras_And_Viewports"), status="partial", parser="yes",
              runtime="partial").entries(
        _API("camera_create",
            "Creates an empty camera (identity matrices, Room Editor follow defaults); views present it from its "
            "matrices, approximating perspective projections on the z = 0 plane."),
        _API("camera_create_view",
            "Creates a 2D camera with GameMaker's optional-argument defaults and builds its LookAtLH/OrthoLH "
            "matrices.", topic=reference_page("Cameras_And_Display"), status="implemented", runtime="yes"),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display/Cameras_And_Viewports"), parser="yes").entries(
        _API("camera_destroy", "Invalidates the camera handle; view slots keep the stale id like GameMaker."),
        _API("camera_copy_transforms", "Copies view, follow and matrix state from one camera to another."),
        _API("camera_apply",
            "Marks the camera active for the current frame; drawing transforms follow the room camera presentation.",
            status="partial", runtime="partial"),
        _API("camera_get_active",
            "Returns the camera applied this frame, else the presented view camera (or the default camera when "
            "views are disabled).", status="partial", runtime="partial"),
        _API("camera_get_default",
            "Returns the default camera, updated to cover the room each frame when views are disabled."),
        _API("camera_set_default", "Assigns an existing camera handle as the default camera."),
        _API("camera_set_view_mat",
            "Stores a custom view matrix; the presented view rectangle is derived from the view and projection "
            "matrices."),
        _API("camera_get_view_mat", "Returns the camera view matrix (GameMaker LookAtLH layout for 2D cameras)."),
        _API("camera_set_proj_mat",
            "Stores a custom projection matrix; orthographic projections present exactly, perspective ones are "
            "approximated on the z = 0 plane.", status="partial", runtime="partial"),
        _API("camera_get_proj_mat", "Returns the camera projection matrix (GameMaker OrthoLH layout for 2D cameras)."),
        _API("camera_set_view_target",
            "Sets the object or instance followed by the per-frame view update (GameMaker border, room-clamp and "
            "speed rules)."),
        _API("camera_get_view_target", "Returns the stored follow target."),
        _API("camera_set_view_speed", "Sets the per-frame follow speed limits (-1 follows instantly)."),
        _API("camera_get_view_speed_x", "Returns stored horizontal follow speed for a camera."),
        _API("camera_get_view_speed_y", "Returns stored vertical follow speed for a camera."),
        _API("camera_set_view_border", "Sets the follow borders used by the per-frame view update."),
        _API("camera_get_view_border_x", "Returns stored horizontal follow border for a camera."),
        _API("camera_get_view_border_y", "Returns stored vertical follow border for a camera."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              reference_page("Cameras_And_Display"), parser="yes").entries(
        _API("camera_set_view_pos", "Moves the camera view and rebuilds its 2D matrices."),
        _API("camera_set_view_size", "Resizes the camera view and rebuilds its 2D matrices."),
        _API("camera_get_view_x", "Returns the stored camera view x."),
        _API("camera_get_view_y", "Returns the stored camera view y."),
        _API("camera_get_view_width", "Reads camera view width state."),
        _API("camera_get_view_height", "Reads camera view height state."),
        _API("camera_set_view_angle",
            "Sets the camera view angle and rebuilds its 2D matrices; presented as Camera2D rotation."),
        _API("camera_get_view_angle", "Reads camera angle state."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display/Cameras_And_Viewports"), parser="yes").entries(
        _API("view_get_camera",
            "Returns the camera assigned to the view slot (each room view gets its own camera at room start)."),
        _API("view_set_camera", "Assigns a camera to the view slot (same storage as view_camera[])."),
        _API("view_get_surface_id", "Returns the surface assigned to the view slot, or -1."),
        _API("view_set_surface_id",
            "Stores the view surface; the view is presented on screen because render-to-surface views need a "
            "SubViewport pipeline.", status="partial", runtime="partial"),
        _API("view_get_visible", "Reads view_visible[] (initialized from the room's view settings)."),
        _API("view_set_visible",
            "Writes view_visible[]; only the first visible view is presented (split-screen views are diagnosed)."),
        _API("view_get_xport", "Reads view_xport[]."),
        _API("view_get_yport", "Reads view_yport[]."),
        _API("view_get_wport", "Reads view_wport[]."),
        _API("view_get_hport", "Reads view_hport[]."),
        _API("view_set_xport",
            "Writes view_xport[] (truncated to an integer); visible ports are scaled to fill the application "
            "surface."),
        _API("view_set_yport",
            "Writes view_yport[] (truncated to an integer); visible ports are scaled to fill the application "
            "surface."),
        _API("view_set_wport",
            "Writes view_wport[] (truncated to an integer); visible ports are scaled to fill the application "
            "surface."),
        _API("view_set_hport",
            "Writes view_hport[] (truncated to an integer); visible ports are scaled to fill the application "
            "surface."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              reference_page("Cameras_And_Display"), parser="yes").entries(
        _API("display_get_gui_width",
            "Returns the GUI width: the application surface width by default, the display_set_gui_size width, or "
            "window width / maximise scale."),
        _API("display_get_gui_height",
            "Returns the GUI height: the application surface height by default, the display_set_gui_size height, or "
            "window height / maximise scale."),
        _API("display_set_gui_size",
            "Sets the GUI size stretched over the application surface and transforms the room GMGUI layer; (-1, -1) "
            "restores the default."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display"), parser="yes").entries(
        _API("display_set_gui_maximise",
            "Maps the GUI to window pixels with optional scale/offset on the room GMGUI layer; (-1, -1) restores "
            "the default."),
        _API("display_set_gui_maximize", "Alias of display_set_gui_maximise.",
            topic=_REFERENCE + "Cameras_And_Display/display_set_gui_maximise.htm"),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display"), smoke="no", parser="yes").entries(
        _API("display_get_width", "Returns the screen width (the window width in headless runs)."),
        _API("display_get_height", "Returns the screen height (the window height in headless runs)."),
        _API("display_get_dpi_x", "Returns horizontal display DPI via DisplayServer screen_get_dpi."),
        _API("display_get_dpi_y", "Returns vertical display DPI via DisplayServer screen_get_dpi."),
        _API("display_get_orientation",
            "Returns the current screen orientation via DisplayServer screen_get_orientation."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              reference_page("Cameras_And_Display"), smoke="no", parser="yes").entries(
        _API("display_set_orientation",
            "No GameMaker LTS 2026 API page exists for this GM2Godot compatibility extension; it sets screen "
            "orientation via DisplayServer screen_set_orientation."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display"), status="partial", parser="yes", runtime="partial").entries(
        _API("display_get_frequency", "Returns display refresh rate via DisplayServer screen_get_refresh_rate.",
            smoke="no", status="implemented", runtime="yes"),
        _API("display_reset",
            "Stores AA state and maps v-sync when DisplayServer supports it; target-specific AA reconfiguration "
            "remains backend-limited."),
        _API("display_get_timing_method", "Returns deterministic compatibility timing-method state."),
        _API("display_get_sleep_margin", "Returns deterministic compatibility sleep-margin state."),
        _API("display_mouse_set",
            "Moves the mouse to a display position (screen coordinates) and warps the native mouse outside headless "
            "runs."),
        _API("display_set_ui_visibility",
            "Stores mobile system-UI visibility flags; export-template-specific UI hooks remain target work."),
        _API("display_set_timing_method", "Stores deterministic compatibility timing-method state."),
        _API("display_set_sleep_margin", "Stores deterministic compatibility sleep-margin state."),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display/The_Game_Window"), smoke="no", parser="yes").entries(
        _API("window_center", "Centers the root window on its screen."),
        _API("window_get_fullscreen",
            "Returns whether the root window is fullscreen (tracked state in headless runs)."),
        _API("window_get_width", "Returns the root window width in pixels."),
        _API("window_get_height", "Returns the root window height in pixels."),
        _API("window_get_x", "Returns the root window x position on screen."),
        _API("window_get_y", "Returns the root window y position on screen."),
        _API("window_get_visible_rects", "Returns an array of visible monitor rectangles as [x, y, w, h] lists."),
        _API("window_mouse_get_x", "Returns the mouse x in window pixels (viewport stretch and letterbox applied).",
            smoke="yes"),
        _API("window_mouse_get_y", "Returns the mouse y in window pixels (viewport stretch and letterbox applied).",
            smoke="yes"),
        _API("window_mouse_set",
            "Moves the mouse to a window position and warps the native mouse outside headless runs.",
            smoke="yes", status="partial", runtime="partial"),
        _API("window_view_mouse_get_x",
            "Back-projects the mouse through the view's scaled port and camera matrices (floored room x).",
            smoke="yes"),
        _API("window_view_mouse_get_y",
            "Back-projects the mouse through the view's scaled port and camera matrices (floored room y).",
            smoke="yes"),
        _API("window_views_mouse_get_x",
            "Returns the room x under the mouse through the visible views (last view first), as mouse_x does.",
            smoke="yes"),
        _API("window_views_mouse_get_y",
            "Returns the room y under the mouse through the visible views (last view first), as mouse_y does.",
            smoke="yes"),
        _API("window_set_fullscreen",
            "Switches the root window between windowed and fullscreen (borderless when enabled)."),
        _API("window_set_position", "Moves the root window (ignored while fullscreen)."),
        _API("window_set_size",
            "Resizes the root window (ignored while fullscreen); the application surface keeps its size and is "
            "scaled into the window."),
        _API("window_set_rectangle", "Moves and resizes the root window (ignored while fullscreen)."),
        _API("window_set_min_width", "Sets the root window minimum width."),
        _API("window_set_max_width", "Sets the root window maximum width."),
        _API("window_set_min_height", "Sets the root window minimum height."),
        _API("window_set_max_height", "Sets the root window maximum height."),
        _API("window_minimise", "Minimises the root window."),
        _API("window_restore", "Restores the root window from minimised or maximised state."),
        _API("window_has_focus", "Returns whether the root window has focus (true in headless runs).", smoke="yes"),
        _API("window_set_caption", "Sets the root window title.", smoke="yes"),
        _API("window_get_caption", "Returns the root window title.", smoke="yes"),
        _API("window_get_cursor", "Returns the cursor constant last set with window_set_cursor.", smoke="yes"),
        _API("window_set_colour",
            "Sets Godot's default clear colour, which fills the window outside the application surface and the "
            "parts no visible view covers.", smoke="yes"),
    ),
    *_Section("Cameras and Display", _SEGMENT + "52_cameras_display",
              _pages("Cameras_And_Display/The_Game_Window"), parser="yes").entries(
        _API("window_set_color", "US spelling of window_set_colour.",
            topic=_REFERENCE + "Cameras_And_Display/The_Game_Window/window_set_colour.htm"),
        _API("window_get_colour", "Returns Godot's default clear colour as a GameMaker BGR colour."),
        _API("window_get_color", "US spelling of window_get_colour.",
            topic=_REFERENCE + "Cameras_And_Display/The_Game_Window/window_get_colour.htm"),
        _API("window_enable_borderless_fullscreen",
            "Makes window_set_fullscreen use a borderless fullscreen window instead of exclusive fullscreen."),
        _API("window_get_borderless_fullscreen", "Returns whether borderless fullscreen is enabled."),
        _API("screen_save", "Saves a screenshot of the full display to a PNG file.",
            topic=_pages("Cameras_And_Display"), smoke="no"),
        _API("screen_save_part", "Saves a screenshot of a display region to a PNG file.",
            topic=_pages("Cameras_And_Display"), smoke="no"),
    ),
    *_Section("Cameras and Display", "src.conversion.gml_runtime_parts",
              _pages("Cameras_And_Display"), smoke="no", status="unsupported", parser="yes", emitter="n/a",
              runtime="n/a").entries(
        _API(("gif_open", "gif_add_surface", "gif_save", "gif_save_buffer"),
            "Animated GIF capture requires a palette encoder and multi-frame surface capture pipeline that GM2Godot "
            "does not provide."),
    ),

    *_Section("Game Input", _SEGMENT + "53_game_input", reference_page("Game_Input"), parser="yes").entries(
        _API("keyboard_check", "Polls keyboard state through the GMRuntime input bridge."),
        _API("keyboard_check_pressed", "Uses bridge-maintained frame-edge key state."),
        _API("keyboard_check_released", "Uses bridge-maintained frame-edge key release state."),
        _API("keyboard_clear", "Clears bridge key state and keyboard_string for a key or all keys.", smoke="no"),
        _API("keyboard_key_press", "Injects key-down state into the runtime bridge."),
        _API("keyboard_key_release", "Injects key-up state into the runtime bridge."),
        _API("mouse_check_button", "Polls bridge/Godot mouse button state."),
        _API("mouse_check_button_pressed", "Uses bridge-maintained mouse button press edges."),
        _API("mouse_check_button_released", "Uses bridge-maintained mouse button release edges."),
        _API("mouse_clear",
            "Clears mb_left, mb_right and mb_middle (or one of them) for the step; a held button stays up until it "
            "is released or pressed again."),
        _API("io_clear",
            "Clears key and mouse state for the step, the wheel, keyboard_key, keyboard_lastkey and "
            "keyboard_string; held buttons stay up until released."),
        _API("display_mouse_get_x", "Returns the mouse x on the display (window position plus window mouse x)."),
        _API("display_mouse_get_y", "Returns the mouse y on the display (window position plus window mouse y)."),
        _API(("device_mouse_x_to_gui", "device_mouse_y_to_gui"),
            "Maps the mouse into GUI coordinates (inverse of the GMGUI layer transform); every device reads the "
            "primary pointer.", status="partial", runtime="partial"),
    ),
    *_Section("Game Input", _SEGMENT + "53_game_input", _pages("Game_Input/Device_Input")).entries(
        _API("device_mouse_check_button",
            "Device 0 reads the mouse as mouse_check_button does; touch devices are not tracked and report false, "
            "as on a device without touch."),
        _API("device_mouse_check_button_pressed",
            "Device 0 reads the mouse as mouse_check_button_pressed does; touch devices are not tracked and report "
            "false."),
        _API("device_mouse_check_button_released",
            "Device 0 reads the mouse as mouse_check_button_released does; touch devices are not tracked and report "
            "false."),
    ),
    *_Section("Game Input", _SEGMENT + "53_game_input", _pages("Game_Input/Mouse_Input")).entries(
        _API("mouse_wheel_up", "Whether the wheel turned up since the previous step."),
        _API("mouse_wheel_down", "Whether the wheel turned down since the previous step."),
    ),
    *_Section("Game Input", _SEGMENT + "52_cameras_display",
              _pages("Game_Input/Device_Input"), status="partial", parser="yes", runtime="partial").entries(
        _API("device_mouse_x",
            "Returns the room x under the pointer through the visible views; every device reads the primary "
            "pointer."),
        _API("device_mouse_y",
            "Returns the room y under the pointer through the visible views; every device reads the primary "
            "pointer."),
        _API("device_mouse_raw_x", "Returns the pointer x in window pixels; every device reads the primary pointer."),
        _API("device_mouse_raw_y", "Returns the pointer y in window pixels; every device reads the primary pointer."),
    ),
    *_Section("Game Input", _SEGMENT + "53_game_input", reference_page("Game_Input"), parser="yes").entries(
        _API("gamepad_button_check", "Polls bridge/Godot gamepad button state."),
        _API("gamepad_button_check_pressed", "Uses bridge-maintained gamepad button press edges."),
        _API("gamepad_button_check_released", "Uses bridge-maintained gamepad button release edges."),
        _API("gamepad_is_connected", "Uses Godot joy-device knowledge for connected gamepad checks.",
            smoke="no", status="partial", runtime="partial"),
        _API("gamepad_axis_value", "Reads bridge/Godot axis values with runtime deadzone filtering."),
        _API("gamepad_set_axis_deadzone", "Stores per-device axis deadzones."),
        _API("gamepad_get_axis_deadzone", "Returns per-device axis deadzones."),
        _API("gamepad_set_vibration", "Provides a warning stub; platform-specific vibration is not wired yet.",
            smoke="no", status="partial", runtime="partial"),
    ),

    *_Section("Audio", _SEGMENT + "54_audio_runtime", _pages("Asset_Management/Audio"), parser="yes").entries(
        _API("audio_play_sound",
            "Creates per-playback AudioStreamPlayer nodes and returns distinct sound instance handles."),
        _API("audio_stop_sound", "Stops individual sound handles or all active instances of a sound asset."),
        _API("audio_pause_sound", "Pauses individual sound handles or all active instances of a sound asset."),
        _API("audio_resume_sound", "Resumes individual sound handles or all active instances of a sound asset."),
        _API("audio_is_playing",
            "Checks individual sound handles or any active instance for a sound asset, including paused instances."),
        _API("audio_sound_gain",
            "Sets asset-level or sound-instance gain (gains above 1 allowed) with GameMaker's linear millisecond "
            "fades."),
        _API("audio_sound_pitch", "Applies immediate asset-level or sound-instance pitch changes."),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              _pages("Asset_Management/Audio/Audio_Groups"), status="partial", parser="yes",
              runtime="partial").entries(
        _API("audio_group_load",
            "Updates generated audio-group compatibility state synchronously; Godot may still cache imported "
            "streams."),
        _API("audio_group_unload",
            "Stops active group sounds and marks generated audio-group state unloaded; exact packaged-memory "
            "eviction is not available in Godot."),
        _API("audio_group_is_loaded", "Reads generated audio-group compatibility load state."),
        _API("audio_group_load_progress",
            "Returns deterministic compatibility progress: 1.0 when loaded, 0.0 when unloaded."),
        _API("audio_group_name", "Resolves generated audio-group constants and string IDs to group names."),
        _API("audio_group_stop_all",
            "Stops all active GM2Godot sound handles whose metadata belongs to the requested group."),
        _API("audio_group_set_gain",
            "Sets the generated group gain for active and future players with GameMaker's linear millisecond fades.",
            status="implemented", runtime="yes"),
        _API("audio_group_get_gain", "Returns generated audio-group gain state."),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              _REFERENCE + "Asset_Management/Audio/audio_play_sound.htm", parser="yes").entries(
        _API("sound_play", "Legacy alias routed to audio_play_sound with default priority and no looping."),
        _API("sound_loop", "Legacy alias routed to looping audio_play_sound."),
        _API("sound_stop", "Legacy alias routed to audio_stop_sound.",
            topic=_REFERENCE + "Asset_Management/Audio/audio_stop_sound.htm"),
        _API("sound_pause", "Legacy alias routed to audio_pause_sound.",
            topic=_REFERENCE + "Asset_Management/Audio/audio_pause_sound.htm", smoke="no"),
        _API("sound_resume", "Legacy alias routed to audio_resume_sound.",
            topic=_REFERENCE + "Asset_Management/Audio/audio_resume_sound.htm", smoke="no"),
        _API("sound_isplaying", "Legacy alias routed to audio_is_playing.",
            topic=_REFERENCE + "Asset_Management/Audio/audio_is_playing.htm"),
        _API("sound_volume", "Legacy alias routed to immediate audio_sound_gain.",
            topic=_REFERENCE + "Asset_Management/Audio/audio_sound_gain.htm", smoke="no"),
        _API("sound_pitch", "Legacy alias routed to audio_sound_pitch.",
            topic=_REFERENCE + "Asset_Management/Audio/audio_sound_pitch.htm", smoke="no"),
        _API("sound_global_volume",
            "Legacy global gain alias applies an immediate multiplier to active runtime audio players.",
            topic=_REFERENCE + "Asset_Management/Audio/Audio_Properties.htm", smoke="no"),
        _API("audio_play_sound_at",
            "Creates a positional AudioStreamPlayer2D with GameMaker falloff/listener metadata mapped to Godot "
            "attenuation fields.",
            topic=reference_page("Asset_Management/Audio/Audio_Emitters"), status="partial", runtime="partial"),
        _API("audio_play_sound_on",
            "Plays from a tracked emitter; emitter position, gain, pitch, falloff, and listener mask update active "
            "sounds.", topic=reference_page("Asset_Management/Audio/Audio_Emitters"), status="partial", runtime="partial"),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime", reference_page("Asset_Management/Audio"), parser="yes").entries(
        _API("audio_stop_all", "Stops and invalidates all active GM2Godot audio handles."),
        _API("audio_pause_all", "Pauses all active GM2Godot audio handles."),
        _API("audio_resume_all", "Resumes all paused GM2Godot audio handles."),
        _API("audio_is_paused", "Checks individual sound handles or active sound asset instances for paused playback."),
        _API("audio_sound_get_gain", "Returns active instance gain or generated asset gain state."),
        _API("audio_sound_get_pitch", "Returns active instance pitch or generated asset pitch state."),
        _API("audio_sound_loop",
            "Sets the loop state of a sound instance, keeping its position and pause; sound asset indices are "
            "ignored, as in GameMaker.", status="partial", runtime="partial"),
        _API("audio_sound_get_loop",
            "Reads the loop state of a sound instance; false for a sound asset, as in GameMaker."),
        _API("audio_sound_set_listener_mask",
            "Stores listener masks for active handles; Godot area masks are updated for positional players.",
            status="partial", runtime="partial"),
        _API("audio_sound_get_listener_mask", "Reads listener mask state for active handles."),
        _API("audio_sound_get_asset", "Returns the generated asset ID associated with a sound handle or sound asset."),
        _API("audio_channel_num",
            "Caps active compatibility channels and stops lowest-priority runtime handles when the cap is exceeded.",
            status="partial", runtime="partial"),
        _API("audio_master_gain",
            "Legacy/global master gain setter routed to the generated runtime master multiplier."),
        _API("audio_set_master_gain",
            "Sets the generated runtime master gain multiplier for listener 0; other listeners are ignored, as in "
            "GameMaker."),
        _API("audio_get_master_gain",
            "Returns the generated runtime master gain multiplier for listener 0 and 0 for other listeners."),
        _API("audio_throw_on_error", "Toggles whether compatibility diagnostics are also pushed as Godot errors.",
            status="partial", runtime="partial"),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              reference_page("Asset_Management/Audio/Audio_Emitters"), parser="yes").entries(
        _API("audio_emitter_create",
            "Creates a tracked emitter handle with position, velocity, falloff, gain, pitch, and listener mask "
            "state."),
        _API("audio_emitter_exists", "Checks whether a generated emitter handle is still valid."),
        _API("audio_emitter_free", "Invalidates a generated emitter handle."),
        _API("audio_emitter_position",
            "Updates emitter position and active positional players using Godot 2D coordinates.",
            status="partial", runtime="partial"),
        _API("audio_emitter_velocity",
            "Stores emitter velocity for compatibility state and future Doppler integration.",
            status="partial", runtime="partial"),
        _API("audio_emitter_falloff", "Maps emitter falloff to Godot positional attenuation/max-distance fields.",
            status="partial", runtime="partial"),
        _API("audio_emitter_gain",
            "Applies emitter gain to active sounds played on the emitter, fading linearly over the optional time in "
            "milliseconds."),
        _API("audio_emitter_get_gain", "Returns generated emitter gain state."),
        _API("audio_emitter_pitch", "Applies emitter pitch to active sounds played on the emitter."),
        _API("audio_emitter_get_pitch", "Returns generated emitter pitch state."),
        _API("audio_emitter_set_listener_mask",
            "Stores emitter listener masks and applies them to active positional players.",
            status="partial", runtime="partial"),
        _API("audio_emitter_get_listener_mask", "Returns generated emitter listener-mask state."),
        _API("audio_emitter_get_x", "Returns generated emitter X position."),
        _API("audio_emitter_get_y", "Returns generated emitter Y position."),
        _API("audio_emitter_get_z", "Returns generated emitter Z position."),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              reference_page("Asset_Management/Audio"), status="partial", parser="yes", runtime="partial").entries(
        _API("audio_listener_position", "Stores default listener position compatibility state."),
        _API("audio_listener_velocity", "Stores default listener velocity compatibility state."),
        _API("audio_listener_orientation", "Stores default listener orientation compatibility state."),
        _API("audio_listener_set_position", "Stores indexed listener position compatibility state."),
        _API("audio_listener_set_velocity", "Stores indexed listener velocity compatibility state."),
        _API("audio_listener_set_orientation", "Stores indexed listener orientation compatibility state."),
        _API("audio_get_listener_count",
            "Reports one compatibility listener while preserving indexed listener state calls."),
        _API("audio_get_listener_info",
            "Returns deterministic listener metadata for generated runtime listener slots."),
        _API("audio_get_listener_mask", "Returns the generated runtime global listener mask.",
            status="implemented", runtime="yes"),
        _API("audio_set_listener_mask", "Sets the generated runtime global listener mask.",
            status="implemented", runtime="yes"),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              reference_page("Asset_Management/Audio/Audio_Buffers"), status="partial", parser="yes",
              runtime="partial").entries(
        _API("audio_create_play_queue", "Creates a handle backed by AudioStreamGenerator and tracks queued buffers."),
        _API("audio_queue_sound",
            "Tracks queued buffer lifecycle and dispatches audio playback async payloads; PCM synthesis remains "
            "diagnostic-only."),
        _API("audio_free_play_queue", "Invalidates a play queue and dispatches a queue-shutdown async payload."),
        _API("audio_get_recorder_count",
            "Returns zero and records a deterministic diagnostic for unsupported microphone capture."),
        _API("audio_get_recorder_info", "Returns deterministic unavailable-recorder metadata."),
        _API("audio_start_recording",
            "Dispatches a failed audio recording async payload with a platform-permission diagnostic."),
        _API("audio_stop_recording",
            "Returns false and records a diagnostic when no generated recording channel exists."),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              reference_page("Asset_Management/Audio"), status="partial", parser="yes", runtime="partial").entries(
        _API("audio_create_stream",
            "Registers a dynamic sound asset from an existing Godot AudioStream resource path."),
        _API("audio_destroy_stream", "Releases a generated dynamic audio stream asset.",
            status="implemented", runtime="yes"),
    ),
    *_Section("Audio", _SEGMENT + "54_audio_runtime",
              reference_page("Asset_Management/Audio/Audio_Synchronisation"), status="partial", parser="yes",
              runtime="partial").entries(
        _API("audio_create_sync_group", "Creates a sync-group compatibility handle for grouped playback."),
        _API("audio_play_in_sync_group", "Adds generated sound assets to a sync group."),
        _API("audio_start_sync_group",
            "Starts all sync-group tracks in one runtime tick and emits a sample-sync diagnostic."),
        _API("audio_stop_sync_group", "Stops all active handles tracked by a sync group."),
        _API("audio_pause_sync_group", "Pauses all active handles tracked by a sync group."),
        _API("audio_resume_sync_group", "Resumes all active handles tracked by a sync group."),
        _API("audio_sync_group_is_playing", "Checks whether any handle in a sync group is still playing."),
        _API("audio_sync_group_get_track_pos", "Returns the first active sync-group track playback position."),
        _API("audio_destroy_sync_group", "Stops and invalidates a generated sync-group handle."),
    ),

    *_Section("General Game Control", _SEGMENT + "55_room_game_flow",
              reference_page("General_Game_Control"), parser="yes").entries(
        _API("room_goto",
            "Uses generated room registry order and the room runtime node to change scenes with lifecycle dispatch."),
        _API("room_goto_next", "Uses generated room order metadata to move to the next room."),
        _API("room_goto_previous", "Uses generated room order metadata to move to the previous room."),
        _API("room_restart", "Reloads the current room through the same runtime scene transition manager."),
        _API("game_restart",
            "Dispatches game end, resets runtime game-start state, and returns to the first generated room."),
        _API("game_end",
            "Dispatches room/game end then calls SceneTree.quit; platform-specific close prompts are warned as "
            "unsupported.", smoke="no", status="partial", runtime="partial"),
        _API("game_set_speed",
            "Sets the game speed from steps per second or microseconds per step; room_speed reads and writes the "
            "same value."),
        _API("game_get_speed",
            "Returns the game speed, seeded from the project's game speed, as steps per second or microseconds per "
            "step."),
    ),
    *_Section("General Game Control", _SEGMENT + "55_room_game_flow",
              reference_page("Asset_Management/Rooms"), parser="yes").entries(
        _API("room_exists", "Resolves room ids through the generated asset registry."),
        _API("room_get_name", "Returns the generated room asset name for a room id."),
        _API("room_get_info", "Returns generated room path, order, size, persistence, and volume metadata."),
    ),
    *_Section("General Game Control", _SEGMENT + "55_room_game_flow", _pages("Asset_Management/Rooms")).entries(
        _API("room_set_width",
            "Stores the room's width; the room takes it when it next starts afresh, so the running room and a "
            "persistent room entered again keep theirs."),
        _API("room_set_height",
            "Stores the room's height; the room takes it when it next starts afresh, so the running room and a "
            "persistent room entered again keep theirs."),
    ),

    *_Section("Rooms and Layers", _SEGMENT + "11_layers",
              _pages("Asset_Management/Rooms/General_Layer_Functions")).entries(
        _API("layer_force_draw_depth",
            "Keeps the forced z depth setting; layers draw in depth order with no depth buffer or z range, so the z "
            "value itself changes nothing."),
        _API("layer_is_draw_depth_forced", "Whether layer_force_draw_depth last turned forcing on."),
        _API("layer_get_forced_depth", "The depth layer_force_draw_depth last set, 0 at the start."),
    ),

    *_Section("Time", _SEGMENT + "56_time_alarms", reference_page("Time_Sources"), parser="yes").entries(
        _API("alarm_set",
            "Sets per-instance alarm countdown values; dispatches _on_alarm_N when countdown reaches zero."),
        _API("alarm_get", "Reads per-instance alarm countdown values from the runtime alarm array."),
    ),
    *_Section("Time", _SEGMENT + "74_game_step", reference_page("Maths_And_Numbers/Date_And_Time"), parser="yes").entries(
        _API("delta_time",
            "Microseconds since the previous step, set at the start of every step; 0 for a further step in the same "
            "frame."),
        _API("get_timer", "Returns the microseconds the game has been running."),
    ),
    *_Section("Time", _SEGMENT + "56_time_alarms", reference_page("Time_Sources"), parser="yes").entries(
        _API("time_source_create", "Creates a time source under a parent time source, counted in seconds or frames."),
        _API("time_source_start", "Activates a time source and its children, restarting it when it has run out."),
        _API("time_source_stop", "Stops a time source and propagates to child time sources."),
        _API("time_source_pause", "Pauses an active time source and propagates to child time sources."),
        _API("time_source_resume", "Resumes a paused time source and propagates to child time sources."),
        _API("time_source_destroy", "Destroys a time source, or with destroy_tree its whole tree."),
        _API("time_source_get_state", "Returns the current state of a time source handle."),
        _API("time_source_get_period", "Returns the period of a time source handle."),
        _API("time_source_get_reps_completed", "Returns the number of completed repetitions for a time source handle."),
        _API("time_source_get_reps_remaining", "Returns the number of remaining repetitions for a time source handle."),
        _API("time_source_get_time_remaining",
            "Returns the time remaining until the next firing for a time source handle."),
        _API("time_source_get_units", "Returns the units of a time source handle."),
        _API("time_source_get_parent", "Returns the parent of a time source handle."),
        _API("time_source_get_children", "Returns the child time sources of a time source."),
        _API("time_source_exists", "Returns whether a time source exists."),
        _API("time_source_reset", "Resets a time source and its children to their initial state."),
        _API("time_source_reconfigure", "Reconfigures and resets a time source."),
        _API("time_bpm_to_seconds", "Converts beats per minute to a period in seconds."),
        _API("time_seconds_to_bpm", "Converts a period in seconds to beats per minute."),
        _API("call_later", "Creates and starts a one-shot or repeating time source with a callback."),
        _API("call_cancel", "Destroys a time source created by call_later."),
    ),

    *_Section("Data Structures Sequential", _SEGMENT + "57_ds_lists_stacks_queues",
              _pages("Data_Structures"), parser="yes").entries(
        _API("ds_exists", "Checks handle-backed DS references against explicit GameMaker DS type constants."),
    ),
    *_Section("Data Structures Sequential", _SEGMENT + "57_ds_lists_stacks_queues",
              reference_page("Data_Structures/DS_Lists"), smoke="no", parser="yes").entries(
        _API("ds_list_create", "Creates handle-backed DS list through GMRuntime."),
        _API("ds_list_destroy", "Invalidates handle-backed DS list."),
        _API("ds_list_clear", "Clears all elements from handle-backed DS list."),
        _API("ds_list_empty", "Returns true if handle-backed DS list has zero elements."),
        _API("ds_list_size", "Returns the number of elements in handle-backed DS list."),
        _API("ds_list_add", "Appends one or more values to a handle-backed DS list."),
        _API("ds_list_set", "Sets an element at a given position in a handle-backed DS list."),
        _API("ds_list_delete", "Removes an element at a given position from a handle-backed DS list."),
        _API("ds_list_find_index", "Finds the index of a value in a handle-backed DS list using GML equality."),
        _API("ds_list_find_value", "Returns the value at a given position in a handle-backed DS list."),
        _API("ds_list_insert", "Inserts a value at a given position in a handle-backed DS list."),
        _API("ds_list_replace", "Replaces the value at a given index in a handle-backed DS list."),
        _API("ds_list_shuffle", "Randomly shuffles elements and clears JSON marks in a handle-backed DS list."),
        _API("ds_list_sort", "Sorts a handle-backed DS list ascending or descending using GML comparison."),
        _API("ds_list_copy", "Copies elements and JSON marks from source to destination handle-backed DS list."),
        _API("ds_list_read", _DS_READ_NOTES,
            smoke="yes", status="partial"),
        _API("ds_list_write",
            "Emits GM2Godot canonical JSON-backed DS snapshots for later ds_list_read; not byte-compatible with "
            "GameMaker dumps.", smoke="yes", status="partial"),
        _API("ds_list_mark_as_list", "Marks a DS list element for JSON list serialization."),
        _API("ds_list_mark_as_map", "Marks a DS list element for JSON map serialization."),
        _API("ds_list_is_list", "Returns true if a DS list element is marked as a list."),
        _API("ds_list_is_map", "Returns true if a DS list element is marked as a map."),
    ),
    *_Section("Data Structures Sequential", _SEGMENT + "57_ds_lists_stacks_queues",
              reference_page("Data_Structures/DS_Stacks"), smoke="no", parser="yes").entries(
        _API("ds_stack_create", "Creates a handle-backed DS stack."),
        _API("ds_stack_destroy", "Invalidates a handle-backed DS stack."),
        _API("ds_stack_clear", "Clears all elements from a handle-backed DS stack."),
        _API("ds_stack_empty", "Returns true if a handle-backed DS stack has zero elements."),
        _API("ds_stack_size", "Returns the number of elements in a handle-backed DS stack."),
        _API("ds_stack_push", "Pushes one or more values onto a handle-backed DS stack."),
        _API("ds_stack_pop", "Pops the top value from a handle-backed DS stack."),
        _API("ds_stack_top", "Returns the top value of a handle-backed DS stack without removing it."),
        _API("ds_stack_copy", "Copies elements from source to destination handle-backed DS stack."),
        _API("ds_stack_read", _DS_READ_NOTES,
            smoke="yes", status="partial"),
        _API("ds_stack_write",
            "Emits GM2Godot canonical JSON-backed DS snapshots for later ds_stack_read; not byte-compatible with "
            "GameMaker dumps.", smoke="yes", status="partial"),
    ),
    *_Section("Data Structures Sequential", _SEGMENT + "57_ds_lists_stacks_queues",
              reference_page("Data_Structures/DS_Queues"), smoke="no", parser="yes").entries(
        _API("ds_queue_create", "Creates a handle-backed DS queue."),
        _API("ds_queue_destroy", "Invalidates a handle-backed DS queue."),
        _API("ds_queue_clear", "Clears all elements from a handle-backed DS queue."),
        _API("ds_queue_empty", "Returns true if a handle-backed DS queue has zero elements."),
        _API("ds_queue_size", "Returns the number of elements in a handle-backed DS queue."),
        _API("ds_queue_enqueue", "Enqueues one or more values into a handle-backed DS queue."),
        _API("ds_queue_dequeue", "Removes and returns the front element of a handle-backed DS queue."),
        _API("ds_queue_head", "Returns the front element of a handle-backed DS queue without removing it."),
        _API("ds_queue_tail", "Returns the back element of a handle-backed DS queue without removing it."),
        _API("ds_queue_copy", "Copies elements from source to destination handle-backed DS queue."),
        _API("ds_queue_read", _DS_READ_NOTES,
            smoke="yes", status="partial"),
        _API("ds_queue_write",
            "Emits GM2Godot canonical JSON-backed DS snapshots for later ds_queue_read; not byte-compatible with "
            "GameMaker dumps.", smoke="yes", status="partial"),
    ),
    *_Section("Data Structures Sequential", _SEGMENT + "57_ds_lists_stacks_queues",
              reference_page("Data_Structures/DS_Priority_Queues"), smoke="no", parser="yes").entries(
        _API("ds_priority_create", "Creates a handle-backed DS priority queue."),
        _API("ds_priority_destroy", "Invalidates a handle-backed DS priority queue."),
        _API("ds_priority_clear", "Clears all elements from a handle-backed DS priority queue."),
        _API("ds_priority_empty", "Returns true if a handle-backed DS priority queue has zero elements."),
        _API("ds_priority_size", "Returns the number of elements in a handle-backed DS priority queue."),
        _API("ds_priority_add", "Adds a value with a priority to a handle-backed DS priority queue."),
        _API("ds_priority_change_priority",
            "Changes the priority of the first matching value in a handle-backed DS priority queue."),
        _API("ds_priority_delete_max",
            "Removes and returns the highest-priority value from a handle-backed DS priority queue."),
        _API("ds_priority_delete_min",
            "Removes and returns the lowest-priority value from a handle-backed DS priority queue."),
        _API("ds_priority_delete_value", "Removes all occurrences of a value from a handle-backed DS priority queue."),
        _API("ds_priority_find_max",
            "Returns the highest-priority value from a handle-backed DS priority queue without removing it."),
        _API("ds_priority_find_min",
            "Returns the lowest-priority value from a handle-backed DS priority queue without removing it."),
        _API("ds_priority_find_priority",
            "Returns the priority of the first matching value in a handle-backed DS priority queue."),
        _API("ds_priority_copy", "Copies elements from source to destination handle-backed DS priority queue."),
        _API("ds_priority_read", _DS_READ_NOTES,
            smoke="yes", status="partial"),
        _API("ds_priority_write",
            "Emits GM2Godot canonical JSON-backed DS snapshots for later ds_priority_read; not byte-compatible with "
            "GameMaker dumps.", smoke="yes", status="partial"),
    ),

    *_Section("Data Structures Maps", _SEGMENT + "58_ds_maps",
              reference_page("Data_Structures/DS_Maps"), smoke="no", parser="yes").entries(
        _API("ds_map_create", "Handle-backed DS map creation through GMRuntime lifecycle."),
        _API("ds_map_destroy", "Invalidates the DS map handle and releases resources."),
        _API("ds_map_clear", "Removes all key-value pairs from a handle-backed DS map."),
        _API("ds_map_empty", "Returns true if the DS map has no key-value pairs."),
        _API("ds_map_size", "Returns the number of key-value pairs in a handle-backed DS map."),
        _API("ds_map_add", "Adds a new key-value pair; returns false if the key already exists."),
        _API("ds_map_set", "Sets a key-value pair, overwriting any existing value for the key."),
        _API("ds_map_replace", "Replaces the value for an existing key; returns undefined if key does not exist."),
        _API("ds_map_delete", "Removes the specified key-value pair from a handle-backed DS map."),
        _API("ds_map_exists", "Returns true if the specified key exists in the DS map."),
        _API("ds_map_find_value", "Returns the value for a key or undefined if key does not exist.", parser="n/a"),
        _API("ds_map_find_first", "Returns the first key in insertion order; undefined if empty."),
        _API("ds_map_find_last", "Returns the last key in insertion order; undefined if empty."),
        _API("ds_map_find_next", "Returns the next key after the specified key; undefined if none."),
        _API("ds_map_find_previous", "Returns the previous key before the specified key; undefined if none."),
        _API("ds_map_keys", "Returns an array of all keys in the DS map."),
        _API("ds_map_values", "Returns an array of all values in the DS map."),
        _API("ds_map_copy", "Copies all key-value pairs from source to destination DS map."),
        _API("ds_map_merge", "Merges source map into destination, overwriting existing keys."),
        _API("ds_map_read",
            "Round-trips GM2Godot canonical JSON-backed DS snapshots, including nested list/map handles; legacy "
            "GameMaker dump strings are not parsed.", smoke="yes", status="partial"),
        _API("ds_map_write",
            "Emits GM2Godot canonical JSON-backed DS snapshots for later ds_map_read; not byte-compatible with "
            "GameMaker dumps.", smoke="yes", status="partial"),
        _API("ds_map_add_list", "Stores a DS list handle under the given key in the map."),
        _API("ds_map_add_map", "Stores a DS map handle under the given key in the map."),
        _API("ds_map_replace_list", "Replaces the value at key with a DS list handle; no-op if key missing."),
        _API("ds_map_replace_map", "Replaces the value at key with a DS map handle; no-op if key missing."),
        _API("ds_map_is_list", "Returns true if the value at key is a DS list handle."),
        _API("ds_map_is_map", "Returns true if the value at key is a DS map handle."),
    ),

    *_Section("Data Structures Grids", _SEGMENT + "59_ds_grids",
              reference_page("Data_Structures/DS_Grids"), smoke="no", parser="yes").entries(
        _API("ds_grid_create", "Handle-backed DS grid creation through GMRuntime lifecycle."),
        _API("ds_grid_destroy", "Invalidates the DS grid handle and releases resources."),
        _API("ds_grid_width", "Returns the width (number of columns) of a handle-backed DS grid."),
        _API("ds_grid_height", "Returns the height (number of rows) of a handle-backed DS grid."),
        _API("ds_grid_clear", "Clears all cells to a specified value (default 0)."),
        _API("ds_grid_resize", "Resizes a handle-backed DS grid preserving existing data where possible."),
        _API("ds_grid_set", "Sets a cell value in a handle-backed DS grid with bounds checking."),
        _API("ds_grid_get", "Gets a cell value from a handle-backed DS grid; undefined if out of bounds."),
        _API("ds_grid_add", "Adds a value to a cell in a handle-backed DS grid."),
        _API("ds_grid_multiply", "Multiplies a cell value in a handle-backed DS grid."),
        _API("ds_grid_set_region", "Sets all cells in a rectangular region to a uniform value."),
        _API("ds_grid_get_region", "Extracts a rectangular region as a new handle-backed DS grid."),
        _API("ds_grid_clear_region", "Clears a rectangular region to a specified value."),
        _API("ds_grid_add_region", "Adds a value to all cells in a rectangular region."),
        _API("ds_grid_multiply_region", "Multiplies all cells in a rectangular region by a value."),
        _API("ds_grid_value_exists", "Returns true if a specific value exists within a rectangular region."),
        _API("ds_grid_value_x", "Returns the x-coordinate of the first occurrence of a value in a region."),
        _API("ds_grid_value_y", "Returns the y-coordinate of the first occurrence of a value in a region."),
        _API("ds_grid_copy", "Copies data from source to destination handle-backed DS grid."),
        _API("ds_grid_read", _DS_READ_NOTES,
            smoke="yes", status="partial"),
        _API("ds_grid_write",
            "Emits GM2Godot canonical JSON-backed DS snapshots for later ds_grid_read; not byte-compatible with "
            "GameMaker dumps.", smoke="yes", status="partial"),
    ),

    *_Section("Accessors", _TRANSPILER + "expression_parser",
              _OVERVIEW + "Accessors.htm", smoke="no", parser="yes", runtime="partial").entries(
        _API("array_accessor", "Normal array indexing lowers through GMRuntime array get/set helpers."),
    ),
    *_Section("Accessors", "src.conversion.gml_transpiler_parts", _OVERVIEW + "Accessors.htm").entries(
        _API("ds_list_accessor", "The [|] accessor is parsed and lowered to ds_list runtime helpers."),
    ),
    *_Section("Accessors", _TRANSPILER + "expression_parser",
              _OVERVIEW + "Accessors.htm", smoke="no", parser="yes").entries(
        _API("ds_grid_accessor", "The [#] accessor is parsed, emitted, and lowered to ds_grid runtime helpers."),
        _API("array_reference_accessor", "The [@] accessor is parsed and lowered to array get/set helpers."),
        _API("ds_map_accessor", "The [?] accessor is parsed and lowered to ds_map runtime helpers."),
        _API("struct_accessor", "The [$] accessor is parsed and lowered to struct get/set helpers."),
    ),

    *_Section("Arrays", _SEGMENT + "40_arrays_structs_variables", _pages("Variable_Functions"), smoke="no").entries(
        _API("array_push", "Implemented as a runtime helper with GML mutation behavior."),
        _API("array_set",
            "Sets array[index] like an assignment and returns undefined; a value that is not an array is left "
            "alone, as in the HTML5 runner.", smoke="yes"),
        _API("array_create", "Implemented with optional default value and GML index coercion."),
        _API("array_length_1d", "Returns size of 1D array via GDScript .size()."),
        _API("array_length", "Returns the current array dimension size and zero for non-array values."),
        _API("array_resize", "Resizes array via GDScript .resize()."),
        _API("array_pop", "Removes and returns the last element via .pop_back()."),
    ),
    *_Section("Arrays", _SEGMENT + "40_arrays_structs_variables",
              _REFERENCE + "Variable_Functions/Array_Functions.htm", smoke="no").entries(
        _API("array_push_back",
            "GM2Godot compatibility alias for array_push with a single value; GameMaker LTS 2026 has no dedicated "
            "array_push_back API page."),
    ),
    *_Section("Arrays", _SEGMENT + "40_arrays_structs_variables", _pages("Variable_Functions"), smoke="no").entries(
        _API("array_insert", "Inserts value at index via GDScript .insert()."),
        _API("array_delete", "Removes element at index via GDScript .remove_at()."),
        _API("array_sort",
            "Mutates in place for Boolean direction or a three-way method comparator and returns undefined.",
            smoke="yes"),
        _API("array_shuffle", "Shuffles array in-place via GDScript .shuffle()."),
        _API("array_copy", "Copies a portion of an array with GML index semantics."),
        _API("array_concat", "Concatenates two arrays into a new array."),
        _API("array_contains", "Checks if the array range holds a value equal (as with ==) to the given one."),
        _API("array_get_index",
            "Returns the index of the first value in the range equal (as with ==) to the given one, or -1."),
        _API("array_find_index",
            "Returns the index of the first element in the range the predicate is true for, or -1."),
        _API("array_foreach",
            "Runs a bound callback with (element, index) over the requested forward or reverse range and returns "
            "undefined.", smoke="yes"),
        _API("array_map", "Maps elements through GML method callback (element, index, array)."),
        _API("array_filter", "Filters elements through GML method callback (element, index, array)."),
        _API("array_reduce", "Reduces array through GML method callback (accumulator, element, index, array)."),
    ),

    *_Section("Strings", _SEGMENT + "50_static_types_and_clone", reference_page("Strings"), smoke="no").entries(
        _API("string", "Basic GML string conversion exists."),
    ),
    *_Section("Strings", _SEGMENT + "70_handle_string_helpers", reference_page("Strings"), smoke="no").entries(
        _API("string_length", "Returns character count via GDScript .length()."),
        _API("string_byte_length", "Returns the UTF-8 encoded byte count.", topic=_pages("Strings")),
    ),
    *_Section("Strings", _SEGMENT + "70_handle_string_helpers", reference_page("Strings"), smoke="no").entries(
        _API("string_char_at", "One-based index returns character or empty string."),
        _API("string_ord_at", "One-based index returns Unicode codepoint via .unicode_at()."),
        _API("string_copy", "Copies substring with one-based index and one-based count."),
        _API("string_pos", "Returns one-based position of substring or 0 if not found."),
    ),
    *_Section("Strings", _SEGMENT + "70_handle_string_helpers", _pages("Strings")).entries(
        _API("string_count",
            "Counts the occurrences of the substring, overlapping ones included, as the HTML5 runner does; 0 for an "
            "empty substring."),
    ),
    *_Section("Strings", _SEGMENT + "70_handle_string_helpers", reference_page("Strings"), smoke="no").entries(
        _API("string_replace", "Replaces first occurrence of substring."),
        _API("string_replace_all", "Replaces all occurrences of substring."),
        _API("string_delete", "Deletes substring with one-based index and count."),
        _API("string_insert", "Inserts substring at one-based index."),
        _API("string_lower", "Converts to lowercase via GDScript .to_lower()."),
        _API("string_upper", "Converts to uppercase via GDScript .to_upper()."),
        _API("string_trim", "Strips leading and trailing whitespace via .strip_edges()."),
        _API("string_repeat", "Repeats string a given number of times."),
        _API("string_digits", "Extracts only digit characters from the string."),
        _API("string_letters", "Extracts only letter characters from the string."),
        _API("string_lettersdigits", "Extracts only letter and digit characters from the string."),
        _API("string_split", "Splits string on delimiter into an array."),
        _API("string_join", "Joins string() of each value after the delimiter with the delimiter."),
    ),
    *_Section("Strings", _SEGMENT + "70_handle_string_helpers", _pages("Strings")).entries(
        _API("string_format",
            "Formats the value as the HTML5 runner does: JavaScript toFixed(dec), with the integer part padded with "
            "spaces to total."),
    ),
    *_Section("Strings", _SEGMENT + "70_handle_string_helpers", reference_page("Strings"), smoke="no").entries(
        _API("chr", "Returns character from Unicode codepoint via GDScript char()."),
        _API("ord", "Returns Unicode codepoint of first character via .unicode_at()."),
        _API("ansi_char", "Returns character from ANSI codepoint (0-255)."),
    ),

    *_Section("Maths and Numbers", _SEGMENT + "30_numeric_arithmetic",
              reference_page("Maths_And_Numbers"), smoke="no").entries(
        _API("sqrt", "Implemented through runtime numeric helper to preserve NaN behavior."),
    ),
    *_Section("Maths and Numbers", _SEGMENT + "35_maths_numbers", reference_page("Maths_And_Numbers"), smoke="no").entries(
        _API("abs", "Numeric helper lowered through GMRuntime to preserve GML conversions."),
        _API("sign", "Returns -1, 0, or 1 from runtime numeric conversion."),
        _API("floor", "Runtime wrapper around floor with GML numeric conversion."),
        _API("ceil", "Runtime wrapper around ceil with GML numeric conversion."),
        _API("round", "Rounds exact halves to the nearest even integer like GameMaker (banker's rounding)."),
    ),
    *_Section("Maths and Numbers", _SEGMENT + "35_maths_numbers", _pages("Maths_And_Numbers/Number_Functions")).entries(
        _API("math_set_epsilon", "Sets the epsilon used by GML ==, !=, <, <=, > and >= comparisons of reals."),
        _API("math_get_epsilon", "Returns the epsilon used by GML comparisons of reals (0.00001 by default)."),
    ),
    *_Section("Maths and Numbers", _SEGMENT + "35_maths_numbers", reference_page("Maths_And_Numbers"), smoke="no").entries(
        _API("frac", "Returns the fractional portion after GML numeric conversion."),
        _API("sqr", "Squares numeric values through the compatibility runtime."),
        _API("power", "Wraps Godot pow with GML numeric conversion."),
        _API("exp", "Exponential helper exposed through GMRuntime."),
        _API("ln", "Natural logarithm helper exposed through GMRuntime."),
        _API("log2", "Base-2 logarithm helper exposed through GMRuntime."),
        _API("log10", "Base-10 logarithm helper exposed through GMRuntime."),
        _API("clamp", "Clamps numeric values after resolving the bound order."),
        _API("lerp", "Linear interpolation helper with GML numeric conversion."),
        _API("min", "Variadic numeric minimum helper."),
        _API("max", "Variadic numeric maximum helper."),
        _API(("sin", "cos", "tan"), "Radian trigonometry helper."),
        _API("arcsin", "Inverse sine returning radians."),
        _API("arccos", "Inverse cosine returning radians."),
        _API("arctan", "Inverse tangent returning radians."),
        _API("arctan2", "Two-argument inverse tangent returning radians."),
        _API("dsin", "Degree-based sine helper."),
        _API("dcos", "Degree-based cosine helper."),
        _API("dtan", "Degree-based tangent helper."),
        _API("darcsin", "Inverse sine returning degrees."),
        _API("darccos", "Inverse cosine returning degrees."),
        _API("darctan", "Inverse tangent returning degrees."),
        _API("darctan2", "Two-argument inverse tangent returning degrees."),
        _API("degtorad", "Converts degrees to radians through GMRuntime."),
        _API("radtodeg", "Converts radians to degrees through GMRuntime."),
        _API("point_distance", "Distance helper using GameMaker coordinate values.", smoke="yes"),
    ),

    *_Section("Movement and Collisions", _SEGMENT + "35_maths_numbers",
              _pages("Movement_And_Collisions/Collisions")).entries(
        _API("point_in_rectangle", "Whether the point is inside the rectangle, edges included."),
    ),

    *_Section("Maths and Numbers", _SEGMENT + "35_maths_numbers", _pages("Drawing/Colour_And_Alpha")).entries(
        _API("make_color_rgb",
            "Packs truncated RGB channels into GameMaker's 0xBBGGRR colour layout like the runner, without "
            "clamping.", topic=_REFERENCE + "Drawing/Colour_And_Alpha/make_colour_rgb.htm"),
        _API("make_colour_rgb", "British spelling of make_color_rgb."),
        _API("make_color_hsv", "Converts 0-255 hue, saturation and value to a 0xBBGGRR colour like the runner.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/make_colour_hsv.htm"),
        _API("make_colour_hsv", "British spelling of make_color_hsv."),
        _API("merge_color",
            "Moves each channel from col1 towards col2 by an unclamped amount, truncated like the runner.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/merge_colour.htm"),
        _API("merge_colour", "British spelling of merge_color."),
        _API("color_get_red", "Returns the red channel (0-255) of a 0xBBGGRR colour.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/colour_get_red.htm"),
        _API("colour_get_red", "British spelling of color_get_red."),
        _API("color_get_green", "Returns the green channel (0-255) of a 0xBBGGRR colour.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/colour_get_green.htm"),
        _API("colour_get_green", "British spelling of color_get_green."),
        _API("color_get_blue", "Returns the blue channel (0-255) of a 0xBBGGRR colour.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/colour_get_blue.htm"),
        _API("colour_get_blue", "British spelling of color_get_blue."),
        _API("color_get_hue", "Returns the colour's hue as a real on a 0-255 scale, like the runner's Color_RGBtoHSV.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/colour_get_hue.htm"),
        _API("colour_get_hue", "British spelling of color_get_hue."),
        _API("color_get_saturation",
            "Returns the colour's saturation as a real on a 0-255 scale, like the runner's Color_RGBtoHSV.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/colour_get_saturation.htm"),
        _API("colour_get_saturation", "British spelling of color_get_saturation."),
        _API("color_get_value",
            "Returns the colour's value as a real on a 0-255 scale, like the runner's Color_RGBtoHSV.",
            topic=_REFERENCE + "Drawing/Colour_And_Alpha/colour_get_value.htm"),
        _API("colour_get_value", "British spelling of color_get_value."),
        _API("matrix_build_lookat",
            "Builds GameMaker's left-handed look-at view matrix (16 values) for camera and shader APIs.",
            topic=reference_page("Maths_And_Numbers/Matrix_Functions")),
        _API("matrix_build_projection_ortho",
            "Builds GameMaker's left-handed orthographic projection (identity for a zero size or depth) for camera "
            "and shader APIs.",
            topic=reference_page("Maths_And_Numbers/Matrix_Functions"), status="partial", runtime="partial"),
    ),
    *_Section("Maths and Numbers", _SEGMENT + "35_maths_numbers", reference_page("Maths_And_Numbers")).entries(
        _API("point_direction", "Preserves GameMaker degree direction convention over Godot coordinates."),
        _API("lengthdir_x", "Converts GameMaker degree direction to X displacement."),
        _API("lengthdir_y", "Converts GameMaker degree direction to Y displacement with downward screen coordinates."),
        _API("angle_difference", "Normalizes angle differences to the GameMaker -180..180 range."),
        _API("dot_product", "2D vector dot product helper.", smoke="no"),
        _API("dot_product_3d", "3D vector dot product helper.", smoke="no"),
        _API("dot_product_normalised", "Normalized 2D vector dot product helper.", smoke="no"),
        _API("dot_product_3d_normalised", "Normalized 3D vector dot product helper.", smoke="no"),
        _API("random", "Uses the GMRuntime deterministic compatibility RNG."),
        _API("irandom", "Inclusive integer random helper backed by compatibility RNG state."),
        _API("random_range", "Range random helper backed by compatibility RNG state."),
        _API("irandom_range", "Inclusive range integer random helper backed by compatibility RNG state."),
        _API("choose", "Variadic random selection helper backed by compatibility RNG state."),
        _API("randomize", "Reseeds the compatibility RNG from the current monotonic timestamp.", smoke="no"),
        _API("randomise", "Alias for randomize.", smoke="no"),
        _API("random_set_seed", "Sets deterministic compatibility RNG state."),
        _API("random_get_seed", "Returns current deterministic compatibility RNG state."),
    ),

    *_Section("Files INI JSON", _SEGMENT + "65_files_ini_json", reference_page("File_Handling")).entries(
        _API((
            "file_exists", "file_delete", "directory_exists", "directory_create", "directory_destroy",
            "file_text_open_read", "file_text_open_write",
        ), _TEXT_FILE_NOTES),
        _API("file_text_open_append", _TEXT_FILE_NOTES,
            smoke="no"),
        _API(("file_text_close", "file_text_eof", "file_text_read_string"), _TEXT_FILE_NOTES),
        _API("file_text_readln", _TEXT_FILE_NOTES,
            smoke="no"),
        _API((
            "file_text_read_real", "file_text_write_string", "file_text_write_real", "file_text_writeln",
            "file_bin_open", "file_bin_rewrite", "file_bin_close", "file_bin_size", "file_bin_position",
            "file_bin_seek", "file_bin_read_byte", "file_bin_write_byte", "filename_name", "filename_ext",
            "filename_dir", "filename_path", "filename_change_ext",
        ), _TEXT_FILE_NOTES),
        _API(("working_directory", "program_directory", "temp_directory"), _TEXT_FILE_NOTES, smoke="no"),
        _API((
            "ini_open", "ini_open_from_string", "ini_close", "ini_read_string", "ini_read_real", "ini_write_string",
            "ini_write_real", "ini_section_exists", "ini_key_exists", "ini_key_delete", "ini_section_delete",
        ),
            "GameMaker INI format and rules: text values, written by ini_close only after a change, the save area "
            "read before included files."),
        _API(("json_encode", "json_decode", "json_stringify", "json_parse"),
            "JSON encoding sanitizes GML-only values and expands marked DS map/list handles."),
    ),

    *_Section("Buffers", _SEGMENT + "66_buffers", reference_page("Buffers")).entries(
        _API((
            "buffer_create", "buffer_delete", "buffer_exists", "buffer_read", "buffer_write", "buffer_seek",
            "buffer_tell", "buffer_peek", "buffer_poke", "buffer_get_size", "buffer_get_used_size", "buffer_resize",
            "buffer_sizeof", "buffer_copy", "buffer_fill", "buffer_save", "buffer_load", "buffer_save_ext",
            "buffer_load_ext",
        ), _BUFFER_NOTES),
        _API(("buffer_save_async", "buffer_load_async"), _BUFFER_NOTES, smoke="partial", status="partial"),
        _API((
            "buffer_compress", "buffer_decompress", "buffer_base64_encode", "buffer_base64_decode", "buffer_md5",
            "buffer_sha1", "buffer_sha256", "buffer_crc32",
        ), _BUFFER_NOTES),
    ),

    *_Section("Asynchronous Functions", _SEGMENT + "67_async_runtime", reference_page("Asynchronous_Functions")).entries(
        _API(("http_get", "http_post_string", "http_request"),
            "Uses a GMRuntime HTTPRequest bridge with request ids, async_load payloads, and generated Async HTTP "
            "handler dispatch."),
    ),
    *_Section("Asynchronous Functions", _TRANSPILER + "gml_api_manifest",
              reference_page("Asynchronous_Functions"), smoke="n/a", status="unsupported", emitter="no",
              runtime="no").entries(
        _API(("get_open_filename", "get_save_filename", "show_message_async", "show_question_async"),
            "Dialog async APIs require platform UI integration and intentionally emit diagnostics instead of no-op "
            "success."),
    ),

    *_Section("Networking", _SEGMENT + "68_networking", reference_page("Networking"), smoke="partial").entries(
        _API((
            "network_create_socket", "network_create_socket_ext", "network_create_server",
            "network_create_server_raw", "network_connect", "network_connect_async", "network_connect_raw",
            "network_connect_raw_async", "network_send_raw", "network_send_udp", "network_send_udp_raw",
            "network_destroy",
        ),
            "Uses GMRuntime socket handles backed by Godot TCPServer, StreamPeerTCP, or PacketPeerUDP with Async "
            "Networking event dispatch."),
        _API("network_send_packet",
            "Sends buffer payload bytes through the socket runtime; GameMaker packet framing compatibility remains "
            "intentionally unclaimed.", status="partial", runtime="partial"),
        _API("network_send_broadcast",
            "Sends UDP broadcast payload bytes through PacketPeerUDP when the socket is UDP; non-UDP sockets return "
            "-1."),
    ),

    *_Section("Particles GPU Effects", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/GPU_Control"), smoke="partial").entries(
        _API((
            "gpu_set_blendmode", "gpu_get_blendmode", "draw_set_blend_mode", "draw_get_blend_mode",
            "gpu_set_texfilter", "gpu_get_texfilter", "gpu_set_tex_filter", "gpu_get_tex_filter",
            "texture_set_interpolation", "texture_get_interpolation", "gpu_set_texrepeat", "gpu_get_texrepeat",
            "gpu_set_tex_repeat", "texture_set_repeat", "texture_get_repeat", "gpu_set_colorwriteenable",
            "gpu_get_colorwriteenable", "gpu_set_colourwriteenable", "gpu_get_colourwriteenable",
            "gpu_set_cullmode", "gpu_get_cullmode", "gpu_set_alphatestenable", "gpu_get_alphatestenable",
            "gpu_set_alphatestref", "gpu_get_alphatestref",
        ),
            "Stores GameMaker GPU state in the draw runtime and applies supported blend/filter/repeat state to "
            "CanvasItem draw targets."),
        _API((
            "sprite_get_texture", "surface_get_texture", "texture_exists", "texture_get_width",
            "texture_get_height",
        ),
            "Returns GMRuntime texture handles for sprite/surface textures and exposes texture dimensions for "
            "draw/surface/shader code.", topic=reference_page("Drawing/Textures")),
    ),
    *_Section("Particles GPU Effects", _SEGMENT + "51_particles",
              reference_page("Drawing/Particles/Particle_Systems"), status="partial", runtime="partial").entries(
        _API((
            "part_system_exists", "part_system_create", "part_system_create_layer", "part_system_get_layer",
            "part_system_layer", "part_system_depth", "part_system_position", "part_system_destroy",
            "part_system_clear", "part_particles_clear", "part_particles_count", "part_particles_create",
        ),
            "Provides handle-backed particle system lifecycle, layer/depth/position state, counts, clears, and "
            "direct creation with generated Godot particle nodes."),
        _API((
            "part_type_exists", "part_type_create", "part_type_destroy", "part_type_shape", "part_type_size",
            "part_type_scale", "part_type_life", "part_type_speed", "part_type_direction", "part_type_gravity",
            "part_type_orientation", "part_type_colour1", "part_type_colour2", "part_type_colour3",
            "part_type_alpha1", "part_type_alpha2", "part_type_alpha3", "part_type_blend", "part_type_sprite",
        ),
            "Provides handle-backed particle type lifecycle and stores common visual/motion properties; "
            "GPUParticles2D visual output is approximate.", topic=reference_page("Drawing/Particles/Particle_Types")),
        _API((
            "part_emitter_exists", "part_emitter_create", "part_emitter_region", "part_emitter_relative",
            "part_emitter_destroy", "part_emitter_destroy_all", "part_emitter_clear", "part_emitter_enable",
            "part_emitter_burst", "part_emitter_stream",
        ),
            "Provides handle-backed emitter lifecycle, region/relative metadata, generated GPUParticles2D nodes, "
            "and deterministic burst/stream state.", topic=reference_page("Drawing/Particles/Particle_Emitters")),
    ),
    *_Section("Particles GPU Effects", _TRANSPILER + "gml_api_manifest",
              reference_page("Drawing"), smoke="n/a", status="unsupported", emitter="no", runtime="no").entries(
        _API((
            "effect_create_above", "effect_create_below", "effect_clear", "d3d_set_lighting",
            "d3d_light_define_direction",
        ),
            "GameMaker effects and legacy lighting do not have safe immediate-mode Godot equivalents and produce "
            "explicit diagnostics."),
    ),

    *_Section("Shaders", _SEGMENT + "48_drawing_basic_forms",
              _pages("Asset_Management/Shaders"), smoke="partial").entries(
        _API((
            "shader_set", "shader_reset", "shader_get_name", "shader_is_compiled", "shader_get_uniform",
            "shader_get_sampler_index", "shader_set_uniform_f", "shader_set_uniform_i",
            "shader_set_uniform_f_array", "shader_set_uniform_i_array",
        ), _SHADER_NOTES),
        _API("texture_set_stage", _SHADER_NOTES, topic=_pages("Drawing/Textures")),
        _API("shader_set_uniform_matrix",
            "Sets a Godot mat4 uniform to the current compatibility matrix; exact GameMaker matrix-stack parity "
            "remains pending matrix-function support.", smoke="yes", status="partial", runtime="partial"),
    ),
    *_Section("Shaders", _TRANSPILER + "gml_api_manifest",
              _pages("Asset_Management/Shaders"), smoke="no", status="unsupported", emitter="no",
              runtime="no").entries(
        _API("shader_enable_corner_id",
            "GameMaker corner-ID color-bit injection requires a custom vertex emission path that the current "
            "CanvasItem draw runtime cannot safely emulate."),
    ),

    *_Section("Physics", _SEGMENT + "69_physics", reference_page("Physics"), smoke="partial").entries(
        _API((
            "physics_world_create", "physics_world_gravity", "physics_world_gravity_get",
            "physics_world_update_speed", "physics_pause_enable", "physics_fixture_create",
            "physics_fixture_delete", "physics_fixture_set_box_shape", "physics_fixture_set_circle_shape",
            "physics_fixture_set_density", "physics_fixture_set_friction", "physics_fixture_set_restitution",
            "physics_fixture_set_linear_damping", "physics_fixture_set_angular_damping",
            "physics_fixture_set_sensor", "physics_fixture_bind", "physics_apply_force", "physics_apply_impulse",
            "physics_apply_local_force", "physics_apply_local_impulse", "physics_apply_angular_impulse",
            "physics_apply_torque", "physics_joint_distance_create", "physics_joint_revolute_create",
            "physics_joint_delete", "physics_joint_get_value", "physics_joint_set_value",
            "physics_joint_enable_motor", "physics_mass_properties",
        ),
            "Provides scoped Godot 2D physics wrappers for world gravity state, fixture CollisionShape2D binding, "
            "and RigidBody2D force/impulse helpers."),
    ),
    *_Section("Physics", _TRANSPILER + "gml_api_manifest",
              reference_page("Physics"), smoke="partial", status="unsupported", emitter="no", runtime="no").entries(
        _API((
            "physics_joint_prismatic_create", "physics_joint_pulley_create", "physics_joint_gear_create",
            "physics_joint_weld_create", "physics_joint_rope_create", "physics_joint_wheel_create",
            "physics_joint_friction_create", "physics_particle_create",
        ),
            "This Box2D-specific joint or physics particle API has no safe portable Godot 2D runtime mapping yet "
            "and produces an explicit diagnostic."),
    ),

    *_Section("Script Functions", _SEGMENT + "20_methods_and_exceptions",
              _OVERVIEW + "Script_Functions.htm", smoke="partial").entries(
        _API((
            "method_call", "script_execute", "script_exists", "script_get_name", "script_get_callable",
            "global_function", "argument_count",
        ),
            "Provides method/script call helpers, script registry lookup, script_execute, and scoped legacy "
            "argument variables."),
    ),
    *_Section("Script Functions", _TRANSPILER + "gml_api_manifest",
              _OVERVIEW + "Script_Functions.htm", smoke="n/a", status="unsupported", emitter="no",
              runtime="no").entries(
        _API("external_call",
            "Native extension calls require an explicit plugin hook surface and are rejected instead of emitted as "
            "invalid GDScript."),
    ),

    *_Section("Preprocessor", _TRANSPILER + "statement_parser",
              _OVERVIEW + "GML_Overview.htm", smoke="no", parser="yes", runtime="n/a").entries(
        _API("#macro", "Macro declarations and configuration overrides are supported."),
    ),
    *_Section("Preprocessor", _TRANSPILER + "preprocessor",
              _OVERVIEW + "Commenting_Code.htm", smoke="no", parser="yes", runtime="n/a").entries(
        _API(("#region", "#endregion"), "Editor-only region directives are stripped before tokenization."),
    ),
    *_Section("Preprocessor", _TRANSPILER + "preprocessor",
              _OVERVIEW + "GML_Overview.htm", smoke="no", parser="yes", runtime="n/a").entries(
        _API("#define",
            "Defines conditional symbols and lowers value defines through the existing macro expansion path."),
        _API("#if", _CONDITIONAL_NOTES),
        _API(("#ifdef", "#ifndef"), "Defined-symbol conditionals skip inactive source before tokenization."),
        _API(("#elif", "#else", "#endif"), _CONDITIONAL_NOTES),
        _API(("#import", "#include"),
            "Import/include-style directives are rejected with source-line diagnostics until multi-file include "
            "policy is explicit.", status="unsupported", emitter="n/a"),
    ),

    *_Section("Rooms and Layers", _SEGMENT + "11_layers",
              reference_page("Asset_Management/Rooms/General_Layer_Functions"), parser="yes").entries(
        _API((
            "layer_add_instance", "layer_background_alpha", "layer_background_blend", "layer_background_get_id",
            "layer_create",
        ), _LAYER_NOTES),
        _API(("layer_depth", "layer_destroy", "layer_element_move", "layer_exists"), _LAYER_NOTES, smoke="no"),
        _API(("layer_get_all", "layer_get_all_elements"), _LAYER_NOTES),
        _API("layer_get_depth", _LAYER_NOTES, smoke="no"),
        _API("layer_get_element_type", _LAYER_NOTES),
        _API("layer_get_hspeed", _LAYER_NOTES, smoke="no"),
        _API("layer_get_id", _LAYER_NOTES),
        _API((
            "layer_get_id_at_depth", "layer_get_name", "layer_get_visible", "layer_get_vspeed", "layer_get_x",
            "layer_get_y", "layer_hspeed", "layer_set_visible", "layer_vspeed", "layer_x", "layer_y",
        ), _LAYER_NOTES, smoke="no"),
    ),
    *_Section("Rooms and Layers", _SEGMENT + "11_layers",
              reference_page("Asset_Management/Rooms/Tile_Map_Layers"), parser="yes").entries(
        _API((
            "layer_tilemap_create", "layer_tilemap_get_id", "tilemap_get", "tilemap_get_height",
            "tilemap_get_width", "tilemap_set",
        ),
            "Creates and edits TileMapLayer elements through stable GMRuntime layer-element handles while "
            "preserving GameMaker cell bounds and tile-data transform flags."),
    ),
    *_Section("Rooms and Layers", _SEGMENT + "11_layers",
              reference_page("Asset_Management/Rooms/General_Layer_Functions"), smoke="no", status="unsupported",
              parser="yes", emitter="n/a", runtime="n/a").entries(
        _API("layer_background_create",
            "Runtime background elements are not created until background asset conversion has a mutable runtime "
            "representation."),
        _API("layer_sprite_get_id",
            "Sprite asset layer elements need the texture/skeletal API surface tracked by #568."),
        _API("layer_sprite_create",
            "Runtime sprite layer elements are deferred to texture/sprite element compatibility tracked by #568."),
        _API("layer_particle_get_instance",
            "Particle layer elements are resolved by particle system handles; direct layer element particle "
            "instances remain tracked by #564/#566."),
        _API("layer_particle_create",
            "Runtime particle layer element creation remains delegated to the particle system compatibility surface "
            "from #564."),
    ),

    *_Section("Sequences and Timelines", _SEGMENT + "61_sequences_timelines",
              reference_page("Asset_Management/Timelines"), smoke="no", status="partial", parser="yes",
              runtime="partial").entries(
        _API(("timeline_clear", "timeline_exists", "timeline_get_name", "timeline_max_moment"), _TIMELINE_NOTES),
        _API("timeline_moment_add_script", _TIMELINE_NOTES, smoke="yes"),
        _API(("timeline_moment_clear", "timeline_size"), _TIMELINE_NOTES),
        _API("timeline_step", _TIMELINE_NOTES, smoke="yes"),
    ),
    *_Section("Sequences and Timelines", _SEGMENT + "61_sequences_timelines",
              reference_page("Asset_Management/Sequences"), smoke="no", status="partial", parser="yes",
              runtime="partial").entries(
        _API("layer_sequence_create", _SEQUENCE_NOTES, smoke="yes"),
        _API(("layer_sequence_destroy", "layer_sequence_get_headdir", "layer_sequence_get_headpos"), _SEQUENCE_NOTES),
        _API("layer_sequence_get_instance", _SEQUENCE_NOTES, smoke="yes"),
        _API(("layer_sequence_get_speedscale", "layer_sequence_headdir"), _SEQUENCE_NOTES),
        _API("layer_sequence_headpos", _SEQUENCE_NOTES, smoke="yes"),
        _API(("layer_sequence_is_finished", "layer_sequence_is_paused"), _SEQUENCE_NOTES),
        _API("layer_sequence_pause", _SEQUENCE_NOTES, smoke="yes"),
        _API("layer_sequence_play", _SEQUENCE_NOTES),
        _API(("layer_sequence_speedscale", "layer_sequence_step"), _SEQUENCE_NOTES, smoke="yes"),
        _API(("sequence_create", "sequence_destroy", "sequence_exists", "sequence_get"), _SEQUENCE_NOTES),
        _API("sequence_track_new",
            "Runtime track authoring is rejected until GameMaker sequence track structs can be converted to Godot "
            "AnimationPlayer/Animation resources.", status="unsupported", emitter="n/a", runtime="n/a"),
        _API("sequence_keyframe_new",
            "Runtime keyframe authoring is rejected until authored sequence tracks are mapped to AnimationPlayer "
            "tracks.", status="unsupported", emitter="n/a", runtime="n/a"),
        _API("sequence_keyframedata_new",
            "Runtime keyframe data structs are rejected until sequence track evaluation has a Godot "
            "AnimationPlayer-backed representation.", status="unsupported", emitter="n/a", runtime="n/a"),
        _API("sequence_get_objects",
            "Object-track introspection is unsupported until converted sequence tracks preserve object bindings.",
            status="unsupported", emitter="n/a", runtime="n/a"),
        _API("sequence_instance_override_object",
            "Sequence object-track overrides are unsupported until object tracks are converted rather than stored "
            "as metadata only.", status="unsupported", emitter="n/a", runtime="n/a"),
    ),

    *_Section("Sprites and Textures", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/Textures"), smoke="no", status="partial", runtime="partial").entries(
        _API(("draw_flush", "draw_texture_flush", "sprite_flush", "sprite_flush_multi"), _TEXTURE_NOTES),
        _API("sprite_get_uvs", _TEXTURE_NOTES, smoke="yes"),
        _API(("sprite_prefetch", "sprite_prefetch_multi", "texture_debug_messages", "texture_flush"), _TEXTURE_NOTES),
        _API(("texture_get_texel_height", "texture_get_texel_width", "texture_get_uvs"), _TEXTURE_NOTES, smoke="yes"),
        _API(("texture_global_scale", "texture_is_ready", "texture_prefetch", "texturegroup_get_fonts"),
            _TEXTURE_NOTES),
        _API(("texturegroup_get_names", "texturegroup_get_sprites"), _TEXTURE_NOTES, smoke="yes"),
        _API((
            "texturegroup_get_status", "texturegroup_get_textures", "texturegroup_get_tilesets",
            "texturegroup_load", "texturegroup_set_mode", "texturegroup_unload",
        ), _TEXTURE_NOTES),
    ),
    *_Section("Sprites and Textures", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Asset_Management/Sprites/Skeletal_Animation"), smoke="no", status="unsupported",
              parser="yes", emitter="n/a", runtime="n/a").entries(
        _API((
            "skeleton_animation_get", "skeleton_animation_set", "skeleton_animation_get_ext",
            "skeleton_animation_set_ext", "skeleton_animation_get_duration", "skeleton_animation_mix",
            "skeleton_animation_list", "skeleton_animation_clear", "skeleton_animation_get_frames",
            "skeleton_animation_get_frame", "skeleton_animation_set_frame", "skeleton_animation_get_position",
            "skeleton_animation_set_position", "skeleton_animation_get_event_frames",
            "skeleton_animation_is_looping", "skeleton_animation_is_finished", "skeleton_skin_get",
            "skeleton_skin_set", "skeleton_skin_list", "skeleton_attachment_get", "skeleton_attachment_set",
            "skeleton_bone_data_get", "skeleton_bone_data_set", "skeleton_bone_state_get",
            "skeleton_bone_state_set", "skeleton_slot_data", "skeleton_slot_colour_set", "skeleton_slot_colour_get",
            "skeleton_collision_draw_set",
        ),
            "Spine/skeletal sprite APIs require source skeleton data conversion to Godot "
            "Skeleton2D/AnimationPlayer; GM2Godot emits an explicit diagnostic instead of generating invalid "
            "GDScript."),
    ),

    *_Section("Flex Panels", _SEGMENT + "71_flex_panels", reference_page("Flex_Panels"), smoke="no").entries(
        _API("flexpanel_create_node", _FLEX_NODE_NOTES,
            smoke="yes"),
        _API((
            "flexpanel_delete_node", "flexpanel_node_get_child", "flexpanel_node_get_child_hash",
            "flexpanel_node_get_data", "flexpanel_node_get_measure_function", "flexpanel_node_get_name",
            "flexpanel_node_get_num_children", "flexpanel_node_get_parent", "flexpanel_node_get_struct",
        ), _FLEX_NODE_NOTES),
        _API(("flexpanel_node_insert_child", "flexpanel_node_layout_get_position"), _FLEX_NODE_NOTES, smoke="yes"),
        _API((
            "flexpanel_node_remove_all_children", "flexpanel_node_remove_child", "flexpanel_node_set_name",
        ), _FLEX_NODE_NOTES),
        _API((
            "flexpanel_calculate_layout", "flexpanel_node_style_set_width", "flexpanel_node_style_set_height",
        ), _FLEX_LAYOUT_NOTES, smoke="yes", status="partial", runtime="partial"),
        _API((
            "flexpanel_node_style_set_min_width", "flexpanel_node_style_set_max_width",
            "flexpanel_node_style_set_min_height", "flexpanel_node_style_set_max_height",
            "flexpanel_node_style_set_aspect_ratio", "flexpanel_node_style_set_position",
            "flexpanel_node_style_set_position_type", "flexpanel_node_style_set_margin",
            "flexpanel_node_style_set_padding", "flexpanel_node_style_set_border",
        ), _FLEX_LAYOUT_NOTES, status="partial", runtime="partial"),
        _API("flexpanel_node_style_set_gap", _FLEX_LAYOUT_NOTES, smoke="yes", status="partial", runtime="partial"),
        _API((
            "flexpanel_node_style_set_direction", "flexpanel_node_style_set_flex_direction",
            "flexpanel_node_style_set_flex_wrap", "flexpanel_node_style_set_flex_basis",
            "flexpanel_node_style_set_flex_grow", "flexpanel_node_style_set_flex_shrink",
            "flexpanel_node_style_set_flex", "flexpanel_node_style_set_justify_content",
            "flexpanel_node_style_set_align_items", "flexpanel_node_style_set_align_self",
            "flexpanel_node_style_set_align_content", "flexpanel_node_style_set_display",
            "flexpanel_node_style_get_width", "flexpanel_node_style_get_height",
            "flexpanel_node_style_get_min_width", "flexpanel_node_style_get_max_width",
            "flexpanel_node_style_get_min_height", "flexpanel_node_style_get_max_height",
            "flexpanel_node_style_get_aspect_ratio", "flexpanel_node_style_get_position",
            "flexpanel_node_style_get_position_type", "flexpanel_node_style_get_margin",
            "flexpanel_node_style_get_padding", "flexpanel_node_style_get_border", "flexpanel_node_style_get_gap",
            "flexpanel_node_style_get_direction", "flexpanel_node_style_get_flex_direction",
            "flexpanel_node_style_get_flex_wrap", "flexpanel_node_style_get_flex_basis",
            "flexpanel_node_style_get_flex_grow", "flexpanel_node_style_get_flex_shrink",
            "flexpanel_node_style_get_flex", "flexpanel_node_style_get_justify_content",
            "flexpanel_node_style_get_align_items", "flexpanel_node_style_get_align_self",
            "flexpanel_node_style_get_align_content", "flexpanel_node_style_get_display",
        ), _FLEX_LAYOUT_NOTES, status="partial", runtime="partial"),
        _API("flexpanel_node_set_measure_function",
            "Lowered to an explicit runtime diagnostic because custom measure callbacks require a full "
            "Yoga-compatible solver.", status="unsupported"),
    ),

    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("Debugging"), smoke="no").entries(
        _API("show_debug_message",
            "Formats values with GameMaker string semantics and prints to the Godot output log."),
        _API("debug_mode",
            "False, as in a normal GameMaker run; the application/config/gm2godot_debug_mode project setting turns "
            "it on."),
        _API(("fps", "fps_real"), "Reads Engine frames-per-second through GMRuntime built-in globals."),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("OS_And_Compiler"), smoke="no").entries(
        _API("os_browser", "Returns browser_not_a_browser outside web exports and a deterministic web fallback."),
        _API("os_device", "Provides the deprecated device variable with a deterministic unknown fallback."),
        _API("os_type", "Maps Godot OS.get_name values to GameMaker OS compatibility constants.", smoke="yes"),
        _API("os_version", "Maps Godot OS.get_version into a GameMaker-style numeric version where possible."),
        _API("os_is_paused", "Returns a deterministic false value because Godot pause/focus state is event-driven."),
        _API("os_is_network_connected",
            "Returns a deterministic true value; active OS connection prompts are not attempted."),
        _API("os_get_config", "Reads an optional project setting for converted configuration names."),
        _API("os_get_language", "Maps TranslationServer locale to a two-letter language code."),
        _API("os_get_region", "Maps TranslationServer locale to a region code when available."),
        _API("os_get_info", "Returns a struct with Godot-backed OS, version, locale, and processor metadata.",
            smoke="yes"),
        _API("parameter_count", "Reads Godot command-line arguments."),
        _API("parameter_string", "Reads Godot command-line arguments by index."),
        _API("environment_get_variable", "Uses OS.get_environment with GameMaker's empty-string fallback behavior."),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("Debugging")).entries(
        _API("show_debug_message_ext", "Formats placeholder values and prints to the Godot output log."),
        _API("code_is_compiled", "Returns whether the project is running outside the Godot editor feature set.",
            smoke="no"),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("Garbage_Collection"), smoke="no").entries(
        _API("gc_enable", "Tracks the requested GameMaker GC enabled state for compatibility checks."),
        _API("gc_is_enabled", "Returns the tracked compatibility GC enabled state."),
        _API("gc_collect",
            "Records an explicit compatibility collection request without forcing Godot memory reclamation.",
            smoke="yes"),
        _API("gc_target_frame_time", "Tracks the requested GameMaker GC target frame time."),
        _API("gc_get_target_frame_time", "Returns the tracked compatibility GC target frame time."),
        _API("gc_get_stats", "Returns deterministic Godot compatibility GC stats."),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("OS_And_Compiler"), smoke="no").entries(
        _API("gml_pragma",
            "Does nothing when run, as the pragma is compile-time; the converter runs \"global\" pragma code from "
            "scripts before the first room."),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("Debugging"), smoke="no").entries(
        _API("show_debug_overlay",
            "Does nothing, as in the HTML5 runner; the runner's debug overlay is a developer tool."),
        _API(("is_debug_overlay_open", "is_mouse_over_debug_overlay", "is_keyboard_used_debug_overlay"),
            "Returns false, as in the HTML5 runner, since the debug overlay never opens."),
        _API("debug_event",
            "Does nothing and returns undefined, as in the HTML5 runner; debugger events are a runner developer "
            "tool."),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc", reference_page("OS_And_Compiler"), smoke="no").entries(
        _API("scheduler_resolution_set",
            "Does nothing, as in the HTML5 runner; the Windows scheduler resolution does not affect game logic."),
        _API("scheduler_resolution_get", "Returns -1 (the default resolution), as in the HTML5 runner."),
        _API(("os_powersave_enable", "os_lock_orientation"), "Does nothing, as in the HTML5 runner."),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc",
              reference_page("Debugging"), smoke="no", status="partial", runtime="partial").entries(
        _API("debug_get_callstack",
            "Uses Godot stack frames where available and appends GameMaker's trailing 0 sentinel."),
        _API("exception_unhandled_handler",
            "Stores and returns the requested handler, but Godot fatal exception interception is not equivalent."),
        _API("show_message", "Prints the message to Godot output instead of opening a blocking native modal dialog.",
            smoke="yes"),
        _API("show_error",
            "Reports through push_error and warns for abort requests instead of terminating automatically.",
            smoke="yes"),
    ),
    *_Section("OS Compiler Debug GC", _SEGMENT + "72_os_debug_gc",
              reference_page("Garbage_Collection"), status="partial", runtime="partial").entries(
        _API("weak_ref_create",
            "Uses Godot WeakRef for Objects and a compatibility wrapper for dictionary-backed GML structs."),
        _API(("weak_ref_alive", "weak_ref_any_alive"),
            "Checks compatibility weak references; dictionary-backed GML structs cannot be weakly referenced by "
            "Godot.", smoke="no"),
    ),
    *_Section("OS Compiler Debug GC", "src.conversion.gml_runtime_parts",
              reference_page("OS_And_Compiler"), smoke="no", status="planned", emitter="no", runtime="no").entries(
        _API(("GM_build_date", "GM_build_type"),
            "Requires generated build metadata from the converted project/export pipeline."),
        _API("GM_version", "Requires generated GameMaker project version metadata."),
        _API("GM_runtime_version",
            "Requires an explicit compatibility policy for reporting GameMaker runtime versions under Godot."),
        _API("GM_project_filename", "Requires generated source project metadata."),
        _API("GM_is_sandboxed", "Requires an explicit export-target sandbox policy."),
        _API("gml_release_mode", "Requires generated compile/export mode metadata."),
        _API("os_set_orientation_lock",
            "Orientation locking requires platform/export-specific project settings rather than a portable runtime "
            "call.", status="unsupported"),
    ),
    *_Section("OS Compiler Debug GC", "src.conversion.gml_runtime_parts",
              reference_page("Debugging"), smoke="no", status="unsupported", emitter="no", runtime="no").entries(
        _API(("get_integer", "get_string"), "Blocking debug input dialogs are unsupported in converted runtime code."),
        _API("show_question", "Blocking debug question dialogs are unsupported in converted runtime code."),
        _API(("debug_input_record", "debug_input_save"), "GameMaker debug input recording is runner-specific."),
        _API("debug_input_playback", "GameMaker debug input playback is runner-specific."),
    ),

    *_Section("OS and Device Media", _SEGMENT + "72_os_debug_gc",
              _REFERENCE + "Strings/clipboard_set_text.htm").entries(
        _API("clipboard_has_text",
            "Uses DisplayServer clipboard support and emits a one-time fallback warning when native clipboard "
            "support is unavailable."),
        _API("clipboard_get_text",
            "Reads DisplayServer clipboard text and emits a one-time fallback warning when native clipboard support "
            "is unavailable."),
        _API("clipboard_set_text",
            "Writes DisplayServer clipboard text and records a deterministic fallback value for targets without "
            "clipboard support.", topic=_pages("Strings")),
    ),
    *_Section("OS and Device Media", _SEGMENT + "73_platform_services",
              reference_page("Web_And_HTML5"), smoke="no", status="partial").entries(
        _API("url_open",
            "Uses OS.shell_open outside web exports and allows a web hook to provide target-specific window "
            "behavior.", runtime="no"),
        _API("url_open_ext",
            "Uses OS.shell_open outside web exports and allows a web hook to honor the HTML5 target parameter.",
            runtime="no"),
        _API("url_open_full",
            "Uses OS.shell_open outside web exports and allows a web hook to honor the HTML5 target/options "
            "parameters.", runtime="no"),
        _API("url_get_domain",
            "Returns an empty string without a web hook; hook implementations can report the hosting domain.",
            smoke="yes"),
        _API("browser_height", "Falls back to the Godot window height when no browser/web hook is registered.",
            smoke="yes"),
        _API("browser_width", "Falls back to the Godot window width when no browser/web hook is registered.",
            smoke="yes"),
        _API("browser_input_capture", "No-ops unless a web hook implements browser input capture policy.", smoke="yes"),
        _API("webgl_enabled", "Matches GameMaker's non-browser true fallback unless a web hook reports otherwise."),
    ),
    *_Section("OS and Device Media", _SEGMENT + "48_drawing_basic_forms",
              reference_page("Drawing/Videos"), status="partial", runtime="partial").entries(
        _API("video_open",
            "Creates a hidden Godot VideoStreamPlayer for Ogg Theora/GDExtension-backed streams; camera constraints "
            "and unsupported formats emit diagnostics."),
        _API("video_close",
            "Stops and releases the generated VideoStreamPlayer and invalidates the compatibility surface."),
        _API("video_draw",
            "Returns GameMaker-style status/surface data backed by the current Godot video texture or a "
            "deterministic placeholder surface."),
        _API("video_set_volume", "Maps linear video volume to VideoStreamPlayer.volume."),
        _API("video_pause", "Maps to VideoStreamPlayer.paused."),
        _API("video_resume", "Unpauses the generated VideoStreamPlayer and restarts playback if necessary."),
        _API("video_enable_loop", "Maps loop state to VideoStreamPlayer.loop."),
        _API("video_seek_to", "Maps to VideoStreamPlayer.stream_position."),
        _API("video_is_looping", "Returns generated video loop state."),
        _API("video_get_volume", "Returns generated VideoStreamPlayer linear volume state."),
        _API("video_get_duration", "Returns VideoStreamPlayer stream length when available."),
        _API("video_get_position", "Returns VideoStreamPlayer stream position when available."),
        _API("video_get_status", "Returns GameMaker-compatible closed/preparing/playing/paused status constants."),
        _API("video_get_format",
            "Returns RGBA format for Godot video texture playback; YUV platform paths remain diagnostic-only."),
    ),
    *_Section("OS and Device Media", "src.conversion.gml_runtime_parts",
              reference_page("Game_Input/Device_Input"), smoke="no", status="unsupported", emitter="no",
              runtime="no").entries(
        _API(("device_get_tilt_x", "device_get_tilt_y", "device_get_tilt_z", "device_is_keypad_open"),
            "Device sensor/orientation APIs require per-target permission and sensor bridges; GM2Godot rejects them "
            "instead of emitting unresolved calls."),
        _API(("os_check_permission", "os_request_permission"),
            "Runtime permission APIs require platform plugins or export-template integration for clipboard, "
            "sensors, microphone, camera, and browser APIs.", topic=reference_page("OS_And_Compiler")),
    ),

    *_Section("Platform Services", _SEGMENT + "73_platform_services",
              reference_page("Steam"), status="partial", runtime="partial").entries(
        _API("steam_is_initialized",
            "Returns false without a registered Steam hook; registered Steam addons can override the value."),
    ),
    *_Section("Platform Services", _SEGMENT + "73_platform_services",
              reference_page("UWP_And_XBox_Live"), status="partial", runtime="partial").entries(
        _API("xboxlive_user_is_signed_in",
            "Returns false without a registered Xbox Live hook; platform addons can provide real account state."),
        _API("xboxlive_user_is_signing_in",
            "Returns false without a registered Xbox Live hook; platform addons can provide real sign-in state."),
        _API("xboxlive_gamertag_for_user", "Returns an empty string without a registered Xbox Live hook."),
        _API("xboxlive_show_account_picker",
            "Routes through a required Xbox Live hook and reports an explicit diagnostic when unavailable.",
            smoke="no"),
    ),
    *_Section("Platform Services", _SEGMENT + "73_platform_services",
              reference_page("Live_Wallpapers"), smoke="no", status="partial", runtime="partial").entries(
        _API(("wallpaper_set_config", "wallpaper_set_subscriptions"),
            "Routes through a required live wallpaper hook and reports an explicit diagnostic when unavailable."),
        _API(("cloud_synchronise", "cloud_string_save", "cloud_file_save"),
            "Routes through a required cloud-save hook because the built-in Android cloud API is obsolete.",
            topic=reference_page("Asynchronous_Functions")),
        _API((
            "steam_activate_overlay", "steam_get_persona_name", "steam_set_achievement", "steam_get_achievement",
            "steam_user_owns_dlc", "steam_download_scores", "steam_upload_score", "steam_ugc_create_item",
            "steam_ugc_publish",
        ),
            "Steam APIs now live in the Steam extension and need an optional Godot Steam addon hook; GM2Godot "
            "rejects unhooked calls with this diagnostic. Calls lower to "
            "GMRuntime.gml_platform_service_call(service, api, args) and emit a deterministic runtime diagnostic "
            "when the service hook is missing.", topic=reference_page("Steam")),
        _API((
            "iap_data", "iap_activate", "iap_status", "iap_enumerate_products", "iap_restore_all", "iap_acquire",
            "iap_consume", "iap_product_details", "iap_purchase_details", "mac_refresh_receipt_validation",
        ),
            "Store purchase APIs are deprecated or extension-backed and require a platform store addon/plugin "
            "integration. Calls lower to GMRuntime.gml_platform_service_call(service, api, args) and emit a "
            "deterministic runtime diagnostic when the service hook is missing.", topic=reference_page("In_App_Purchases")),
        _API((
            "clickable_exists", "clickable_add", "clickable_add_ext", "clickable_change", "clickable_change_ext",
            "clickable_set_style", "clickable_delete", "analytics_event", "analytics_event_ext",
            "http_get_request_crossorigin", "http_set_request_crossorigin",
        ),
            "HTML5 DOM/CORS helpers require a web export policy and JavaScript bridge hook instead of a portable "
            "Godot runtime call. Calls lower to GMRuntime.gml_platform_service_call(service, api, args) and emit a "
            "deterministic runtime diagnostic when the service hook is missing.", topic=reference_page("Web_And_HTML5")),
        _API((
            "uwp_suspend", "uwp_is_suspending", "uwp_is_constrained", "uwp_was_terminated",
            "uwp_was_closed_by_user", "uwp_show_help", "uwp_license_trial_version", "uwp_license_trial_user",
            "uwp_license_trial_time_remaining", "uwp_check_privilege", "xboxlive_get_user_count",
            "xboxlive_get_user", "xboxlive_get_activating_user", "xboxlive_user_is_guest",
            "xboxlive_user_is_active", "xboxlive_user_is_remote", "xboxlive_user_id_for_user",
            "xboxlive_sponsor_for_user", "xboxlive_set_rich_presence", "xboxlive_gamedisplayname_for_user",
            "xboxlive_user_for_pad", "xboxlive_pad_for_user", "xboxlive_pad_count_for_user",
            "xboxlive_agegroup_for_user", "xboxlive_gamerscore_for_user", "xboxlive_show_profile_card_for_user",
            "xboxlive_reputation_for_user", "xboxlive_sprite_add_from_gamerpicture",
            "xboxlive_generate_player_session_id", "xboxlive_set_savedata_user", "xboxlive_get_savedata_user",
            "xboxlive_get_file_error", "xboxlive_stats_setup", "xboxlive_stats_add_user",
            "xboxlive_stats_remove_user", "xboxlive_stats_flush_user", "xboxlive_stats_set_stat_real",
            "xboxlive_stats_set_stat_int", "xboxlive_stats_set_stat_string", "xboxlive_stats_delete_stat",
            "xboxlive_stats_get_stat_names", "xboxlive_stats_get_stat", "xboxlive_stats_get_leaderboard",
            "xboxlive_stats_get_social_leaderboard", "xboxlive_achievement_show_achievements",
            "xboxlive_achievement_load_friends", "xboxlive_achievement_load_leaderboard",
            "xboxlive_achievements_set_progress", "xboxlive_get_stats_for_user", "xboxlive_read_player_leaderboard",
            "xboxlive_fire_event", "xboxlive_matchmaking_start", "xboxlive_matchmaking_stop",
            "xboxlive_matchmaking_create", "xboxlive_matchmaking_find", "xboxlive_matchmaking_session_get_users",
            "xboxlive_matchmaking_join_session", "xboxlive_matchmaking_session_leave",
            "xboxlive_matchmaking_send_invites", "xboxlive_matchmaking_set_joinable_session",
            "xboxlive_matchmaking_join_invite",
        ),
            "UWP/Xbox Live APIs require a closed platform SDK/export runner or a registered platform addon hook. "
            "Calls lower to GMRuntime.gml_platform_service_call(service, api, args) and emit a deterministic "
            "runtime diagnostic when the service hook is missing.", topic=reference_page("UWP_And_XBox_Live")),
    ),
    *_Section("Platform Services", "src.conversion.events.mappings.other_async_steam",
              reference_page("Steam"), status="partial", emitter="n/a", runtime="n/a").entries(
        _API("async_steam_event",
            "Async Steam event mapping is generated; payload production depends on a Steam addon hook."),
    ),
    *_Section("Platform Services", "src.conversion.events.mappings.other_async_platform",
              reference_page("Asynchronous_Functions"), status="partial", emitter="n/a", runtime="n/a").entries(
        _API("async_cloud_save_event",
            "Async Cloud Save event mapping is generated; payload production depends on a cloud-save addon hook."),
        _API("async_social_event",
            "Async Social/platform event mapping is generated; payload production depends on the platform addon.",
            topic=reference_page("UWP_And_XBox_Live")),
        _API("async_push_notification_event",
            "Async Push Notification event mapping is generated; notification delivery depends on a mobile "
            "notification extension."),
    ),
    *_Section("Platform Services", "src.conversion.events.mappings.other_wallpaper",
              reference_page("Live_Wallpapers"), status="partial", emitter="n/a", runtime="n/a").entries(
        _API("wallpaper_config_event",
            "Wallpaper Config event mapping is generated; payload production depends on the live wallpaper "
            "companion hook."),
        _API("wallpaper_subscription_data_event",
            "Wallpaper Subscription Data event mapping is generated; payload production depends on the live "
            "wallpaper companion hook."),
    ),
    *_Section("Platform Services", _TRANSPILER + "gml_api_manifest",
              reference_page("Asynchronous_Functions"), status="partial", emitter="n/a", runtime="n/a").entries(
        _API("push_notifications_extension",
            "Current GameMaker push notification behavior is extension-backed; converted projects need an explicit "
            "mobile notification addon."),
    ),

    *_Section("Time", _SEGMENT + "56_dates", _pages("Maths_And_Numbers/Date_And_Time")).entries(
        _API(tuple(DATE_RUNTIME_FUNCTIONS),
            "Computed as the HTML5 runner's Function_Date.js does, with JavaScript Date semantics and the local "
            "time zone's rules (TZ or /etc/localtime; the current system offset where no zone data exists)."),
    ),

    *_Section("Extensions", "src.conversion.resource_index",
              _REFERENCE + "GML_Reference.htm", smoke="no", status="unsupported", emitter="no",
              runtime="no").entries(
        _API("external_define", "Native extension calls require explicit project mapping or GDExtension hooks."),
        _API("extension_function_discovery",
            "Indexes GameMaker extension function metadata from .yy files so calls can be classified separately "
            "from user scripts.", smoke="yes", status="partial", emitter="n/a", runtime="n/a"),
    ),
    *_Section("Extensions", _TRANSPILER + "extension_functions",
              _REFERENCE + "GML_Reference.htm", status="partial").entries(
        _API("extension_function_mapping",
            "Project-local gm2godot_extension_functions.json mappings lower extension calls to explicit Godot "
            "addon/GDExtension hook targets."),
    ),
    *_Section("Extensions", _TRANSPILER + "emitter", _REFERENCE + "GML_Reference.htm", runtime="no").entries(
        _API("extension_unmapped_diagnostic",
            "Unmapped extension functions produce actionable diagnostics naming the extension function and mapping "
            "file."),
    ),
    *_Section("Extensions", "src.conversion.extension_compatibility",
              _REFERENCE + "GML_Reference.htm", smoke="no", emitter="n/a", runtime="n/a").entries(
        _API("extension_native_security_policy",
            "Documents why native extension calls require explicit local mappings and target-specific Godot plugin "
            "or GDExtension review."),
    ),

    *_Section("Full-Game Fixtures", "tests.fixtures.part2",
              _REFERENCE + "GML_Reference.htm", emitter="n/a", runtime="n/a").entries(
        _API("compatibility_fixture_suite",
            "Part 2 fixture catalog maps GameMaker source expectations to headless generated Godot assertion paths."),
        _API("part2_fixture_top_down_movement_collision",
            "Fixture covers top-down movement, object selector collision checks, and blocking wall behavior."),
        _API("part2_fixture_multi_room_transition",
            "Fixture covers room order transitions, restart/previous navigation, metadata, and persistent lifecycle "
            "callbacks."),
        _API("part2_fixture_draw_text_surface",
            "Fixture covers generated Draw event context, text drawing, and surface target assertions."),
        _API("part2_fixture_audio_playback",
            "Fixture covers imported sound playback handles, audio group routing, gain/pitch changes, and legacy "
            "aliases."),
        _API("part2_fixture_ds_collections_save_files",
            "Fixture covers DS lists/maps/grids with save-file, INI, included file, and JSON assertions."),
        _API("part2_fixture_async_http_bridge",
            "Fixture covers HTTP GET/POST/custom requests and async_load dispatch through generated handlers."),
        _API("part2_fixture_camera_view_behavior",
            "Fixture covers camera helper state, legacy view array synchronization, Camera2D transforms, and GUI "
            "sizing."),
        _API("part2_fixture_multiview_viewport_backend",
            "Fixture covers multi-view viewport rectangles, mouse-to-view coordinate conversion, view-surface "
            "state, and backend diagnostics."),
    ),
)

_GML_API_ENTRY_BY_NAME = {entry.name: entry for entry in _GML_API_ENTRIES}
_DIAGNOSTIC_STATUSES: frozenset[GMLAPISupportStatus] = frozenset(
    {"partial", "planned", "unsupported", "out_of_scope"}
)


def iter_gml_api_entries() -> Iterable[GMLAPIEntry]:
    return _GML_API_ENTRIES


def get_gml_api_entry(name: str) -> GMLAPIEntry | None:
    return _GML_API_ENTRY_BY_NAME.get(name)


def is_known_gml_api(name: str) -> bool:
    return name in _GML_API_ENTRY_BY_NAME


def diagnostic_for_unimplemented_gml_api(name: str) -> str | None:
    entry = get_gml_api_entry(name)
    if entry is None or entry.status not in _DIAGNOSTIC_STATUSES:
        return None
    return (
        f"GML API '{entry.name}' from {entry.category} is {entry.status}; "
        f"tracked by #{entry.issue_number}. {entry.notes}"
    )


def support_counts_by_section(
    entries: Iterable[tuple[str, GMLAPISupportStatus]],
    sections: Iterable[str] = (),
) -> dict[str, Counter[GMLAPISupportStatus]]:
    """Count API or manual support in declaration order, including empty sections."""
    counts: dict[str, Counter[GMLAPISupportStatus]] = {section: Counter() for section in sections}
    for section, status in entries:
        if section not in counts:
            counts[section] = Counter()
        counts[section][status] += 1
    return counts


def generate_gml_api_compatibility_report() -> tuple[GMLAPICategoryReport, ...]:
    totals = support_counts_by_section(
        ((entry.category, entry.status) for entry in _GML_API_ENTRIES), _CATEGORY_ISSUE_NUMBERS
    )
    return tuple(
        GMLAPICategoryReport(
            category=category,
            issue_number=_CATEGORY_ISSUE_NUMBERS[category],
            implemented=counts["implemented"],
            partial=counts["partial"],
            planned=counts["planned"],
            unsupported=counts["unsupported"],
            out_of_scope=counts["out_of_scope"],
        )
        for category, counts in totals.items()
    )


def category_issue_numbers() -> dict[str, int]:
    return dict(_CATEGORY_ISSUE_NUMBERS)


def godot_docs_root() -> str:
    return _GODOT_DOCS
