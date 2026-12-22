"""Pure font metadata capture with separate legacy consumer projections."""

from builtins import str as _python_string
from dataclasses import dataclass, field

from src.conversion.json_fields import (
    CapturedJsonField,
    JsonFieldError,
    capture_field,
    required_object,
    required_string,
)
from src.conversion.json_values import (
    JsonObject,
    coerce_json_float as _python_float,
    coerce_json_int as _python_int,
    empty_json_object,
)


@dataclass(frozen=True)
class _FontConversionInputs:
    font_name: CapturedJsonField = field(default_factory=CapturedJsonField)
    name: CapturedJsonField = field(default_factory=CapturedJsonField)
    size: CapturedJsonField = field(default_factory=CapturedJsonField)
    bold: CapturedJsonField = field(default_factory=CapturedJsonField)
    italic: CapturedJsonField = field(default_factory=CapturedJsonField)
    anti_alias: CapturedJsonField = field(default_factory=CapturedJsonField)
    include_ttf: CapturedJsonField = field(default_factory=CapturedJsonField)
    ttf_name: CapturedJsonField = field(default_factory=CapturedJsonField)


@dataclass(frozen=True)
class GameMakerFontMetadata:
    font_name: str = ""
    size_number: int | float = 0.0
    bold: bool = False
    italic: bool = False
    include_ttf: bool = False
    parent_path: str = ""
    raw_data: JsonObject = field(default_factory=empty_json_object)
    source_context: str = field(default="", repr=False, compare=False)
    _conversion_inputs: _FontConversionInputs = field(
        default_factory=_FontConversionInputs, repr=False, compare=False
    )

    def project_conversion_fields(self) -> "FontConversionFields":
        """Apply the legacy conversions to this record's private capture."""
        inputs = self._conversion_inputs
        return FontConversionFields(
            font_name=_python_string(inputs.font_name.required("fontName")),
            name=_python_string(inputs.name.required("name")),
            size=_python_float(inputs.size.value_or(12.0)),
            bold=bool(inputs.bold.value_or(False)),
            italic=bool(inputs.italic.value_or(False)),
            anti_alias=_python_int(inputs.anti_alias.value_or(0)),
            include_ttf=bool(inputs.include_ttf.value_or(False)),
            ttf_name=_python_string(inputs.ttf_name.value_or("")),
        )


@dataclass(frozen=True)
class FontConversionFields:
    font_name: str
    name: str
    size: float
    bold: bool
    italic: bool
    anti_alias: int
    include_ttf: bool
    ttf_name: str


def _summary_string(data: JsonObject, *, source_context: str) -> str:
    try:
        return required_string(data, "fontName", source_path=source_context)
    except JsonFieldError:
        return ""


def _summary_number(value: CapturedJsonField) -> int | float:
    state = value.state
    return state if isinstance(state, (int, float)) else 0.0


def _summary_boolean(value: CapturedJsonField) -> bool:
    return bool(value.value) if value.present else False


def _parent_path(data: JsonObject, *, source_context: str) -> str:
    try:
        parent = required_object(data, "parent", source_path=source_context)
        return required_string(parent, "path", source_path=source_context, field_path=("parent",))
    except JsonFieldError:
        return ""


def parse_gamemaker_font_metadata(data: JsonObject, *, source_context: str) -> GameMakerFontMetadata:
    """Capture validated JSON without potentially failing converter coercions."""
    inputs = _FontConversionInputs(
        font_name=capture_field(data, "fontName"),
        name=capture_field(data, "name"),
        size=capture_field(data, "size"),
        bold=capture_field(data, "bold"),
        italic=capture_field(data, "italic"),
        anti_alias=capture_field(data, "AntiAlias"),
        include_ttf=capture_field(data, "includeTTF"),
        ttf_name=capture_field(data, "TTFName"),
    )
    return GameMakerFontMetadata(
        font_name=_summary_string(data, source_context=source_context),
        size_number=_summary_number(inputs.size),
        bold=_summary_boolean(inputs.bold),
        italic=_summary_boolean(inputs.italic),
        include_ttf=_summary_boolean(inputs.include_ttf),
        parent_path=_parent_path(data, source_context=source_context),
        raw_data=data,
        source_context=source_context,
        _conversion_inputs=inputs,
    )


def project_font_conversion_fields(metadata: GameMakerFontMetadata) -> FontConversionFields:
    """Apply the original eight conversions in their original evaluation order."""
    return metadata.project_conversion_fields()


@dataclass(frozen=True)
class FontRegistryBundleFields:
    ttf_name: str | None
    include_ttf: bool
    raw_data: JsonObject


def capture_font_registry_bundle_fields(data: JsonObject) -> FontRegistryBundleFields:
    """Read bundled-font planning inputs after the owner's live folder lookup."""
    ttf_name = data.get("TTFName")
    include_ttf = bool(data.get("includeTTF", False))
    return FontRegistryBundleFields(ttf_name if isinstance(ttf_name, str) else None, include_ttf, data)


def capture_font_registry_system_name(data: JsonObject) -> str | None:
    """Read the fallback name only after bundled-font resolution has failed."""
    font_name = data.get("fontName")
    return font_name if isinstance(font_name, str) and font_name else None
