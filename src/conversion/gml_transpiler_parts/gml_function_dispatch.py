from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal, TypeAlias

from .constants import (
    ARRAY_RUNTIME_FUNCTIONS,
    ASSET_RUNTIME_FUNCTIONS,
    ASYNC_RUNTIME_FUNCTIONS,
    AUDIO_RUNTIME_FUNCTIONS,
    BUFFER_RUNTIME_FUNCTIONS,
    COLLISION_RUNTIME_FUNCTIONS,
    DATE_RUNTIME_FUNCTIONS,
    DRAW_RUNTIME_FUNCTIONS,
    DS_COLLECTIONS_FUNCTIONS,
    DS_GRID_FUNCTIONS,
    DS_MAP_RUNTIME_FUNCTIONS,
    FILE_RUNTIME_FUNCTIONS,
    FLEXPANEL_RUNTIME_FUNCTIONS,
    INPUT_RUNTIME_FUNCTIONS,
    INSTANCE_RUNTIME_FUNCTIONS,
    LAYER_RUNTIME_FUNCTIONS,
    MATH_RUNTIME_FUNCTIONS,
    MOTION_RUNTIME_FUNCTIONS,
    MP_GRID_RUNTIME_FUNCTIONS,
    NETWORK_RUNTIME_FUNCTIONS,
    OS_DEBUG_GC_RUNTIME_FUNCTIONS,
    PATH_RUNTIME_FUNCTIONS,
    PHYSICS_RUNTIME_FUNCTIONS,
    PLATFORM_SERVICE_RUNTIME_FUNCTIONS,
    ROOM_RUNTIME_FUNCTIONS,
    RUNTIME_FUNCTIONS,
    SEQUENCE_TIMELINE_RUNTIME_FUNCTIONS,
    STRING_RUNTIME_FUNCTIONS,
    STRUCT_RUNTIME_FUNCTIONS,
    TIME_RUNTIME_FUNCTIONS,
    VARIABLE_RUNTIME_FUNCTIONS,
)
from .gml_api_manifest import gamemaker_lts_manual_url, get_gml_api_entry
from .runtime_signatures import RUNTIME_ARITIES

GMLFunctionLoweringKind: TypeAlias = Literal[
    "keyboard_check",
    "method",
    "print",
    "runtime",
    "runtime_array_foreach",
    "runtime_array_sort",
    "runtime_audio_api",
    "runtime_append_self",
    "runtime_call_scope",
    "runtime_collision_api",
    "runtime_draw_api",
    "runtime_instance_api",
    "runtime_instance_keyword_first_arg",
    "runtime_layer_api",
    "runtime_motion_api",
    "runtime_method_call",
    "runtime_path_api",
    "runtime_path_asset_api",
    "runtime_platform_service_api",
    "runtime_prepend_self",
    "runtime_room_api",
    "runtime_sequence_api",
    "runtime_self_default",
    "runtime_time_api",
    "runtime_variadic_all",
    "runtime_variadic_1",
    "with_targets",
]


@dataclass(frozen=True)
class GMLFunctionDescriptor:
    name: str
    category: str
    min_args: int
    max_args: int | None
    lowering_kind: GMLFunctionLoweringKind
    lowering_target: str
    issue_number: int
    docs_url: str

    @property
    def issue_url(self) -> str:
        return f"https://github.com/Infiland/GM2Godot/issues/{self.issue_number}"

    def arity_description(self) -> str:
        if self.max_args is None:
            return f"at least {self.min_args}"
        if self.min_args == self.max_args:
            return str(self.min_args)
        return f"{self.min_args} to {self.max_args}"


_DEFAULT_CATEGORY = "Runtime Function Dispatch"
_DEFAULT_ISSUE_NUMBER = 483
_DEFAULT_DOCS_URL = gamemaker_lts_manual_url(
    "GameMaker_Language/GML_Reference/GML_Reference.htm"
)


def get_gml_function_descriptor(name: str) -> GMLFunctionDescriptor | None:
    return _GML_FUNCTION_DESCRIPTORS.get(name)


