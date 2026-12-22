from __future__ import annotations

from typing import Literal

AssetLoweringDomain = Literal[
    "audio",
    "draw",
    "layer",
    "path",
    "room",
    "script",
    "sequence_timeline",
]


def _first_argument(*names: str) -> dict[str, frozenset[int]]:
    return dict.fromkeys(names, frozenset({0}))


_DOMAIN_INDICES: dict[AssetLoweringDomain, dict[str, frozenset[int]]] = {
    "audio": {
        **_first_argument(
            "audio_play_sound", "audio_play_sound_at", "audio_stop_sound", "audio_pause_sound",
            "audio_resume_sound", "audio_is_playing", "audio_is_paused", "audio_sound_gain", "audio_sound_get_gain",
            "audio_sound_pitch", "audio_sound_get_pitch", "audio_sound_loop", "audio_sound_get_loop",
            "audio_sound_set_listener_mask", "audio_sound_get_listener_mask", "audio_sound_get_asset", "sound_play",
            "sound_loop", "sound_stop", "sound_pause", "sound_resume", "sound_isplaying", "sound_volume",
            "sound_pitch",
        ),
        "audio_play_sound_on": frozenset({1}),
        "audio_play_in_sync_group": frozenset({1}),
    },
    "draw": {
        **_first_argument(
            "draw_sprite", "draw_sprite_ext", "draw_sprite_part", "draw_sprite_part_ext", "draw_sprite_general",
            "draw_sprite_pos", "draw_sprite_tiled", "draw_sprite_tiled_ext", "draw_sprite_stretched",
            "draw_sprite_stretched_ext", "draw_tile", "draw_set_font", "sprite_get_texture", "sprite_get_uvs",
            "sprite_prefetch", "sprite_flush", "shader_set", "shader_get_name", "shader_is_compiled",
            "shader_get_uniform", "shader_get_sampler_index", "part_system_create",
        ),
        "texturegroup_set_mode": frozenset({2}),
        "part_system_create_layer": frozenset({2}),
        "part_type_sprite": frozenset({1}),
        "camera_create_view": frozenset({5}),
    },
    "layer": {"layer_tilemap_create": frozenset({3})},
    "path": {
        **_first_argument(
            "path_exists", "path_get_name", "path_get_length", "path_get_kind", "path_get_closed",
            "path_get_precision", "path_get_number", "path_get_point_x", "path_get_point_y", "path_get_point_speed",
            "path_get_x", "path_get_y", "path_get_speed", "path_delete", "path_duplicate", "path_add_point",
            "path_insert_point", "path_change_point", "path_delete_point", "path_clear_points", "path_set_kind",
            "path_set_closed", "path_set_precision", "path_shift", "path_rescale", "path_rotate", "path_reverse",
            "path_flip", "path_mirror", "path_start",
        ),
        "path_assign": frozenset({0, 1}),
        "path_append": frozenset({0, 1}),
        "mp_grid_path": frozenset({1}),
    },
    "room": _first_argument("room_goto", "room_exists", "room_get_name", "room_get_info"),
    "script": _first_argument("script_execute", "script_exists", "script_get_name", "script_get_callable"),
    "sequence_timeline": {
        **_first_argument(
            "timeline_exists", "timeline_get_name", "timeline_moment_clear", "timeline_clear", "timeline_size",
            "timeline_max_moment", "sequence_exists", "sequence_get", "sequence_destroy",
        ),
        "timeline_moment_add_script": frozenset({0, 2}),
        "layer_sequence_create": frozenset({3}),
    },
}


def asset_argument_indices(function_name: str, domain: AssetLoweringDomain) -> frozenset[int]:
    return _DOMAIN_INDICES[domain].get(function_name, frozenset())


def first_argument_is_script_asset(function_name: str) -> bool:
    return 0 in asset_argument_indices(function_name, "script")
