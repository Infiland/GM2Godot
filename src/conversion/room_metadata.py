"""Staged room metadata views preserving the consumer’s field-read policies."""

import os
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Self, overload

from src.conversion.json_values import JsonArray, JsonObject, JsonValue, json_objects, named_object_reference


def _json_object(value: JsonValue) -> JsonObject:
    return value if isinstance(value, dict) else {}


def room_object_at_get(value: JsonValue) -> JsonObject:
    """Narrow at the original get operation, retaining native wrong-kind failure."""
    if isinstance(value, dict):
        return value
    raise AttributeError(
        f"'{type(value).__name__}' object has no attribute 'get'",
        name="get",
        obj=value,
    )


def iter_room_field_values(value: JsonValue) -> Iterator[JsonValue]:
    """Preserve direct native iteration, including string characters/dict keys."""
    if isinstance(value, (str, dict, list)):
        yield from value
        return
    raise TypeError(f"'{type(value).__name__}' object is not iterable")


def room_object_items(value: JsonValue) -> list[JsonObject]:
    """Existing forgiving object-list projection, with fresh list/member identity."""
    return json_objects(value)


@dataclass(frozen=True)
class RoomIndexFields:
    room_settings: JsonValue
    physics_settings: JsonValue
    view_settings: JsonValue
    views: JsonValue
    layers: JsonValue
    instance_creation_order: JsonValue
    parent_room: JsonValue
    inherit_code: bool
    inherit_creation_order: bool
    inherit_layers: bool
    is_dnd: bool
    raw_data: JsonObject
    source_context: str = field(compare=False, repr=False)


def capture_room_creation_code_value(data: JsonObject) -> JsonValue:
    return data.get("creationCodeFile")


def capture_room_index_fields(
    data: JsonObject, *, source_context: str
) -> RoomIndexFields:
    """Called only after the owner's creationCodeFile diagnostic/callback."""
    return RoomIndexFields(
        room_settings=data.get("roomSettings") or {},
        physics_settings=data.get("physicsSettings") or {},
        view_settings=data.get("viewSettings") or {},
        views=data.get("views") or [],
        layers=data.get("layers") or [],
        instance_creation_order=data.get("instanceCreationOrder") or [],
        parent_room=data.get("parentRoom"),
        inherit_code=bool(data.get("inheritCode", False)),
        inherit_creation_order=bool(data.get("inheritCreationOrder", False)),
        inherit_layers=bool(data.get("inheritLayers", False)),
        is_dnd=bool(data.get("isDnd", False)),
        raw_data=data,
        source_context=source_context,
    )


@dataclass(frozen=True)
class RoomSummarySettings:
    raw_settings: JsonObject
    source_context: str = field(compare=False, repr=False)


@dataclass(frozen=True)
class RoomSummaryFields:
    width: int
    height: int
    persistent: bool
    inherit_layers: bool
    parent_room_name: str | None
    raw_data: JsonObject
    source_context: str = field(compare=False, repr=False)


def capture_room_summary_settings(
    data: JsonObject, *, source_context: str
) -> RoomSummarySettings:
    return RoomSummarySettings(_json_object(data.get("roomSettings")), source_context)


def _native_int(value: JsonValue) -> int:
    # Existing aggregate policy deliberately preserves bool/native int identity.
    return value if isinstance(value, int) else 0


def _native_optional_int(value: JsonValue) -> int | None:
    return value if isinstance(value, int) else None


def project_room_summary_fields(
    data: JsonObject,
    settings: RoomSummarySettings,
    *,
    source_context: str,
) -> RoomSummaryFields:
    """Called after preorder layer summary traversal; no converter coercion."""
    return RoomSummaryFields(
        width=_native_int(settings.raw_settings.get("Width")),
        height=_native_int(settings.raw_settings.get("Height")),
        persistent=bool(settings.raw_settings.get("persistent", False)),
        inherit_layers=bool(data.get("inheritLayers", False)),
        parent_room_name=named_object_reference(data.get("parentRoom")),
        raw_data=data,
        source_context=source_context,
    )


@dataclass(frozen=True)
class RoomLayerSummaryFields:
    name: str
    resource_type: str
    depth: int | None
    order: int
    raw_data: JsonObject
    source_context: str = field(compare=False, repr=False)


def room_strict_layer_resource_type(layer: JsonObject) -> str:
    resource_type = layer.get("resourceType")
    if isinstance(resource_type, str) and resource_type:
        return resource_type
    for key in layer:
        if key.startswith("$GMR"):
            return key[1:]
    return "UnknownLayer"


