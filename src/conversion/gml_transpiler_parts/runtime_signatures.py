"""GameMaker runtime signatures, in the order exposed by the language tables.

An integer is an exact argument count. A pair is an inclusive range with
None for an unbounded maximum. Targets default to gml_<name>. Apart from
color/colour spelling pairs, aliases live with the public tables in constants.py.
"""
from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

type _Arity = int | tuple[int, int | None]

_SECTIONS: Final[dict[str, dict[str, _Arity]]] = {
    "lists": {
        "ds_exists": 2, "ds_list_create": 0, "ds_list_destroy": 1, "ds_list_clear": 1, "ds_list_empty": 1,
        "ds_list_size": 1, "ds_list_add": (2, None), "ds_list_set": 3, "ds_list_delete": 2, "ds_list_find_index": 2,
        "ds_list_find_value": 2, "ds_list_insert": 3, "ds_list_replace": 3, "ds_list_shuffle": 1, "ds_list_sort": 2,
        "ds_list_copy": 2, "ds_list_read": (2, 3), "ds_list_write": 1, "ds_list_mark_as_list": 2,
        "ds_list_mark_as_map": 2, "ds_list_is_list": 2,
        "ds_list_is_map": 2,
    },
    "stacks": {
        "ds_stack_create": 0, "ds_stack_destroy": 1, "ds_stack_clear": 1, "ds_stack_empty": 1,
        "ds_stack_size": 1, "ds_stack_push": (2, None), "ds_stack_pop": 1, "ds_stack_top": 1, "ds_stack_copy": 2,
        "ds_stack_read": 2, "ds_stack_write": 1,
    },
    "queues": {
        "ds_queue_create": 0, "ds_queue_destroy": 1, "ds_queue_clear": 1, "ds_queue_empty": 1, "ds_queue_size": 1,
        "ds_queue_enqueue": (2, None), "ds_queue_dequeue": 1, "ds_queue_head": 1, "ds_queue_tail": 1,
        "ds_queue_copy": 2, "ds_queue_read": 2, "ds_queue_write": 1,
    },
    "priorities": {
        "ds_priority_create": 0, "ds_priority_destroy": 1, "ds_priority_clear": 1, "ds_priority_empty": 1,
        "ds_priority_size": 1, "ds_priority_add": 3, "ds_priority_change_priority": 3, "ds_priority_delete_max": 1,
        "ds_priority_delete_min": 1, "ds_priority_delete_value": 2, "ds_priority_find_max": 1,
        "ds_priority_find_min": 1, "ds_priority_find_priority": 2, "ds_priority_copy": 2, "ds_priority_read": 2,
        "ds_priority_write": 1,
    },
    "structs": {
        "struct_exists": 2, "struct_get": 2, "struct_get_names": 1, "struct_names_count": 1, "struct_set": 3,
        "struct_remove": 2, "struct_foreach": 2,
    },
    "statics_and_types": {"static_get": 1, "static_set": 2, "is_instanceof": 2, "instanceof": 1},
    "struct_hashes": {
        "variable_get_hash": 1, "struct_get_from_hash": 2, "struct_set_from_hash": 3, "struct_exists_from_hash": 2,
        "struct_remove_from_hash": 2,
    },
    "methods": {"method_call": (1, 4), "method": 2},
    "scripts": {
        "script_execute": (1, None), "script_exists": 1, "script_get_name": 1, "script_get_callable": 1,
    },
    "references": {"global_function": 1, "argument_count": 0, "ref_create": (2, 3)},
    "variables": {
        "variable_clone": (1, 2), "variable_instance_exists": 2, "variable_instance_get": 2,
        "variable_instance_set": 3, "variable_instance_get_names": 1, "variable_instance_names_count": 1,
        "variable_global_exists": 1, "variable_global_get": 1, "variable_global_set": 2,
        "variable_struct_exists": 2, "variable_struct_get": 2, "variable_struct_set": 3,
        "variable_struct_remove": 2, "variable_struct_get_names": 1, "variable_struct_names_count": 1,
    },
    "maps": {
        "ds_map_create": 0, "ds_map_destroy": 1, "ds_map_clear": 1, "ds_map_empty": 1, "ds_map_size": 1,
        "ds_map_add": 3, "ds_map_set": 3, "ds_map_replace": 3, "ds_map_delete": 2, "ds_map_exists": 2,
    },
    "map_queries": {
        "ds_map_find_value": 2, "ds_map_find_first": 1, "ds_map_find_last": 1, "ds_map_find_next": 2,
        "ds_map_find_previous": 2, "ds_map_keys": 1, "ds_map_values": 1,
    },
    "map_io_and_nesting": {
        "ds_map_copy": 2,
        "ds_map_merge": 2,
        "ds_map_read": (2, 3),
        "ds_map_write": 1, "ds_map_add_list": 3, "ds_map_add_map": 3, "ds_map_replace_list": 3,
        "ds_map_replace_map": 3, "ds_map_is_list": 2, "ds_map_is_map": 2,
    },
    "arrays": {
        "array_equals": 2, "array_push": (2, None), "array_set": 3, "array_push_back": 2, "array_create": (1, 2),
        "array_length_1d": 1, "array_length": 1, "array_resize": 2, "array_pop": 1, "array_insert": 3,
        "array_delete": 3, "array_sort": 2, "array_shuffle": 1, "array_copy": 5, "array_concat": 2,
    },
    "array_search": {"array_contains": (2, 4), "array_get_index": (2, 4), "array_find_index": (2, 4)},
    "array_callbacks": {"array_foreach": (2, 4), "array_filter": 2, "array_map": 2, "array_reduce": (2, 3)},
    "strings": {
        "string_length": 1, "string_byte_length": 1, "string_char_at": 2, "string_ord_at": 2, "string_copy": 3,
        "string_pos": 2, "string_count": 2, "string_replace": 3, "string_replace_all": 3,
        "string_hash_to_newline": 1, "string_delete": 3, "string_insert": 3, "string_lower": 1, "string_upper": 1,
        "string_trim": 1, "string_repeat": 2, "string_digits": 1, "string_letters": 1, "string_lettersdigits": 1,
        "string_split": 2, "string_join": (1, None), "string_format": 3,
    },
    "characters": {"chr": 1, "ord": 1, "ansi_char": 1},
    "math": {
        "abs": 1, "sign": 1, "floor": 1, "ceil": 1, "round": 1, "frac": 1, "sqr": 1, "power": 2, "exp": 1, "ln": 1,
        "log2": 1, "log10": 1, "clamp": 3, "lerp": 3, "min": (1, None), "max": (1, None),
    },
    "trigonometry": {
        "sin": 1, "cos": 1, "tan": 1, "arcsin": 1, "arccos": 1, "arctan": 1, "arctan2": 2, "dsin": 1, "dcos": 1,
        "dtan": 1, "darcsin": 1, "darccos": 1, "darctan": 1, "darctan2": 2, "degtorad": 1, "radtodeg": 1,
    },
    "precision": {"math_set_epsilon": 1, "math_get_epsilon": 0},
    "geometry": {
        "point_distance": 4, "point_in_rectangle": 6, "point_direction": 4, "lengthdir_x": 2, "lengthdir_y": 2,
        "matrix_build_lookat": 9, "matrix_build_projection_ortho": 4,
    },
    "colors": {
        "make_color_rgb": 3, "make_colour_rgb": 3, "make_color_hsv": 3, "make_colour_hsv": 3, "merge_color": 3,
        "merge_colour": 3, "color_get_red": 1, "colour_get_red": 1, "color_get_green": 1, "colour_get_green": 1,
        "color_get_blue": 1, "colour_get_blue": 1, "color_get_hue": 1, "colour_get_hue": 1,
        "color_get_saturation": 1, "colour_get_saturation": 1, "color_get_value": 1, "colour_get_value": 1,
    },
    "vectors": {
        "angle_difference": 2, "dot_product": 4, "dot_product_3d": 6, "dot_product_normalised": 4,
        "dot_product_3d_normalised": 6,
    },
    "random": {
        "random": 1, "irandom": 1, "random_range": 2, "irandom_range": 2, "choose": (1, None), "randomize": 0,
        "randomise": 0, "random_set_seed": 1, "random_get_seed": 0,
    },
    "filesystem": {
        "file_exists": 1, "file_delete": 1, "directory_exists": 1, "directory_create": 1, "directory_destroy": 1,
    },
    "text_files": {
        "file_text_open_read": 1, "file_text_open_write": 1, "file_text_open_append": 1, "file_text_close": 1,
        "file_text_eof": 1, "file_text_read_string": 1, "file_text_readln": 1, "file_text_read_real": 1,
        "file_text_write_string": 2, "file_text_write_real": 2, "file_text_writeln": 1,
    },
    "binary_files": {
        "file_bin_open": 2, "file_bin_rewrite": 1, "file_bin_close": 1, "file_bin_size": 1, "file_bin_position": 1,
        "file_bin_seek": 2, "file_bin_read_byte": 1, "file_bin_write_byte": 2,
    },
    "filenames": {
        "filename_name": 1, "filename_ext": 1, "filename_dir": 1, "filename_path": 1, "filename_change_ext": 2,
    },
    "ini": {
        "ini_open": 1, "ini_open_from_string": 1, "ini_close": 0, "ini_read_string": 3, "ini_read_real": 3,
        "ini_write_string": 3, "ini_write_real": 3, "ini_section_exists": 1, "ini_key_exists": 2,
        "ini_key_delete": 2, "ini_section_delete": 1,
    },
    "json": {"json_encode": 1, "json_decode": 1, "json_stringify": 1, "json_parse": 1},
    "buffers": {
        "buffer_create": 3, "buffer_delete": 1, "buffer_exists": 1, "buffer_tell": 1, "buffer_seek": 3,
        "buffer_get_size": 1, "buffer_get_used_size": 1, "buffer_resize": 2, "buffer_sizeof": 1, "buffer_write": 3,
        "buffer_read": 2, "buffer_peek": 3, "buffer_poke": 4, "buffer_fill": 5, "buffer_copy": 5,
    },
    "buffer_files": {
        "buffer_save": 2, "buffer_load": 1, "buffer_save_ext": 4, "buffer_load_ext": 3, "buffer_save_async": (2, 4),
        "buffer_load_async": 1,
    },
    "buffer_encoding": {
        "buffer_compress": 3,
        "buffer_decompress": 1,
        "buffer_base64_encode": 3, "buffer_base64_decode": 1, "buffer_md5": 3, "buffer_sha1": 3, "buffer_sha256": 3,
        "buffer_crc32": 3,
    },
    "http": {"http_get": 1, "http_post_string": 2, "http_request": 4},
    "network_connections": {
        "network_create_socket": 1, "network_create_socket_ext": 2, "network_create_server": (2, 3),
        "network_create_server_raw": (2, 3), "network_connect": 3, "network_connect_async": 3,
        "network_connect_raw": 3, "network_connect_raw_async": 3,
    },
    "network_io": {
        "network_send_raw": 3, "network_send_packet": 3, "network_send_udp": 5, "network_send_udp_raw": 5,
        "network_send_broadcast": 4, "network_destroy": 1,
    },
    "physics_world": {
        "physics_world_create": (0, 1), "physics_world_gravity": 2, "physics_world_gravity_get": 0,
        "physics_world_update_speed": 1, "physics_pause_enable": 1,
    },
    "fixtures": {
        "physics_fixture_create": 0, "physics_fixture_delete": 1, "physics_fixture_set_box_shape": 3,
        "physics_fixture_set_circle_shape": 2, "physics_fixture_set_density": 2, "physics_fixture_set_friction": 2,
        "physics_fixture_set_restitution": 2, "physics_fixture_set_linear_damping": 2,
        "physics_fixture_set_angular_damping": 2, "physics_fixture_set_sensor": 2, "physics_fixture_bind": 2,
    },
    "forces": {
        "physics_apply_force": 4, "physics_apply_impulse": 4, "physics_apply_local_force": 4,
        "physics_apply_local_impulse": 4, "physics_apply_angular_impulse": 1, "physics_apply_torque": 1,
    },
    "joints_and_mass": {
        "physics_joint_distance_create": 7, "physics_joint_revolute_create": 11, "physics_joint_delete": 1,
        "physics_joint_get_value": 2, "physics_joint_set_value": 3, "physics_joint_enable_motor": 2,
        "physics_mass_properties": 4,
    },
    "assets": {
        "asset_get_index": 1, "asset_get_type": 1, "asset_get_ids": (0, 1), "asset_get_type_name": 1,
        "asset_get_index_from_id": 1, "asset_has_any_tag": 2,
    },
    "asset_names": {"sprite_get_name": 1, "sprite_exists": 1, "object_get_name": 1},
    "instances": {
        "instance_create_layer": (4, 5), "instance_create_depth": (4, 5), "instance_destroy": (0, 2),
        "instance_exists": 1, "instance_find": 2, "instance_number": 1, "instance_nearest": 3,
        "instance_furthest": 3, "instance_id_get": 1, "instance_change": 2,
    },
    "activation": {
        "instance_deactivate_all": (1, 2), "instance_deactivate_object": (1, 2),
        "instance_deactivate_region": (6, 7), "instance_deactivate_layer": 1, "instance_activate_all": (0, 1),
        "instance_activate_object": (1, 2), "instance_activate_region": (5, 6), "instance_activate_layer": 1,
    },
    "instance_tests": {
        "distance_to_object": 1, "place_meeting": 3, "position_meeting": 3, "instance_place": 3,
        "instance_position": 3,
    },
    "collisions": {
        "collision_point": (3, 5), "collision_rectangle": (5, 7), "collision_line": (5, 7),
        "collision_circle": (4, 6), "collision_point_list": 7, "collision_rectangle_list": 9,
        "collision_line_list": 9, "collision_circle_list": 8, "collision_ellipse": (5, 7),
        "collision_ellipse_list": 9,
    },
    "position_tests": {
        "distance_to_point": 2, "instance_place_list": 5, "instance_position_list": 5, "place_empty": (2, 3),
        "place_free": 2, "position_empty": 2,
    },
    "motion": {
        "motion_set": 2, "motion_add": 2, "move_towards_point": 3, "move_contact_solid": 2, "move_contact_all": 2,
        "move_outside_solid": 2, "move_outside_all": 2, "move_bounce_solid": 1, "move_bounce_all": 1,
        "move_random": 2, "move_snap": 2, "move_wrap": 3, "place_snapped": 2, "move_and_collide": (3, 8),
    },
    "motion_planning": {
        "mp_linear_step": 4, "mp_linear_step_object": 4, "mp_potential_step": 4, "mp_potential_step_object": 4,
        "mp_potential_settings": 4,
    },
    "path_following": {"path_start": 4, "path_end": 0},
    "path_queries": {
        "path_exists": 1, "path_get_name": 1, "path_get_length": 1, "path_get_kind": 1, "path_get_closed": 1,
        "path_get_precision": 1, "path_get_number": 1, "path_get_point_x": 2, "path_get_point_y": 2,
        "path_get_point_speed": 2, "path_get_x": 2, "path_get_y": 2, "path_get_speed": 2,
    },
    "path_editing": {
        "path_add": 0, "path_delete": 1, "path_duplicate": 1, "path_assign": 2, "path_append": 2,
        "path_add_point": 4, "path_insert_point": 5, "path_change_point": 5, "path_delete_point": 2,
        "path_clear_points": 1, "path_set_kind": 2, "path_set_closed": 2, "path_set_precision": 2,
    },
    "path_transforms": {
        "path_shift": 3, "path_rescale": 3, "path_rotate": 2, "path_reverse": 1, "path_flip": 1, "path_mirror": 1,
    },
    "grid_lifecycle": {"mp_grid_create": 6, "mp_grid_destroy": 1, "mp_grid_clear_all": 1},
    "grid_navigation": {
        "mp_grid_add_cell": 3, "mp_grid_clear_cell": 3, "mp_grid_add_rectangle": 5, "mp_grid_path": 7,
        "mp_grid_add_instances": 3,
    },
    "keyboard": {
        "keyboard_check": 1, "keyboard_check_pressed": 1, "keyboard_check_released": 1, "keyboard_clear": 1,
        "keyboard_key_press": 1, "keyboard_key_release": 1,
    },
    "mouse_and_io": {
        "mouse_check_button": 1, "mouse_check_button_pressed": 1, "mouse_check_button_released": 1,
        "mouse_clear": 1, "io_clear": 0,
    },
    "device_input": {
        "display_mouse_get_x": 0, "display_mouse_get_y": 0, "display_mouse_set": 2, "device_mouse_x": 1,
        "device_mouse_y": 1, "device_mouse_raw_x": 1, "device_mouse_raw_y": 1, "device_mouse_x_to_gui": 1,
        "device_mouse_y_to_gui": 1, "device_mouse_check_button": 2, "device_mouse_check_button_pressed": 2,
        "device_mouse_check_button_released": 2, "mouse_wheel_up": 0, "mouse_wheel_down": 0,
    },
    "gamepad": {
        "gamepad_is_connected": 1, "gamepad_button_check": 2, "gamepad_button_check_pressed": 2,
        "gamepad_button_check_released": 2, "gamepad_axis_value": 2, "gamepad_set_axis_deadzone": 2,
        "gamepad_get_axis_deadzone": 1, "gamepad_set_vibration": 3, "gamepad_set_color": 2,
    },
    "audio_playback": {
        "audio_play_sound": (3, 7), "audio_play_sound_at": (9, 13), "audio_play_sound_on": (4, 8),
        "audio_stop_sound": 1, "audio_stop_all": 0, "audio_pause_sound": 1, "audio_pause_all": 0,
        "audio_resume_sound": 1, "audio_resume_all": 0, "audio_is_playing": 1, "audio_is_paused": 1,
        "audio_sound_gain": (2, 3), "audio_sound_get_gain": 1, "audio_sound_pitch": 2, "audio_sound_get_pitch": 1,
        "audio_sound_loop": 2, "audio_sound_get_loop": 1, "audio_sound_set_listener_mask": 2,
        "audio_sound_get_listener_mask": 1, "audio_sound_get_asset": 1, "audio_channel_num": 1,
        "audio_master_gain": 1, "audio_set_master_gain": 2, "audio_get_master_gain": 1, "audio_throw_on_error": 1,
    },
    "emitters": {
        "audio_emitter_create": 0, "audio_emitter_exists": 1, "audio_emitter_free": 1, "audio_emitter_position": 4,
        "audio_emitter_velocity": 4, "audio_emitter_falloff": 4, "audio_emitter_gain": (2, 3),
        "audio_emitter_get_gain": 1, "audio_emitter_pitch": 2, "audio_emitter_get_pitch": 1,
        "audio_emitter_set_listener_mask": 2, "audio_emitter_get_listener_mask": 1, "audio_emitter_get_x": 1,
        "audio_emitter_get_y": 1, "audio_emitter_get_z": 1,
    },
    "listeners": {
        "audio_listener_position": 3, "audio_listener_velocity": 3, "audio_listener_orientation": 6,
        "audio_listener_set_position": 4, "audio_listener_set_velocity": 4, "audio_listener_set_orientation": 7,
        "audio_get_listener_count": 0, "audio_get_listener_info": 1, "audio_get_listener_mask": 0,
        "audio_set_listener_mask": 1,
    },
    "recording_and_streams": {
        "audio_create_play_queue": 3, "audio_queue_sound": 4, "audio_free_play_queue": 1,
        "audio_get_recorder_count": 0, "audio_get_recorder_info": 1, "audio_start_recording": 1,
        "audio_stop_recording": 1, "audio_create_stream": 1, "audio_destroy_stream": 1,
    },
    "sync_groups": {
        "audio_create_sync_group": 1, "audio_play_in_sync_group": 2, "audio_start_sync_group": 1,
        "audio_stop_sync_group": 1, "audio_pause_sync_group": 1, "audio_resume_sync_group": 1,
        "audio_sync_group_is_playing": 1, "audio_sync_group_get_track_pos": 1, "audio_destroy_sync_group": 1,
    },
    "audio_groups": {
        "audio_group_load": 1, "audio_group_unload": 1, "audio_group_is_loaded": 1, "audio_group_load_progress": 1,
        "audio_group_name": 1, "audio_group_stop_all": 1, "audio_group_set_gain": (2, 3), "audio_group_get_gain": 1,
    },
    "legacy_sound": {
        "sound_play": 1, "sound_loop": 1, "sound_stop": 1, "sound_pause": 1, "sound_resume": 1,
        "sound_isplaying": 1, "sound_volume": 2, "sound_pitch": 2, "sound_global_volume": 1,
    },
    "room_navigation": {"room_goto": 1, "room_goto_next": 0, "room_goto_previous": 0, "room_restart": 0},
    "game_control": {"game_set_speed": 2, "game_get_speed": 1, "game_restart": 0, "game_end": 0},
    "room_properties": {
        "room_exists": 1, "room_get_name": 1, "room_get_info": 1, "room_set_width": 2, "room_set_height": 2,
    },
    "layers": {
        "layer_exists": 1, "layer_get_id": 1, "layer_get_id_at_depth": 1, "layer_get_name": 1, "layer_get_all": 0,
        "layer_get_depth": 1, "layer_force_draw_depth": 2, "layer_is_draw_depth_forced": 0,
        "layer_get_forced_depth": 0, "layer_get_x": 1, "layer_get_y": 1, "layer_get_hspeed": 1,
        "layer_get_vspeed": 1, "layer_depth": 2, "layer_x": 2, "layer_y": 2, "layer_hspeed": 2, "layer_vspeed": 2,
        "layer_create": (1, 2), "layer_destroy": 1,
    },
    "layer_contents": {
        "layer_add_instance": 2, "layer_get_all_elements": 1, "layer_element_move": 2, "layer_get_element_type": 1,
        "layer_set_visible": 2, "layer_get_visible": 1, "layer_background_get_id": 1, "layer_background_alpha": 2,
        "layer_background_blend": 2,
    },
    "tilemaps": {
        "layer_tilemap_get_id": 1, "layer_tilemap_create": 6,
        "tilemap_set": 4, "tilemap_get": 3, "tilemap_get_width": 1, "tilemap_get_height": 1,
    },
    "timelines": {
        "timeline_exists": 1, "timeline_get_name": 1, "timeline_moment_add_script": 3, "timeline_moment_clear": 2,
        "timeline_clear": 1, "timeline_size": 1, "timeline_max_moment": 1, "timeline_step": (0, 1),
    },
    "sequences": {"sequence_exists": 1, "sequence_get": 1, "sequence_create": 0, "sequence_destroy": 1},
    "layer_sequences": {
        "layer_sequence_create": 4, "layer_sequence_destroy": 1, "layer_sequence_get_instance": 1,
        "layer_sequence_headpos": 2, "layer_sequence_get_headpos": 1, "layer_sequence_speedscale": 2,
        "layer_sequence_get_speedscale": 1, "layer_sequence_headdir": 2, "layer_sequence_get_headdir": 1,
        "layer_sequence_pause": 1, "layer_sequence_play": 1, "layer_sequence_is_paused": 1,
        "layer_sequence_is_finished": 1, "layer_sequence_step": (1, 2),
    },
    "flexpanel_nodes": {
        "flexpanel_create_node": (0, 1), "flexpanel_delete_node": 1, "flexpanel_node_insert_child": 3,
        "flexpanel_node_remove_child": 2, "flexpanel_node_remove_all_children": 1, "flexpanel_calculate_layout": 4,
        "flexpanel_node_set_name": 2, "flexpanel_node_layout_get_position": (1, 2),
        "flexpanel_node_get_num_children": 1, "flexpanel_node_get_child": 2, "flexpanel_node_get_child_hash": 2,
        "flexpanel_node_get_parent": 1, "flexpanel_node_get_name": 1, "flexpanel_node_get_data": 1,
        "flexpanel_node_get_struct": 1, "flexpanel_node_set_measure_function": 2,
        "flexpanel_node_get_measure_function": 1,
    },
    "flexpanel_setters": {
        "flexpanel_node_style_set_width": 3, "flexpanel_node_style_set_height": 3,
        "flexpanel_node_style_set_min_width": 3, "flexpanel_node_style_set_max_width": 3,
        "flexpanel_node_style_set_min_height": 3, "flexpanel_node_style_set_max_height": 3,
        "flexpanel_node_style_set_aspect_ratio": 2, "flexpanel_node_style_set_position": 4,
        "flexpanel_node_style_set_position_type": 2, "flexpanel_node_style_set_margin": (3, 4),
        "flexpanel_node_style_set_padding": (3, 4), "flexpanel_node_style_set_border": 3,
        "flexpanel_node_style_set_gap": 3, "flexpanel_node_style_set_direction": 2,
        "flexpanel_node_style_set_flex_direction": 2, "flexpanel_node_style_set_flex_wrap": 2,
        "flexpanel_node_style_set_flex_basis": 3, "flexpanel_node_style_set_flex_grow": 2,
        "flexpanel_node_style_set_flex_shrink": 2, "flexpanel_node_style_set_flex": 2,
        "flexpanel_node_style_set_justify_content": 2, "flexpanel_node_style_set_align_items": 2,
        "flexpanel_node_style_set_align_self": 2, "flexpanel_node_style_set_align_content": 2,
        "flexpanel_node_style_set_display": 2,
    },
    "flexpanel_getters": {
        "flexpanel_node_style_get_width": 1, "flexpanel_node_style_get_height": 1,
        "flexpanel_node_style_get_min_width": 1, "flexpanel_node_style_get_max_width": 1,
        "flexpanel_node_style_get_min_height": 1, "flexpanel_node_style_get_max_height": 1,
        "flexpanel_node_style_get_aspect_ratio": 1, "flexpanel_node_style_get_position": 2,
        "flexpanel_node_style_get_position_type": 1, "flexpanel_node_style_get_margin": 2,
        "flexpanel_node_style_get_padding": 2, "flexpanel_node_style_get_border": 2,
        "flexpanel_node_style_get_gap": 2, "flexpanel_node_style_get_direction": 1,
        "flexpanel_node_style_get_flex_direction": 1, "flexpanel_node_style_get_flex_wrap": 1,
        "flexpanel_node_style_get_flex_basis": 1, "flexpanel_node_style_get_flex_grow": 1,
        "flexpanel_node_style_get_flex_shrink": 1, "flexpanel_node_style_get_flex": 1,
        "flexpanel_node_style_get_justify_content": 1, "flexpanel_node_style_get_align_items": 1,
        "flexpanel_node_style_get_align_self": 1, "flexpanel_node_style_get_align_content": 1,
        "flexpanel_node_style_get_display": 1,
    },
    "os": {
        "os_is_paused": 0, "os_is_network_connected": (0, 1), "os_get_config": 0, "os_get_language": 0,
        "os_get_region": 0, "os_get_info": 0, "parameter_count": 0, "parameter_string": 1,
        "environment_get_variable": 1, "clipboard_has_text": 0, "clipboard_get_text": 0, "clipboard_set_text": 1,
    },
    "debugging": {
        "debug_get_callstack": (0, 1), "exception_unhandled_handler": 1, "show_debug_message_ext": 2,
        "show_message": 1, "show_error": 2, "code_is_compiled": 0,
    },
    "garbage_collection": {
        "gc_enable": 1, "gc_is_enabled": 0, "gc_collect": 0, "gc_target_frame_time": 1,
        "gc_get_target_frame_time": 0, "gc_get_stats": 0,
    },
    "weak_references": {"weak_ref_create": 1, "weak_ref_alive": 1, "weak_ref_any_alive": (1, 3)},
    "diagnostics_and_platform": {
        "gml_pragma": (1, None), "show_debug_overlay": (1, 6), "is_debug_overlay_open": 0,
        "is_mouse_over_debug_overlay": 0, "is_keyboard_used_debug_overlay": 0, "debug_event": (1, 2),
        "scheduler_resolution_set": 1, "scheduler_resolution_get": 0, "os_powersave_enable": 1,
        "os_lock_orientation": 1,
    },
    "browser_and_steam": {
        "steam_is_initialized": 0, "browser_input_capture": 1, "url_open": 1, "url_open_ext": 2, "url_open_full": 3,
        "url_get_domain": 0,
    },
    "xbox_users": {
        "xboxlive_user_is_signed_in": 0, "xboxlive_user_is_signing_in": 0, "xboxlive_gamertag_for_user": 0,
        "xboxlive_show_account_picker": 0,
    },
    "wallpaper": {"wallpaper_set_config": 1, "wallpaper_set_subscriptions": 1},
    "cloud": {"cloud_synchronise": 0, "cloud_string_save": 2, "cloud_file_save": 2},
    "data_grids": {
        "ds_grid_create": 2, "ds_grid_destroy": 1, "ds_grid_width": 1, "ds_grid_height": 1, "ds_grid_clear": (1, 2),
        "ds_grid_resize": (3, 4), "ds_grid_set": 4, "ds_grid_get": 3, "ds_grid_add": 4, "ds_grid_multiply": 4,
    },
    "data_grid_regions_and_io": {
        "ds_grid_set_region": 6,
        "ds_grid_get_region": 5,
        "ds_grid_clear_region": (5, 6), "ds_grid_add_region": 6, "ds_grid_multiply_region": 6,
        "ds_grid_value_exists": 6, "ds_grid_value_x": 6, "ds_grid_value_y": 6, "ds_grid_copy": 2,
        "ds_grid_read": (2, 3), "ds_grid_write": 1,
    },
    "alarms": {"alarm_get": 1, "alarm_set": 2},
    "timer_and_sources": {
        "get_timer": 0, "time_source_create": (4, 7), "time_source_start": 1, "time_source_stop": 1,
        "time_source_pause": 1, "time_source_resume": 1, "time_source_destroy": (1, 2), "time_source_get_state": 1,
        "time_source_get_period": 1, "time_source_get_reps_completed": 1, "time_source_get_reps_remaining": 1,
        "time_source_get_time_remaining": 1, "time_source_get_units": 1, "time_source_get_parent": 1,
        "time_source_get_children": 1, "time_source_exists": 1, "time_source_reset": 1,
        "time_source_reconfigure": (4, 7),
    },
    "time_helpers": {
        "time_bpm_to_seconds": 1, "time_seconds_to_bpm": 1, "call_later": (3, 4), "call_cancel": 1,
    },
    "draw_sprites": {
        "draw_self": 0, "draw_sprite": 4, "draw_sprite_ext": 9, "draw_sprite_part": 8, "draw_sprite_part_ext": 12,
        "draw_sprite_general": 16, "draw_sprite_pos": 11, "draw_sprite_tiled": 4, "draw_sprite_tiled_ext": 8,
        "draw_tile": 5, "draw_tilemap": 3, "draw_sprite_stretched": 6, "draw_sprite_stretched_ext": 8,
    },
    "draw_shapes": {
        "draw_set_color": 1, "draw_set_colour": 1, "draw_get_color": 0, "draw_get_colour": 0, "draw_set_alpha": 1,
        "draw_get_alpha": 0, "draw_set_line_width": 1, "draw_get_line_width": 0, "draw_set_circle_precision": 1,
        "draw_clear_alpha": 2, "draw_line_width": 5, "draw_line_color": 6, "draw_line_colour": 6,
        "draw_line_width_color": 7, "draw_line_width_colour": 7, "draw_rectangle_color": 9,
        "draw_rectangle_colour": 9, "draw_roundrect": 5, "draw_roundrect_ext": 7, "draw_roundrect_color": 7,
        "draw_roundrect_colour": 7, "draw_roundrect_color_ext": 9, "draw_roundrect_colour_ext": 9,
        "draw_circle_color": 6, "draw_circle_colour": 6, "draw_ellipse": 5, "draw_ellipse_color": 7,
        "draw_ellipse_colour": 7, "draw_triangle_color": 10, "draw_triangle_colour": 10, "draw_point_color": 3,
        "draw_point_colour": 3, "draw_arrow": 5, "draw_healthbar": 11,
    },
    "draw_colored_text": {
        "draw_text_color": 8, "draw_text_colour": 8, "draw_text_ext_color": 10, "draw_text_ext_colour": 10,
        "draw_text_transformed_color": 11, "draw_text_transformed_colour": 11, "draw_text_ext_transformed": 8,
        "draw_text_ext_transformed_color": 13, "draw_text_ext_transformed_colour": 13,
    },
    # Color-write control takes either four channel flags or an array.
    "gpu": {
        "gpu_set_blendmode": 1, "gpu_get_blendmode": 0, "draw_set_blend_mode": 1, "draw_get_blend_mode": 0,
        "gpu_set_texfilter": 1, "gpu_get_texfilter": 0, "gpu_set_tex_filter": 1, "gpu_get_tex_filter": 0,
        "texture_set_interpolation": 1, "texture_get_interpolation": 0, "gpu_set_texrepeat": 1,
        "gpu_get_texrepeat": 0, "gpu_set_tex_repeat": 1, "texture_set_repeat": 1, "texture_get_repeat": 0,
        "gpu_set_colorwriteenable": (1, 4), "gpu_get_colorwriteenable": 0, "gpu_set_colourwriteenable": (1, 4),
        "gpu_get_colourwriteenable": 0, "gpu_set_cullmode": 1, "gpu_get_cullmode": 0, "gpu_set_alphatestenable": 1,
        "gpu_get_alphatestenable": 0, "gpu_set_alphatestref": 1, "gpu_get_alphatestref": 0,
    },
    "textures": {
        "sprite_get_texture": 2, "sprite_get_uvs": 2, "sprite_get_width": 1, "sprite_get_height": 1,
        "sprite_set_offset": 3, "sprite_delete": 1, "surface_get_texture": 1, "texture_exists": 1,
        "texture_get_width": 1, "texture_get_height": 1, "texture_get_texel_width": 1,
        "texture_get_texel_height": 1, "texture_get_uvs": 1, "texture_is_ready": 1, "texture_prefetch": 1,
        "texture_flush": 1, "sprite_prefetch": 1, "sprite_flush": 1, "sprite_prefetch_multi": 1,
        "sprite_flush_multi": 1, "draw_texture_flush": 0, "draw_flush": 0, "texture_global_scale": 1,
        "texture_debug_messages": 1,
    },
    "texture_groups": {
        "texturegroup_set_mode": (1, 3), "texturegroup_load": 1, "texturegroup_unload": 1,
        "texturegroup_get_status": 1, "texturegroup_get_names": 0, "texturegroup_get_textures": 1,
        "texturegroup_get_sprites": 1, "texturegroup_get_fonts": 1, "texturegroup_get_tilesets": 1,
    },
    "video": {
        "video_open": 1, "video_close": 0, "video_draw": 0, "video_set_volume": 1, "video_pause": 0,
        "video_resume": 0, "video_enable_loop": 1, "video_seek_to": 1, "video_is_looping": 0, "video_get_volume": 0,
        "video_get_duration": 0, "video_get_position": 0, "video_get_status": 0, "video_get_format": 0,
    },
    "shaders": {
        "shader_set": 1, "shader_reset": 0, "shader_get_name": 1, "shader_is_compiled": 1, "shader_get_uniform": 2,
        "shader_get_sampler_index": 2, "shader_set_uniform_f": (2, 5), "shader_set_uniform_i": (2, 5),
        "shader_set_uniform_f_array": 2, "shader_set_uniform_i_array": 2, "shader_set_uniform_matrix": 1,
        "texture_set_stage": 2,
    },
    "particles": {
        "part_system_exists": 1, "part_system_create": (0, 1), "part_system_create_layer": (2, 3),
        "part_system_get_layer": 1, "part_system_layer": 2, "part_system_depth": 2, "part_system_position": 3,
        "part_system_destroy": 1, "part_system_clear": 1, "part_particles_clear": 1, "part_particles_count": 1,
        "part_particles_create": 5, "part_type_exists": 1, "part_type_create": 0, "part_type_destroy": 1,
        "part_type_shape": 2, "part_type_size": 5, "part_type_scale": 3, "part_type_life": 3, "part_type_speed": 5,
        "part_type_direction": 5, "part_type_gravity": 3, "part_type_orientation": 6, "part_type_colour1": 2,
        "part_type_colour2": 3, "part_type_colour3": 4, "part_type_alpha1": 2, "part_type_alpha2": 3,
        "part_type_alpha3": 4, "part_type_blend": 2, "part_type_sprite": 5, "part_emitter_exists": 2,
        "part_emitter_create": 1, "part_emitter_region": 8, "part_emitter_relative": 3, "part_emitter_destroy": 2,
        "part_emitter_destroy_all": 1, "part_emitter_clear": 2, "part_emitter_enable": 3, "part_emitter_burst": 4,
        "part_emitter_stream": 4,
    },
    "draw_primitives": {
        "draw_clear": 1, "draw_line": 4, "draw_rectangle": 5, "draw_circle": 4, "draw_triangle": 7, "draw_point": 2,
    },
    "surfaces": {
        "surface_create": (2, 3), "surface_exists": 1, "surface_free": 1, "surface_set_target": (1, 2),
        "surface_reset_target": 0, "surface_get_width": 1, "surface_get_height": 1, "surface_resize": 3,
        "draw_surface": 3, "draw_surface_ext": 8, "surface_copy": 4, "surface_save": 2,
        "application_surface_enable": 1, "application_surface_is_enabled": 0, "application_surface_draw_enable": 1,
        "application_surface_is_draw_enabled": 0, "application_get_position": 0,
    },
    "cameras": {
        "camera_create": 0, "camera_create_view": (4, 10), "camera_destroy": 1, "camera_copy_transforms": 2,
        "camera_apply": 1, "camera_get_active": 0, "camera_get_default": 0, "camera_set_default": 1,
        "camera_set_view_mat": 2, "camera_get_view_mat": 1, "camera_set_proj_mat": 2, "camera_get_proj_mat": 1,
        "camera_set_view_target": 2, "camera_get_view_target": 1, "camera_set_view_speed": 3,
        "camera_get_view_speed_x": 1, "camera_get_view_speed_y": 1, "camera_set_view_border": 3,
        "camera_get_view_border_x": 1, "camera_get_view_border_y": 1, "camera_set_view_pos": 3,
        "camera_set_view_size": 3, "camera_get_view_x": 1, "camera_get_view_y": 1, "camera_get_view_width": 1,
        "camera_get_view_height": 1, "camera_set_view_angle": 2, "camera_get_view_angle": 1,
    },
    "views": {
        "view_get_camera": 1, "view_set_camera": 2, "view_get_surface_id": 1, "view_set_surface_id": 2,
        "view_get_visible": 1, "view_set_visible": 2, "view_get_xport": 1, "view_get_yport": 1, "view_get_wport": 1,
        "view_get_hport": 1, "view_set_xport": 2, "view_set_yport": 2, "view_set_wport": 2, "view_set_hport": 2,
    },
    "display": {
        "display_get_gui_width": 0, "display_get_gui_height": 0, "display_set_gui_size": 2,
        "display_set_gui_maximise": (0, 4), "display_set_gui_maximize": (0, 4), "display_get_width": 0,
        "display_get_height": 0, "display_get_dpi_x": 0, "display_get_dpi_y": 0, "display_get_orientation": 0,
        "display_set_orientation": 1, "display_get_frequency": 0, "display_reset": 2,
        "display_get_timing_method": 0, "display_get_sleep_margin": 0, "display_set_ui_visibility": 1,
        "display_set_timing_method": 1, "display_set_sleep_margin": 1,
    },
    "windows": {
        "window_center": 0, "window_get_fullscreen": 0, "window_get_width": 0, "window_get_height": 0,
        "window_get_x": 0, "window_get_y": 0, "window_get_visible_rects": 0, "window_mouse_get_x": 0,
        "window_mouse_get_y": 0, "window_mouse_set": 2, "window_view_mouse_get_x": 1, "window_view_mouse_get_y": 1,
        "window_views_mouse_get_x": 0, "window_views_mouse_get_y": 0, "window_set_fullscreen": 1,
        "window_set_position": 2, "window_set_size": 2, "window_set_rectangle": 4, "window_set_cursor": 1,
        "window_set_min_width": 1, "window_set_max_width": 1, "window_set_min_height": 1,
        "window_set_max_height": 1, "window_minimise": 0, "window_restore": 0, "window_has_focus": 0,
        "window_set_caption": 1, "window_get_caption": 0, "window_get_cursor": 0, "window_set_colour": 1,
        "window_set_color": 1, "window_get_colour": 0, "window_get_color": 0,
        "window_enable_borderless_fullscreen": 1, "window_get_borderless_fullscreen": 0,
    },
    "screenshots": {"screen_save": 1, "screen_save_part": 5},
    "text": {
        "draw_text": 3, "draw_text_ext": 5, "draw_text_transformed": 6, "draw_set_font": 1, "draw_get_font": 0,
        "draw_set_halign": 1, "draw_get_halign": 0, "draw_set_valign": 1, "draw_get_valign": 0, "string_width": 1,
        "string_height": 1, "string_width_ext": 3, "string_height_ext": 3,
    },
    "date_parts": {
        "date_current_datetime": 0, "date_create_datetime": 6, "date_valid_datetime": 6, "date_get_year": 1,
        "date_get_month": 1, "date_get_week": 1, "date_get_day": 1, "date_get_weekday": 1, "date_get_hour": 1,
        "date_get_minute": 1, "date_get_second": 1, "date_get_day_of_year": 1, "date_get_hour_of_year": 1,
        "date_get_minute_of_year": 1, "date_get_second_of_year": 1,
    },
    "date_arithmetic": {
        "date_inc_year": 2, "date_inc_month": 2, "date_inc_week": 2, "date_inc_day": 2, "date_inc_hour": 2,
        "date_inc_minute": 2, "date_inc_second": 2, "date_year_span": 2, "date_month_span": 2, "date_week_span": 2,
        "date_day_span": 2, "date_hour_span": 2, "date_minute_span": 2, "date_second_span": 2,
    },
    "date_comparisons_and_formatting": {
        "date_compare_datetime": 2, "date_compare_date": 2, "date_compare_time": 2, "date_date_of": 1,
        "date_time_of": 1, "date_datetime_string": 1, "date_date_string": 1, "date_time_string": 1,
        "date_days_in_month": 1, "date_days_in_year": 1, "date_leap_year": 1, "date_is_today": 1,
        "date_set_timezone": 1, "date_get_timezone": 0,
    },
}


def runtime_targets(*sections: str) -> dict[str, str]:
    """Collect targets in declaration order, including both spellings of color APIs."""
    targets: dict[str, str] = {}
    for section in sections:
        functions = _SECTIONS[section]
        for name in functions:
            # Window helpers use British spelling. Standalone names such as
            # part_type_colour1 have no alias and keep their own spelling.
            target = name.replace("color", "colour") if section == "windows" else name.replace("colour", "color")
            targets[name] = "gml_" + (target if target in functions else name)
    return targets


def _bounds() -> dict[str, tuple[int, int | None]]:
    bounds: dict[str, tuple[int, int | None]] = {}
    for section in _SECTIONS.values():
        for name, arity in section.items():
            if name in bounds:
                raise ValueError(f"Duplicate GML signature: {name}")
            bounds[name] = (arity, arity) if isinstance(arity, int) else arity
    return bounds


RUNTIME_ARITIES: Final[Mapping[str, tuple[int, int | None]]] = MappingProxyType(_bounds())
