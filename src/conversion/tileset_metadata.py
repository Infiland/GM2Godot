"""Pure tileset metadata capture with separate legacy consumer projections."""

import posixpath
from dataclasses import dataclass, field

from src.conversion.json_fields import (
    CapturedJsonField,
    JsonFieldError,
    JsonMissing,
    capture_field,
    field_value,
    required_object,
    required_string,
)
from src.conversion.json_values import (
    JsonObject,
    JsonValue,
    coerce_json_int as _python_int,
    empty_json_object,
    layout_integer as _room_layout_integer,
)


@dataclass(frozen=True)
class _TilesetConversionInputs:
    tile_width: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_height: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_hsep: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_vsep: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_xoff: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_yoff: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_count: CapturedJsonField = field(default_factory=CapturedJsonField)
    out_columns: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_animation_frames: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_animation_speed: CapturedJsonField = field(default_factory=CapturedJsonField)
    brushes: CapturedJsonField = field(default_factory=CapturedJsonField)
    auto_tile_sets: CapturedJsonField = field(default_factory=CapturedJsonField)
    tile_set_collisions: CapturedJsonField = field(default_factory=CapturedJsonField)
    out_tile_hborder: CapturedJsonField = field(default_factory=CapturedJsonField)
    out_tile_vborder: CapturedJsonField = field(default_factory=CapturedJsonField)


@dataclass(frozen=True)
class GameMakerTilesetSpriteReference:
    raw_value: JsonValue = None
    path_present: bool = False
    path_value: JsonValue = None
    name_value: JsonValue = None
    source_context: str = field(default="", repr=False, compare=False)

    @property
    def is_object(self) -> bool:
        return isinstance(self.raw_value, dict)


def parse_gamemaker_tileset_sprite_reference(
    data: JsonObject, *, source_context: str
) -> GameMakerTilesetSpriteReference:
    """Capture only reference provenance before owner validation and callbacks."""
    value = field_value(data, "spriteId")
    raw = None if isinstance(value, JsonMissing) else value
    if not isinstance(raw, dict):
        return GameMakerTilesetSpriteReference(raw_value=raw, source_context=source_context)
    path = field_value(raw, "path")
    name = field_value(raw, "name")
    return GameMakerTilesetSpriteReference(
        raw_value=raw,
        path_present=not isinstance(path, JsonMissing),
        path_value=None if isinstance(path, JsonMissing) else path,
        name_value=None if isinstance(name, JsonMissing) else name,
        source_context=source_context,
    )


@dataclass(frozen=True)
class GameMakerTilesetMetadata:
    sprite_name: str | None = None
    tile_width: int = 0
    tile_height: int = 0
    parent_path: str = ""
    raw_data: JsonObject = field(default_factory=empty_json_object)
    source_context: str = field(default="", repr=False, compare=False)
    _conversion_inputs: _TilesetConversionInputs = field(
        default_factory=_TilesetConversionInputs, repr=False, compare=False
    )

    def project_conversion_fields(self) -> "TilesetConversionFields":
        """Apply the original fifteen conversions in their evaluation order."""
        inputs = self._conversion_inputs
        return TilesetConversionFields(
            tile_width=_python_int(inputs.tile_width.value_or(16)),
            tile_height=_python_int(inputs.tile_height.value_or(16)),
            tile_hsep=_python_int(inputs.tile_hsep.value_or(0)),
            tile_vsep=_python_int(inputs.tile_vsep.value_or(0)),
            tile_xoff=_python_int(inputs.tile_xoff.value_or(0)),
            tile_yoff=_python_int(inputs.tile_yoff.value_or(0)),
            tile_count=_python_int(inputs.tile_count.value_or(0)),
            out_columns=_python_int(inputs.out_columns.value_or(0)),
            tile_animation_frames=_json_object_list(inputs.tile_animation_frames.value_or(None)),
            tile_animation_speed=_animation_speed(inputs.tile_animation_speed.value_or(None)),
            brushes=_json_object_list(inputs.brushes.value_or(None)),
            auto_tile_sets=_json_object_list(inputs.auto_tile_sets.value_or(None)),
            tile_set_collisions=_json_object_list(inputs.tile_set_collisions.value_or(None)),
            out_tile_hborder=_python_int(inputs.out_tile_hborder.value_or(0)),
            out_tile_vborder=_python_int(inputs.out_tile_vborder.value_or(0)),
        )