def _summary_layer_name(layer: JsonObject) -> str:
    first = layer.get("%Name")
    first_string = first if isinstance(first, str) else ""
    if first_string:
        return first_string
    second = layer.get("name")
    second_string = second if isinstance(second, str) else ""
    return second_string or "Layer"


def iter_room_layer_summary_fields(
    value: JsonValue, *, source_context: str
) -> Iterator[RoomLayerSummaryFields]:
    for index, layer in enumerate(json_objects(value)):
        yield RoomLayerSummaryFields(
            name=_summary_layer_name(layer),
            resource_type=room_strict_layer_resource_type(layer),
            depth=_native_optional_int(layer.get("depth")),
            order=index,
            raw_data=layer,
            source_context=source_context,
        )
        # This read follows the caller's construction of the yielded model.
        yield from iter_room_layer_summary_fields(
            layer.get("layers") or layer.get("children"),
            source_context=source_context,
        )


@dataclass(frozen=True)
class RoomLayerHeader:
    name: str
    resource_type: JsonValue
    raw_data: JsonObject
    source_context: str = field(compare=False, repr=False)


def capture_room_render_layer_name(layer: JsonObject) -> str:
    name = layer.get("%Name") or layer.get("name")
    return name if isinstance(name, str) and name else "Layer"


def capture_room_layer_header(
    layer: JsonObject, *, name: str, source_context: str
) -> RoomLayerHeader:
    """After owner name allocation; before warnings and variant-field reads."""
    resource_type = layer.get("resourceType")
    if not resource_type:
        resource_type = "UnknownLayer"
        for key in layer:
            if key.startswith("$GMR"):
                resource_type = key[1:]
                break
    return RoomLayerHeader(name, resource_type, layer, source_context)


@dataclass(frozen=True)
class RoomOptionalMetadataField:
    present: bool
    value: JsonValue


def capture_optional_room_metadata(
    data: JsonObject, key: str
) -> RoomOptionalMetadataField:
    if key not in data:
        return RoomOptionalMetadataField(False, None)
    return RoomOptionalMetadataField(True, data.get(key))


@dataclass(frozen=True)
class RoomSettingsFields:
    raw_value: JsonValue
    source_context: str = field(compare=False, repr=False)

    @property
    def width(self) -> JsonValue:
        return room_object_at_get(self.raw_value).get("Width", 1024)

    @property
    def height(self) -> JsonValue:
        return room_object_at_get(self.raw_value).get("Height", 768)

    @property
    def persistent(self) -> bool:
        return bool(room_object_at_get(self.raw_value).get("persistent", False))


@dataclass(frozen=True)
class RoomViewSettingsFields:
    raw_value: JsonValue
    source_context: str = field(compare=False, repr=False)

    @property
    def enable_views(self) -> bool:
        return bool(room_object_at_get(self.raw_value).get("enableViews", False))

    @property
    def inherit_views(self) -> bool:
        return bool(room_object_at_get(self.raw_value).get("inheritViewSettings", False))


@dataclass(frozen=True)
class _RoomRawFields:
    raw_data: JsonObject
    source_context: str = field(compare=False, repr=False)


class _RoomField(property):
    """A live, read-only JSON lookup. Defaults apply only when the key is absent."""

    def __init__(self, key: str, default: int | float | None = None) -> None:
        def read(room: _RoomRawFields) -> JsonValue:
            if default is None:
                return room.raw_data.get(key)
            return room.raw_data.get(key, default)

        super().__init__(read)

    @overload
    def __get__(self, instance: None, owner: type | None = None, /) -> Self: ...

    @overload
    def __get__(self, instance: object, owner: type | None = None, /) -> JsonValue: ...

    def __get__(self, instance: object, owner: type | None = None, /) -> JsonValue | Self:
        return super().__get__(instance, owner)