def iter_gml_function_descriptors() -> tuple[GMLFunctionDescriptor, ...]:
    return tuple(_GML_FUNCTION_DESCRIPTORS.values())


def validate_gml_function_arity(
    descriptor: GMLFunctionDescriptor,
    arg_count: int,
) -> str | None:
    if arg_count < descriptor.min_args:
        return _arity_error(descriptor, arg_count)
    if descriptor.max_args is not None and arg_count > descriptor.max_args:
        return _arity_error(descriptor, arg_count)
    return None


def _arity_error(descriptor: GMLFunctionDescriptor, arg_count: int) -> str:
    return (
        f"GML API '{descriptor.name}' expects {descriptor.arity_description()} "
        f"argument(s), got {arg_count}; tracked by #{descriptor.issue_number}."
    )


def _descriptor(
    name: str,
    min_args: int,
    max_args: int | None,
    lowering_kind: GMLFunctionLoweringKind,
    lowering_target: str,
) -> GMLFunctionDescriptor:
    manifest_entry = get_gml_api_entry(name)
    return GMLFunctionDescriptor(
        name=name,
        category=manifest_entry.category if manifest_entry is not None else _DEFAULT_CATEGORY,
        min_args=min_args,
        max_args=max_args,
        lowering_kind=lowering_kind,
        lowering_target=lowering_target,
        issue_number=(
            manifest_entry.issue_number if manifest_entry is not None else _DEFAULT_ISSUE_NUMBER
        ),
        docs_url=manifest_entry.docs_url if manifest_entry is not None else _DEFAULT_DOCS_URL,
    )


# Functions that deviate from their family's normal calling convention.
_LOWERING_OVERRIDES: dict[str, GMLFunctionLoweringKind] = {
    "struct_foreach": "runtime_call_scope",
    "method_call": "runtime_method_call",
    "method": "method",
    "script_execute": "runtime_variadic_1",
    "variable_instance_exists": "runtime_instance_keyword_first_arg",
    "variable_instance_get": "runtime_instance_keyword_first_arg",
    "variable_instance_set": "runtime_instance_keyword_first_arg",
    "variable_instance_get_names": "runtime_instance_keyword_first_arg",
    "variable_instance_names_count": "runtime_instance_keyword_first_arg",
    "array_push": "runtime_variadic_1",
    "array_sort": "runtime_array_sort",
    "array_find_index": "runtime_array_foreach",
    "array_foreach": "runtime_array_foreach",
    "array_filter": "runtime_call_scope",
    "array_map": "runtime_call_scope",
    "array_reduce": "runtime_call_scope",
    # string_join(delimiter, value1, ...) takes the values after the delimiter.
    "string_join": "runtime_variadic_1",
    "min": "runtime_variadic_all",
    "max": "runtime_variadic_all",
    "choose": "runtime_variadic_all",
    "physics_apply_force": "runtime_append_self",
    "physics_apply_impulse": "runtime_append_self",
    "physics_apply_local_force": "runtime_append_self",
    "physics_apply_local_impulse": "runtime_append_self",
    "physics_apply_angular_impulse": "runtime_append_self",
    "physics_apply_torque": "runtime_append_self",
    "physics_mass_properties": "runtime_append_self",
    "instance_create_layer": "runtime_append_self",
    "instance_create_depth": "runtime_append_self",
    "instance_destroy": "runtime_self_default",
    "instance_change": "runtime_append_self",
    # These helpers need the calling instance for the notme flag.
    "instance_deactivate_all": "runtime_prepend_self",
    "instance_deactivate_region": "runtime_prepend_self",
    "path_start": "runtime_path_api",
    "path_end": "runtime_path_api",
    "mp_grid_path": "runtime_path_asset_api",
    "gml_pragma": "runtime_variadic_all",
    "ds_list_add": "runtime_variadic_1",
    "ds_stack_push": "runtime_variadic_1",
    "ds_queue_enqueue": "runtime_variadic_1",
    "alarm_get": "runtime_time_api",
    "alarm_set": "runtime_time_api",
    "draw_self": "runtime_append_self",
}

