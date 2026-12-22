"""Pure sound metadata capture with separate legacy consumer projections."""

from builtins import str as _python_string
from dataclasses import dataclass, field

from src.conversion.json_fields import (
    CapturedJsonField,
    JsonFieldError,
    JsonMissing,
    capture_field,
    required_object,
    required_string,
)
from src.conversion.json_values import (
    JsonObject,
    JsonValue,
    coerce_json_float as _python_float,
    coerce_json_int as _python_int,
    empty_json_object,
    json_float_or as _registry_float,
    json_int_or as _registry_int,
)


@dataclass(frozen=True)
class _AudioGroupConversionInputs:
    root: CapturedJsonField = field(default_factory=CapturedJsonField)
    name: CapturedJsonField = field(default_factory=CapturedJsonField)


@dataclass(frozen=True)
class _SoundConversionInputs:
    name: CapturedJsonField = field(default_factory=CapturedJsonField)
    sound_file: CapturedJsonField = field(default_factory=CapturedJsonField)
    volume: CapturedJsonField = field(default_factory=CapturedJsonField)
    sound_type: CapturedJsonField = field(default_factory=CapturedJsonField)
    bit_depth: CapturedJsonField = field(default_factory=CapturedJsonField)
    bit_rate: CapturedJsonField = field(default_factory=CapturedJsonField)
    sample_rate: CapturedJsonField = field(default_factory=CapturedJsonField)
    compression: CapturedJsonField = field(default_factory=CapturedJsonField)
    preload: CapturedJsonField = field(default_factory=CapturedJsonField)
    audio_group: _AudioGroupConversionInputs = field(default_factory=_AudioGroupConversionInputs)
    duration: CapturedJsonField = field(default_factory=CapturedJsonField)


@dataclass(frozen=True)
class GameMakerSoundMetadata:
    sound_file: str = ""
    audio_group: str = ""
    parent_path: str = ""
    source_name: str = ""
    raw_data: JsonObject = field(default_factory=empty_json_object)
    source_context: str = field(default="", repr=False, compare=False)
    _conversion_inputs: _SoundConversionInputs = field(
        default_factory=_SoundConversionInputs, repr=False, compare=False
    )

    @property
    def sound_file_value(self) -> JsonValue:
        """Return original soundFile provenance for owner validation, without coercion."""
        captured = self._conversion_inputs.sound_file
        return captured.value if captured.present else None

    def project_conversion_fields(self, *, sound_file: str) -> "SoundConversionFields":
        """Apply legacy conversions after the owner has validated soundFile."""
        inputs = self._conversion_inputs
        return SoundConversionFields(
            name=_python_string(inputs.name.required("name")),
            sound_file=sound_file,
            volume=_python_float(inputs.volume.value_or(1.0)),
            sound_type=_python_int(inputs.sound_type.value_or(0)),
            bit_depth=_python_int(inputs.bit_depth.value_or(16)),
            bit_rate=_python_int(inputs.bit_rate.value_or(128)),
            sample_rate=_python_int(inputs.sample_rate.value_or(44100)),
            compression=_python_int(inputs.compression.value_or(0)),
            preload=bool(inputs.preload.value_or(True)),
            audio_group=_python_string(_audio_group_name(inputs.audio_group)),
            duration=_python_float(inputs.duration.value_or(0.0)),
        )


@dataclass(frozen=True)
class SoundConversionFields:
    name: str
    sound_file: str
    volume: float
    sound_type: int
    bit_depth: int
    bit_rate: int
    sample_rate: int
    compression: int
    preload: bool
    audio_group: str
    duration: float


def _capture_audio_group(data: JsonObject) -> _AudioGroupConversionInputs:
    root = capture_field(data, "audioGroupId")
    name = capture_field(root.value, "name") if isinstance(root.value, dict) else CapturedJsonField()
    return _AudioGroupConversionInputs(root=root, name=name)


def _summary_string(value: CapturedJsonField, *, nonempty: bool = False) -> str:
    captured = value.value
    if isinstance(captured, str) and (captured or not nonempty):
        return captured
    return ""


def _parent_path(data: JsonObject, *, source_context: str) -> str:
    try:
        parent = required_object(data, "parent", source_path=source_context)
        return required_string(parent, "path", source_path=source_context, field_path=("parent",))
    except JsonFieldError:
        return ""


def parse_gamemaker_sound_metadata(data: JsonObject, *, source_context: str) -> GameMakerSoundMetadata:
    """Capture validated JSON without potentially failing converter coercions."""
    inputs = _SoundConversionInputs(
        name=capture_field(data, "name"),
        sound_file=capture_field(data, "soundFile"),
        volume=capture_field(data, "volume"),
        sound_type=capture_field(data, "type"),
        bit_depth=capture_field(data, "bitDepth"),
        bit_rate=capture_field(data, "bitRate"),
        sample_rate=capture_field(data, "sampleRate"),
        compression=capture_field(data, "compression"),
        preload=capture_field(data, "preload"),
        audio_group=_capture_audio_group(data),
        duration=capture_field(data, "duration"),
    )
    return GameMakerSoundMetadata(
        sound_file=_summary_string(inputs.sound_file),
        audio_group=_summary_string(inputs.audio_group.name, nonempty=True),
        parent_path=_parent_path(data, source_context=source_context),
        source_name=_summary_string(inputs.name, nonempty=True),
        raw_data=data,
        source_context=source_context,
        _conversion_inputs=inputs,
    )


def _audio_group_name(value: _AudioGroupConversionInputs) -> JsonValue:
    state = value.root.state
    if isinstance(state, JsonMissing):
        return "audiogroup_default"
    if not isinstance(state, dict):
        raise AttributeError(
            f"'{type(state).__name__}' object has no attribute 'get'", name="get", obj=state
        )
    return value.name.value_or("audiogroup_default")


def project_sound_conversion_fields(
    metadata: GameMakerSoundMetadata, *, sound_file: str
) -> SoundConversionFields:
    """Apply the original eleven positions to a captured record and validated soundFile."""
    return metadata.project_conversion_fields(sound_file=sound_file)


@dataclass(frozen=True)
class SoundRegistryMetadataFields:
    audio_group: str
    sound_file: str
    volume: float
    duration: float
    preload: bool
    compression: int
    sound_type: int
    raw_data: JsonObject


def capture_sound_registry_file(data: JsonObject) -> str | None:
    """Return only a nonempty string soundFile, without converter coercion."""
    sound_file = data.get("soundFile")
    return sound_file if isinstance(sound_file, str) and sound_file else None


def capture_sound_registry_audio_group(data: JsonObject) -> str:
    """Capture the live group when the owner is ready to consume it."""
    reference = data.get("audioGroupId")
    if not isinstance(reference, dict):
        return ""
    name = reference.get("name")
    return name if isinstance(name, str) else ""


def capture_sound_registry_metadata(data: JsonObject) -> SoundRegistryMetadataFields:
    """Project the registry's forgiving defaults in their original order."""
    audio_group = capture_sound_registry_audio_group(data)
    sound_file = data.get("soundFile")
    return SoundRegistryMetadataFields(
        audio_group=audio_group or "audiogroup_default",
        sound_file=sound_file if isinstance(sound_file, str) else "",
        volume=_registry_float(data.get("volume"), 1.0),
        duration=_registry_float(data.get("duration"), 0.0),
        preload=bool(data.get("preload", True)),
        compression=_registry_int(data.get("compression"), 0),
        sound_type=_registry_int(data.get("type"), 0),
        raw_data=data,
    )