@dataclass(frozen=True)
class RoomLayerFields(_RoomRawFields):
    """Live named field reads, invoked only at their existing owner expressions."""

    @property
    def visible(self) -> bool:
        return bool(self.raw_data.get("visible", True))

    @property
    def instances(self) -> list[JsonObject]:
        return json_objects(self.raw_data.get("instances"))

    @property
    def assets(self) -> list[JsonObject]:
        return json_objects(self.raw_data.get("assets"))

    @property
    def child_values(self) -> JsonValue:
        return self.raw_data.get("layers") or self.raw_data.get("children")

    @property
    def tileset_reference(self) -> "RoomNamedReferenceFields":
        return RoomNamedReferenceFields(_json_object(self.raw_data.get("tilesetId")), self.source_context)

    @property
    def children(self) -> list[JsonObject]:
        return json_objects(self.raw_data.get("layers") or self.raw_data.get("children") or [])

    @property
    def sprite_name(self) -> str | None:
        name = _json_object(self.raw_data.get("spriteId")).get("name")
        return name if isinstance(name, str) else None

    @property
    def tileset_name(self) -> str | None:
        name = _json_object(self.raw_data.get("tilesetId")).get("name")
        return name if isinstance(name, str) else None

    @property
    def tile_data(self) -> "RoomTileDataFields":
        return RoomTileDataFields(_json_object(self.raw_data.get("tiles")), self.source_context)

    depth = _RoomField("depth", 0)
    x = _RoomField("x", 0)
    y = _RoomField("y", 0)
    hspeed = _RoomField("hspeed", 0)
    vspeed = _RoomField("vspeed", 0)
    hspeed_raw = _RoomField("hspeed")
    vspeed_raw = _RoomField("vspeed")
    grid_x = _RoomField("gridX")
    grid_y = _RoomField("gridY")

    @property
    def properties(self) -> JsonValue:
        return self.raw_data.get('properties', [])

    @property
    def effect_name(self) -> JsonValue:
        return self.raw_data.get("%Name") or self.raw_data.get("name")

    effect_type = _RoomField("effectType")
    colour = _RoomField("colour")
    background_colour = _RoomField("colour", 4278190080)
    sprite_colour = _RoomField("colour", 4294967295)

    @property
    def background_sprite_value(self) -> JsonValue:
        return _json_object(self.raw_data.get("spriteId")).get("name")

    @property
    def tileset_name_value(self) -> JsonValue:
        return _json_object(self.raw_data.get("tilesetId")).get("name")

    htiled = _RoomField("htiled")
    vtiled = _RoomField("vtiled")
    stretch = _RoomField("stretch")


@dataclass(frozen=True)
class RoomViewFields(_RoomRawFields):
    @property
    def visible(self) -> bool:
        return bool(self.raw_data.get("visible", False))

    @property
    def object_name(self) -> JsonValue:
        reference = _json_object(self.raw_data.get("objectId"))
        # Preserve the original condition-first and successful second get.
        # A virtual dictionary can change that second value; keep it honest.
        return reference.get("name") if isinstance(reference.get("name"), str) else None

    xview_value = _RoomField("xview", 0)
    yview_value = _RoomField("yview", 0)
    wview_value = _RoomField("wview", 0)
    hview_value = _RoomField("hview", 0)
    xport_value = _RoomField("xport", 0)
    yport_value = _RoomField("yport", 0)
    wport_value = _RoomField("wport", 0)
    hport_value = _RoomField("hport", 0)
    xview = _RoomField("xview")
    yview = _RoomField("yview")
    wview = _RoomField("wview")
    hview = _RoomField("hview")
    object_id = _RoomField("objectId")
    hborder = _RoomField("hborder")
    vborder = _RoomField("vborder")
    hspeed = _RoomField("hspeed")
    vspeed = _RoomField("vspeed")


@dataclass(frozen=True)
class RoomTransformFields(_RoomRawFields):
    modulate_colour = _RoomField("colour", 4294967295)
    x = _RoomField("x", 0)
    y = _RoomField("y", 0)
    rotation = _RoomField("rotation", 0)
    scale_x = _RoomField("scaleX", 1)
    scale_y = _RoomField("scaleY", 1)
    colour = _RoomField("colour")

    @property
    def properties(self) -> JsonValue:
        return self.raw_data.get('properties', [])


@dataclass(frozen=True)
class RoomInstanceFields(RoomTransformFields):
    @property
    def name(self) -> str:
        name = self.raw_data.get("%Name") or self.raw_data.get("name")
        return name if isinstance(name, str) and name else "Instance"

    @property
    def object_name(self) -> str | None:
        name = _json_object(self.raw_data.get("objectId")).get("name")
        return name if isinstance(name, str) else None

    @property
    def is_ignored(self) -> bool:
        return self.raw_data.get("ignore") is True

    @property
    def ignored(self) -> bool:
        return bool(self.raw_data.get("ignore", False))

    @property
    def has_creation_code(self) -> bool:
        return bool(self.raw_data.get("hasCreationCode", False))

    object_id = _RoomField("objectId")
    image_index = _RoomField("imageIndex")
    image_speed = _RoomField("imageSpeed")