_PLATFORM_SERVICE_HOOK_API_SERVICES: dict[str, str] = {
    **dict.fromkeys((
        "steam_activate_overlay", "steam_get_persona_name", "steam_set_achievement", "steam_get_achievement",
        "steam_user_owns_dlc", "steam_download_scores", "steam_upload_score", "steam_ugc_create_item",
        "steam_ugc_publish",
    ), "steam"),
    **dict.fromkeys((
        "iap_data", "iap_activate", "iap_status", "iap_enumerate_products", "iap_restore_all", "iap_acquire",
        "iap_consume", "iap_product_details", "iap_purchase_details", "mac_refresh_receipt_validation",
    ), "iap"),
    **dict.fromkeys((
        "clickable_exists", "clickable_add", "clickable_add_ext", "clickable_change", "clickable_change_ext",
        "clickable_set_style", "clickable_delete", "analytics_event", "analytics_event_ext",
        "http_get_request_crossorigin", "http_set_request_crossorigin",
    ), "web"),
    **dict.fromkeys((
        "uwp_suspend", "uwp_is_suspending", "uwp_is_constrained", "uwp_was_terminated", "uwp_was_closed_by_user",
        "uwp_show_help", "uwp_license_trial_version", "uwp_license_trial_user", "uwp_license_trial_time_remaining",
        "uwp_check_privilege", "xboxlive_get_user_count", "xboxlive_get_user", "xboxlive_get_activating_user",
        "xboxlive_user_is_guest", "xboxlive_user_is_active", "xboxlive_user_is_remote", "xboxlive_user_id_for_user",
        "xboxlive_sponsor_for_user", "xboxlive_set_rich_presence", "xboxlive_gamedisplayname_for_user",
        "xboxlive_user_for_pad", "xboxlive_pad_for_user", "xboxlive_pad_count_for_user",
        "xboxlive_agegroup_for_user", "xboxlive_gamerscore_for_user", "xboxlive_show_profile_card_for_user",
        "xboxlive_reputation_for_user", "xboxlive_sprite_add_from_gamerpicture",
        "xboxlive_generate_player_session_id", "xboxlive_set_savedata_user", "xboxlive_get_savedata_user",
        "xboxlive_get_file_error", "xboxlive_stats_setup", "xboxlive_stats_add_user", "xboxlive_stats_remove_user",
        "xboxlive_stats_flush_user", "xboxlive_stats_set_stat_real", "xboxlive_stats_set_stat_int",
        "xboxlive_stats_set_stat_string", "xboxlive_stats_delete_stat", "xboxlive_stats_get_stat_names",
        "xboxlive_stats_get_stat", "xboxlive_stats_get_leaderboard", "xboxlive_stats_get_social_leaderboard",
        "xboxlive_achievement_show_achievements", "xboxlive_achievement_load_friends",
        "xboxlive_achievement_load_leaderboard", "xboxlive_achievements_set_progress",
        "xboxlive_get_stats_for_user", "xboxlive_read_player_leaderboard", "xboxlive_fire_event",
        "xboxlive_matchmaking_start", "xboxlive_matchmaking_stop", "xboxlive_matchmaking_create",
        "xboxlive_matchmaking_find", "xboxlive_matchmaking_session_get_users", "xboxlive_matchmaking_join_session",
        "xboxlive_matchmaking_session_leave", "xboxlive_matchmaking_send_invites",
        "xboxlive_matchmaking_set_joinable_session", "xboxlive_matchmaking_join_invite",
    ), "xboxlive"),
}

_PLATFORM_SERVICE_HOOK_ARITY: dict[str, tuple[int, int | None]] = {
    "steam_set_achievement": (1, 1),
    "steam_get_achievement": (1, 1),
    "steam_upload_score": (2, 2),
    "steam_download_scores": (3, 3),
    "iap_activate": (0, 0),
    "iap_restore_all": (0, 0),
    "iap_acquire": (1, 2),
    "iap_consume": (1, 1),
    "xboxlive_achievements_set_progress": (3, 3),
    "xboxlive_stats_get_leaderboard": (1, None),
    "xboxlive_read_player_leaderboard": (4, 4),
    "xboxlive_matchmaking_create": (0, None),
}