@dataclass(frozen=True)
class TilesetConversionFields:
    tile_width: int
    tile_height: int
    tile_hsep: int
    tile_vsep: int
    tile_xoff: int
    tile_yoff: int
    tile_count: int
    out_columns: int
    tile_animation_frames: list[JsonObject]
    tile_animation_speed: float
    brushes: list[JsonObject]
    auto_tile_sets: list[JsonObject]
    tile_set_collisions: list[JsonObject]
    out_tile_hborder: int
    out_tile_vborder: int


def _summary_integer(value: CapturedJsonField) -> int:
    return value.value if isinstance(value.value, int) else 0


def _parent_path(data: JsonObject, *, source_context: str) -> str:
    try:
        parent = required_object(data, "parent", source_path=source_context)
        return required_string(parent, "path", source_path=source_context, field_path=("parent",))
    except JsonFieldError:
        return ""


def parse_gamemaker_tileset_metadata(
    data: JsonObject, *, source_context: str
) -> GameMakerTilesetMetadata:
    """Capture validated JSON after owner reference callbacks, without coercion."""
    inputs = _TilesetConversionInputs(
        tile_width=capture_field(data, "tileWidth"),
        tile_height=capture_field(data, "tileHeight"),
        tile_hsep=capture_field(data, "tilehsep"),
        tile_vsep=capture_field(data, "tilevsep"),
        tile_xoff=capture_field(data, "tilexoff"),
        tile_yoff=capture_field(data, "tileyoff"),
        tile_count=capture_field(data, "tile_count"),
        out_columns=capture_field(data, "out_columns"),
        tile_animation_frames=capture_field(data, "tileAnimationFrames"),
        tile_animation_speed=capture_field(data, "tileAnimationSpeed"),
        brushes=capture_field(data, "brushes"),
        auto_tile_sets=capture_field(data, "autoTileSets"),
        tile_set_collisions=capture_field(data, "tileSetCollisions"),
        out_tile_hborder=capture_field(data, "out_tilehborder"),
        out_tile_vborder=capture_field(data, "out_tilevborder"),
    )
    reference = parse_gamemaker_tileset_sprite_reference(data, source_context=source_context)
    name = reference.name_value
    return GameMakerTilesetMetadata(
        sprite_name=name if isinstance(name, str) and name else None,
        tile_width=_summary_integer(inputs.tile_width),
        tile_height=_summary_integer(inputs.tile_height),
        parent_path=_parent_path(data, source_context=source_context),
        raw_data=data,
        source_context=source_context,
        _conversion_inputs=inputs,
    )


def _animation_speed(value: JsonValue) -> float:
    if isinstance(value, bool):
        return float(int(value))
    if isinstance(value, (int, float)):
        return float(value)
    return 15.0


def _json_object_list(value: JsonValue) -> list[JsonObject]:
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def project_tileset_conversion_fields(metadata: GameMakerTilesetMetadata) -> TilesetConversionFields:
    """Request the pure ordered projection from the authoritative capture."""
    return metadata.project_conversion_fields()


def tileset_source_grid_count(image_size: int, offset: int, tile_size: int, separation: int) -> int:
    """Count the cells along one axis of a tileset's source sprite.

    GameMaker numbers a tileset's tiles by cell in the grid of the sprite the
    tileset is made from (tile 0, the always-empty tile, is its top-left
    cell), so the number of cells per row is a property of that sprite, not of
    the compiled texture page that out_columns describes. This is the rule
    Godot's TileSetAtlasSource.get_atlas_grid_size applies to the same image.
    """
    step = tile_size + separation
    if tile_size <= 0 or step <= 0 or image_size - offset < tile_size:
        return 0
    return 1 + (image_size - offset - tile_size) // step


def select_tileset_source_columns(data: JsonObject, sprite_width: int) -> int | None:
    """Cells per row of the tileset's source sprite, or None when it has none.

    Room tile layers number their tiles the way the tileset does, so this is
    the column count their atlas coordinates are made with.
    """
    columns = tileset_source_grid_count(
        sprite_width,
        _room_layout_integer(data.get("tilexoff", 0)),
        _room_layout_integer(data.get("tileWidth", 16)),
        _room_layout_integer(data.get("tilehsep", 0)),
    )
    return columns if columns > 0 else None


def tileset_sprite_name(data: JsonObject) -> str | None:
    """Name of the sprite a tileset is made from, taken from its path first."""
    reference = parse_gamemaker_tileset_sprite_reference(data, source_context="")
    if isinstance(reference.path_value, str) and reference.path_value:
        stem = posixpath.splitext(posixpath.basename(reference.path_value))[0]
        if stem:
            return stem
    name = reference.name_value
    return name if isinstance(name, str) and name else None