@dataclass(frozen=True)
class RoomAssetFields(RoomTransformFields):
    @property
    def name(self) -> str:
        name = self.raw_data.get("%Name") or self.raw_data.get("name")
        if isinstance(name, str) and name:
            return name
        name = _json_object(self.raw_data.get("spriteId")).get("name")
        return name if isinstance(name, str) and name else "Asset"

    @property
    def resource_type(self) -> str:
        resource_type = self.raw_data.get("resourceType")
        if isinstance(resource_type, str) and resource_type:
            return resource_type
        for key in self.raw_data:
            if key.startswith("$GMR"):
                return key[1:]
        return "UnknownAsset"

    @property
    def is_ignored(self) -> bool:
        return self.raw_data.get("ignore") is True

    @property
    def sprite_name(self) -> str | None:
        name = _json_object(self.raw_data.get("spriteId")).get("name")
        return name if isinstance(name, str) else None

    @property
    def particle_system_id(self) -> JsonObject:
        return _json_object(
            self.raw_data.get("particleSystemId")
            if self.raw_data.get("particleSystemId") is not None
            else self.raw_data.get("particlesystemId")
        )

    @property
    def inherit_item_settings(self) -> bool:
        return bool(self.raw_data.get("inheritItemSettings", False))

    sprite_id = _RoomField("spriteId")
    head_position = _RoomField("headPosition")
    animation_speed = _RoomField("animationSpeed")
    animation_fps = _RoomField("animationFPS")
    animation_speed_type = _RoomField("animationSpeedType")
    inherited_item_id = _RoomField("inheritedItemId")


@dataclass(frozen=True)
class RoomTileDataFields(_RoomRawFields):
    @property
    def _data_key(self) -> str:
        # Rooms saved before GameMaker 2022.8 keep every cell, uncompressed,
        # under TileSerialiseData; later ones use TileCompressedData.
        if "TileCompressedData" not in self.raw_data and "TileSerialiseData" in self.raw_data:
            return "TileSerialiseData"
        return "TileCompressedData"

    @property
    def compressed_count(self) -> int:
        return room_value_length(self.raw_data.get(self._data_key) or [])

    @property
    def compressed_data(self) -> JsonArray:
        value = self.raw_data.get(self._data_key)
        return value if isinstance(value, list) else []

    width = _RoomField("SerialiseWidth", 0)
    height = _RoomField("SerialiseHeight", 0)

    @property
    def data_format(self) -> JsonValue:
        # TileSerialiseData is the uncompressed layout, format 0.
        default = 0 if self._data_key == "TileSerialiseData" else 1
        return self.raw_data.get('TileDataFormat', default)


def room_inherited_reference_name(value: JsonValue) -> str:
    if not isinstance(value, dict):
        return ""
    name = value.get("name")
    if isinstance(name, str) and name:
        return name
    path = value.get("path")
    if isinstance(path, str) and path:
        return os.path.splitext(os.path.basename(path))[0]
    return ""


def room_inherited_item_key(item: JsonObject) -> str:
    for key in ("inheritedItemId", "%Name", "name"):
        value = item.get(key)
        if isinstance(value, str) and value:
            return value
        if isinstance(value, dict):
            name = value.get("name")
            if isinstance(name, str) and name:
                return name
    return ""


def room_creation_order_name(entry: JsonObject) -> str | None:
    name = entry.get("%Name") or entry.get("name")
    return name if isinstance(name, str) and name else None


@dataclass(frozen=True)
class RoomPhysicsSettingsFields:
    raw_value: JsonValue
    source_context: str = field(compare=False, repr=False)

    @property
    def physics_world(self) -> bool:
        return bool(room_object_at_get(self.raw_value).get("PhysicsWorld", False))

    @property
    def gravity_x(self) -> JsonValue:
        return room_object_at_get(self.raw_value).get("PhysicsWorldGravityX", 0.0)

    @property
    def gravity_y(self) -> JsonValue:
        return room_object_at_get(self.raw_value).get("PhysicsWorldGravityY", 10.0)

    @property
    def pixels_to_meters(self) -> JsonValue:
        return room_object_at_get(self.raw_value).get("PhysicsWorldPixToMetres", 0.1)


@dataclass(frozen=True)
class RoomArchitectureLayerFields(_RoomRawFields):
    htiled = _RoomField("htiled", False)
    vtiled = _RoomField("vtiled", False)
    stretch = _RoomField("stretch", False)
    hspeed = _RoomField("hspeed")
    vspeed = _RoomField("vspeed")


def room_value_length(value: JsonValue) -> int:
    if isinstance(value, (str, dict, list)):
        return len(value)
    raise TypeError(f"object of type '{type(value).__name__}' has no len()")


@dataclass(frozen=True)
class RoomSceneRootFields(_RoomRawFields):
    volume = _RoomField("volume", 1.0)


@dataclass(frozen=True)
class RoomNamedReferenceFields(_RoomRawFields):
    name_value = _RoomField("name")


def room_item_name_value(item: JsonObject) -> JsonValue:
    return item.get("%Name") or item.get("name") or ""