def _build_function_descriptors() -> dict[str, GMLFunctionDescriptor]:
    descriptors: dict[str, GMLFunctionDescriptor] = {}

    def register(functions: Mapping[str, str], kind: GMLFunctionLoweringKind = "runtime") -> None:
        for name, target in functions.items():
            descriptors[name] = _descriptor(name, *RUNTIME_ARITIES[name], _LOWERING_OVERRIDES.get(name, kind), target)

    for name, target in RUNTIME_FUNCTIONS.items():
        if name != "with_targets":
            descriptors[name] = _descriptor(name, 1, 1, "runtime", target)
    register(STRUCT_RUNTIME_FUNCTIONS)
    register(VARIABLE_RUNTIME_FUNCTIONS)
    register(DS_MAP_RUNTIME_FUNCTIONS)
    register(ARRAY_RUNTIME_FUNCTIONS)
    register(STRING_RUNTIME_FUNCTIONS)
    register(MATH_RUNTIME_FUNCTIONS)
    register(FILE_RUNTIME_FUNCTIONS)
    register(BUFFER_RUNTIME_FUNCTIONS)
    register(ASYNC_RUNTIME_FUNCTIONS)
    register(NETWORK_RUNTIME_FUNCTIONS)
    register(PHYSICS_RUNTIME_FUNCTIONS)
    register(ASSET_RUNTIME_FUNCTIONS)
    register(INSTANCE_RUNTIME_FUNCTIONS, "runtime_instance_api")
    register(COLLISION_RUNTIME_FUNCTIONS, "runtime_collision_api")
    register(MOTION_RUNTIME_FUNCTIONS, "runtime_motion_api")
    register(PATH_RUNTIME_FUNCTIONS, "runtime_path_asset_api")
    register(MP_GRID_RUNTIME_FUNCTIONS)
    register(INPUT_RUNTIME_FUNCTIONS)
    register(AUDIO_RUNTIME_FUNCTIONS, "runtime_audio_api")
    register(ROOM_RUNTIME_FUNCTIONS, "runtime_room_api")
    register(LAYER_RUNTIME_FUNCTIONS, "runtime_layer_api")
    register(SEQUENCE_TIMELINE_RUNTIME_FUNCTIONS, "runtime_sequence_api")
    register(FLEXPANEL_RUNTIME_FUNCTIONS)
    register(OS_DEBUG_GC_RUNTIME_FUNCTIONS)
    register(PLATFORM_SERVICE_RUNTIME_FUNCTIONS)

    for name, service in _PLATFORM_SERVICE_HOOK_API_SERVICES.items():
        limits = _PLATFORM_SERVICE_HOOK_ARITY.get(name, (0, None))
        descriptors[name] = _descriptor(name, *limits, "runtime_platform_service_api", service)
    register(DS_COLLECTIONS_FUNCTIONS)
    register(DS_GRID_FUNCTIONS)
    register(TIME_RUNTIME_FUNCTIONS)
    register(DRAW_RUNTIME_FUNCTIONS, "runtime_draw_api")

    # Events run at once with the caller's self and other.
    descriptors["event_user"] = _descriptor("event_user", 1, 1, "runtime_call_scope", "gml_event_user")
    descriptors["event_perform"] = _descriptor("event_perform", 2, 2, "runtime_call_scope", "gml_event_perform")
    descriptors["with_targets"] = _descriptor("with_targets", 1, 1, "with_targets", RUNTIME_FUNCTIONS["with_targets"])
    descriptors["show_debug_message"] = _descriptor("show_debug_message", 1, None, "print", "gml_show_debug_message")

    # Argument counts of the date functions (manual, Date_And_Time).
    register(DATE_RUNTIME_FUNCTIONS)

    missing = RUNTIME_ARITIES.keys() - descriptors.keys()
    if missing:
        raise ValueError(f"Unregistered GML signatures: {sorted(missing)}")
    return descriptors


_GML_FUNCTION_DESCRIPTORS = _build_function_descriptors()
