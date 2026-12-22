from __future__ import annotations

import json
import re
from typing import Iterable, TypeAlias, TypeGuard

from .asset_lowering import AssetLoweringDomain, asset_argument_indices
from .constants import (
    ARITHMETIC_RUNTIME_FUNCTIONS,
    BINARY_PRECEDENCE,
    BITWISE_RUNTIME_FUNCTIONS,
    BOOLEAN_RESULT_BINARY_OPERATORS,
    BOOLEAN_RESULT_FUNCTIONS,
    BUILTIN_ARRAY_VARIABLES,
    BUILTIN_GLOBAL_VARIABLES,
    BUILTIN_INSTANCE_VARIABLES,
    BUILTIN_VARIABLE_REGISTRY,
    COMPARISON_RUNTIME_FUNCTIONS,
    DIRECT_MEMBER_TARGETS,
    GML_BUILTIN_CONSTANT_IDENTIFIERS,
    GML_LITERAL_IDENTIFIERS,
    INSTANCE_NAME_REPLACEMENTS,
    NAME_REPLACEMENTS,
    OPERATOR_REPLACEMENTS,
    POSTFIX_PRECEDENCE,
    PRIMARY_PRECEDENCE,
    RIGHT_ASSOCIATIVE,
    TERNARY_PRECEDENCE,
    UNARY_PRECEDENCE,
    UNSUPPORTED_CALL_RUNTIME_FUNCTION,
    VIRTUAL_KEY_ACTIONS,
    VIRTUAL_KEY_CONSTANTS,
)
from .expression_models import (
    ArrayLiteral as _ArrayLiteral,
    ArrayRefAccess as _ArrayRefAccess,
    Binary as _Binary,
    Call as _Call,
    DSGridAccess as _DSGridAccess,
    DSListAccess as _DSListAccess,
    DSMapAccess as _DSMapAccess,
    EnumMember as _EnumMember,
    Expression as _Expression,
    FunctionLiteral as _FunctionLiteral,
    FunctionParameter as _FunctionParameter,
    GMLExpression,
    GMLExpressionEmission,
    Grouped as _Grouped,
    Index as _Index,
    Literal as _Literal,
    Member,
    Name as _Name,
    NameOf as _NameOf,
    NewCall as _NewCall,
    NumberLiteral as _NumberLiteral,
    StringLiteral as _StringLiteral,
    StructAccess as _StructAccess,
    StructLiteral as _StructLiteral,
    TemplateStringLiteral as _TemplateStringLiteral,
    Ternary as _Ternary,
    Unary as _Unary,
)
from .expression_walk import expression_children
from .extension_functions import (
    diagnostic_for_unmapped_extension_function,
    validate_extension_mapping_arity,
)
from .gml_api_manifest import diagnostic_for_unimplemented_gml_api
from .gml_function_dispatch import (
    GMLFunctionDescriptor,
    GMLFunctionLoweringKind,
    get_gml_function_descriptor,
    validate_gml_function_arity,
)
from .lexical_api import is_plain_identifier, sanitize_gdscript_identifier
from .shared_models import (
    GMLTranspileError,
    ScopeContext,
)
from .utils import (
    int64_literal_source as _int64_literal_source,
    normalize_local_names as _normalize_local_names,
    normalize_scope_context as _normalize_scope_context,
    number_literal_source as _number_literal_source,
    unwrap_grouped_expression as _unwrap_grouped_expression,
)

# Read-only instance variables the runtime computes on demand (the bounding
# box from the collision mask, the scaled sprite size and origin); they have
# no script variable.
_COMPUTED_INSTANCE_VARIABLES = frozenset(
    name
    for name, metadata in BUILTIN_VARIABLE_REGISTRY.items()
    if metadata.subsystem in {"collision_bounds", "sprite_metrics"}
)

_INSTANCE_SELECTOR_ARG_INDICES: dict[str, frozenset[int]] = {
    "instance_create_layer": frozenset({3}),
    "instance_create_depth": frozenset({3}),
    "instance_destroy": frozenset({0}),
    "instance_exists": frozenset({0}),
    "instance_find": frozenset({0}),
    "instance_number": frozenset({0}),
    "instance_nearest": frozenset({2}),
    "instance_furthest": frozenset({2}),
    "instance_deactivate_object": frozenset({0}),
    "instance_activate_object": frozenset({0}),
}

_COLLISION_SELECTOR_ARG_INDICES: dict[str, frozenset[int]] = {
    "distance_to_object": frozenset({0}),
    "place_meeting": frozenset({2}),
    "position_meeting": frozenset({2}),
    "instance_place": frozenset({2}),
    "instance_position": frozenset({2}),
    "collision_point": frozenset({2}),
    "collision_rectangle": frozenset({4}),
    "collision_line": frozenset({4}),
    "collision_circle": frozenset({3}),
    "collision_point_list": frozenset({2}),
    "collision_rectangle_list": frozenset({4}),
    "collision_line_list": frozenset({4}),
    "collision_circle_list": frozenset({3}),
    "collision_ellipse": frozenset({4}),
    "collision_ellipse_list": frozenset({4}),
    "instance_place_list": frozenset({2}),
    "instance_position_list": frozenset({2}),
    "place_empty": frozenset({2}),
    "move_and_collide": frozenset({2}),
    "mp_linear_step_object": frozenset({3}),
    "mp_potential_step_object": frozenset({3}),
    "mp_grid_add_instances": frozenset({1}),
}


def _prefix_multiline(text: str, prefix: str) -> str:
    return "\n".join(f"{prefix}{line}" if line else "" for line in text.split("\n"))


def _emit_name(
    value: str,
    local_names: Iterable[str],
    scope_context: ScopeContext,
    *,
    resolve_asset_names: bool = True,
) -> tuple[str, int]:
    if value in local_names:
        return sanitize_gdscript_identifier(value), PRIMARY_PRECEDENCE
    if value == "self":
        return scope_context.self_expression, PRIMARY_PRECEDENCE
    if value == "other":
        return scope_context.other_expression, PRIMARY_PRECEDENCE
    if value in GML_LITERAL_IDENTIFIERS:
        return value, PRIMARY_PRECEDENCE
    if scope_context.static_scope is not None and value in scope_context.static_names:
        return f"GMRuntime.gml_struct_get({scope_context.static_scope}, {json.dumps(value)})", POSTFIX_PRECEDENCE
    if value in BUILTIN_ARRAY_VARIABLES:
        return f"GMRuntime.gml_builtin_array({json.dumps(value)})", POSTFIX_PRECEDENCE
    if value in BUILTIN_GLOBAL_VARIABLES:
        return f"GMRuntime.gml_builtin_global({json.dumps(value)})", POSTFIX_PRECEDENCE
    legacy_argument = _legacy_argument_replacement(value)
    if legacy_argument is not None:
        return legacy_argument, POSTFIX_PRECEDENCE
    if value.startswith("audiogroup_") and is_plain_identifier(value):
        return json.dumps(value), PRIMARY_PRECEDENCE
    if value in scope_context.asset_names and is_plain_identifier(value):
        if value in scope_context.global_names:
            raise GMLTranspileError(
                f"Unscoped identifier '{value}' collides with a global and asset name; "
                f"use global.{value} for the global or asset_get_index({json.dumps(value)}) for the asset."
            )
        if resolve_asset_names:
            return f"GMRuntime.gml_asset_get_index({json.dumps(value)})", POSTFIX_PRECEDENCE
    if name_resolves_to_global(value, local_names, scope_context):
        return (
            "GMRuntime.gml_struct_get("
            f"GMRuntime.gml_global_scope(), {json.dumps(value)})"
        ), POSTFIX_PRECEDENCE
    return _emit_instance_name(value, scope_context)


def _emit_instance_name(value: str, scope: ScopeContext) -> tuple[str, int]:
    builtin = _emit_builtin_instance_name(value, scope)
    if builtin is not None:
        return builtin
    if _is_gdscript_constant_identifier(value):
        return value, PRIMARY_PRECEDENCE
    if value not in scope.direct_instance_names and is_plain_identifier(value):
        instance = scope.self_expression if value in scope.dynamic_instance_names else scope.instance_target
        if instance is not None:
            return f"GMRuntime.gml_variable_instance_get({instance}, {json.dumps(value)})", POSTFIX_PRECEDENCE
    return sanitize_gdscript_identifier(value), PRIMARY_PRECEDENCE


def _emit_builtin_instance_name(value: str, scope_context: ScopeContext) -> tuple[str, int] | None:
    """Emit a bare built-in instance variable read inside an object's own code."""
    if value not in BUILTIN_INSTANCE_VARIABLES or not uses_direct_builtin_instance_members(scope_context):
        return None
    if value in INSTANCE_NAME_REPLACEMENTS:
        return INSTANCE_NAME_REPLACEMENTS[value], POSTFIX_PRECEDENCE
    if value in _COMPUTED_INSTANCE_VARIABLES:
        # These have no script variable; the runtime computes them.
        return (
            f"GMRuntime.gml_struct_get({scope_context.self_expression}, {json.dumps(value)})",
            POSTFIX_PRECEDENCE,
        )
    return sanitize_gdscript_identifier(value), PRIMARY_PRECEDENCE


def _is_gdscript_constant_identifier(value: str) -> bool:
    return (
        value in {"INF", "NAN", "PI"}
        or value.startswith("KEY_")
        or value.startswith("MOUSE_BUTTON_")
        or value.startswith("JOY_")
    )


def uses_direct_builtin_instance_members(scope_context: ScopeContext) -> bool:
    return (
        scope_context.self_expression == "self"
        and scope_context.instance_target in {None, "self"}
    )


def name_resolves_to_global(
    name: str,
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> bool:
    if name in local_names or not is_plain_identifier(name):
        return False
    if name in GML_LITERAL_IDENTIFIERS:
        return False
    if name in BUILTIN_ARRAY_VARIABLES or name in BUILTIN_GLOBAL_VARIABLES:
        return False
    if name in scope_context.global_names:
        return True
    return (
        scope_context.global_scope
        and name not in BUILTIN_INSTANCE_VARIABLES
        and name not in GML_BUILTIN_CONSTANT_IDENTIFIERS
    )


def _legacy_argument_replacement(name: str) -> str | None:
    if not name.startswith("argument"):
        return None
    suffix = name.removeprefix("argument")
    if not suffix.isdigit():
        return None
    index = int(suffix)
    if index < 0 or index > 15:
        return None
    return f"GMRuntime.gml_argument({index})"


def _is_alarm_array_access(
    expr: _Expression,
    local_names: Iterable[str] | None,
) -> TypeGuard[_Index]:
    local_name_set = _normalize_local_names(local_names)
    return (
        isinstance(expr, _Index)
        and isinstance(expr.target, _Name)
        and expr.target.value == "alarm"
        and expr.target.value not in local_name_set
    )


def _emit_literal(expr: _Literal | _StringLiteral | _NumberLiteral | _EnumMember | _NameOf) -> str:
    if isinstance(expr, _EnumMember):
        return _int64_literal_source(expr.value)
    if isinstance(expr, _NameOf):
        return json.dumps(expr.value)
    if isinstance(expr, _NumberLiteral):
        return _number_literal_source(expr.value, expr.is_float_like)
    return expr.value


def _emit_expression(
    expr: _Expression,
    local_names: Iterable[str] | None = None,
    bind_function_literals: bool = True,
    scope_context: ScopeContext | None = None,
) -> tuple[str, int]:
    local_names = _normalize_local_names(local_names)
    scope_context = _normalize_scope_context(scope_context)
    if isinstance(expr, _Literal | _StringLiteral | _NumberLiteral | _EnumMember | _NameOf):
        return _emit_literal(expr), PRIMARY_PRECEDENCE
    if isinstance(expr, _TemplateStringLiteral):
        return _emit_template_string(expr, local_names, scope_context)
    if isinstance(expr, _Name):
        return _emit_name(expr.value, local_names, scope_context)
    if isinstance(expr, _Grouped):
        return (
            f"({_emit_expression(expr.expr, local_names, scope_context=scope_context)[0]})",
            PRIMARY_PRECEDENCE,
        )
    if isinstance(expr, _Unary):
        return _emit_unary(expr, local_names, scope_context)
    if isinstance(expr, _Binary):
        return _emit_binary(expr, local_names, scope_context=scope_context)
    if isinstance(expr, _Ternary):
        condition = emit_gml_truthy_expression(
            expr.condition,
            local_names,
            scope_context=scope_context,
        )
        true_expr = _emit_child(
            expr.true_expr,
            TERNARY_PRECEDENCE,
            local_names=local_names,
            scope_context=scope_context,
        )
        false_expr = _emit_child(
            expr.false_expr,
            TERNARY_PRECEDENCE,
            local_names=local_names,
            scope_context=scope_context,
        )
        return f"{true_expr} if {condition} else {false_expr}", TERNARY_PRECEDENCE
    if isinstance(expr, _Call):
        builtin = _emit_builtin_call(expr, local_names, scope_context)
        if builtin is not None:
            return builtin, POSTFIX_PRECEDENCE
        args = _emit_arguments(expr.args, local_names, scope_context)
        return _emit_value_call(expr.callee, args, local_names, scope_context), POSTFIX_PRECEDENCE
    if isinstance(expr, _ArrayLiteral):
        return f"[{_emit_arguments(expr.elements, local_names, scope_context)}]", PRIMARY_PRECEDENCE
    if isinstance(expr, _FunctionLiteral):
        return _emit_bound_function(expr, local_names, scope_context, bind_function_literals)
    if isinstance(expr, _NewCall):
        constructor = _emit_expression(expr.constructor, local_names, scope_context=scope_context)[0]
        args = _emit_arguments(expr.args, local_names, scope_context)
        return (
            f"GMRuntime.gml_new({constructor}, [{args}], {scope_context.self_expression}, {scope_context.other_expression})",
            POSTFIX_PRECEDENCE,
        )
    if isinstance(expr, _StructLiteral):
        return _emit_struct_literal(expr, local_names, scope_context), POSTFIX_PRECEDENCE
    return _emit_access(expr, local_names, scope_context), POSTFIX_PRECEDENCE


def _emit_unary(expr: _Unary, local_names: Iterable[str], scope: ScopeContext) -> tuple[str, int]:
    operators = [expr.operator]
    operand = expr.operand
    while isinstance(operand, _Unary):
        operators.append(operand.operator)
        operand = operand.operand
    text, precedence = _emit_expression(operand, local_names, scope_context=scope)
    boolean = _emits_boolean_result(operand)
    for operator in reversed(operators):
        if operator in ("!", "not"):
            text = "not " + (text if boolean else _gml_bool_call(text))
        elif operator == "~":
            text = f"GMRuntime.gml_bit_not({text})"
        else:
            text = operator + (f"({text})" if precedence < UNARY_PRECEDENCE else text)
        precedence = POSTFIX_PRECEDENCE if operator == "~" else UNARY_PRECEDENCE
        boolean = operator in ("!", "not")
    return text, precedence


def _emit_arguments(args: Iterable[_Expression], local_names: Iterable[str], scope: ScopeContext) -> str:
    return ", ".join([_emit_expression(arg, local_names, scope_context=scope)[0] for arg in args])


def _emit_named_call(name: str, args: str, local_names: Iterable[str], scope: ScopeContext) -> str:
    quoted = json.dumps(name)
    arguments = f"[{args}], {scope.self_expression}, {scope.other_expression}"
    if name not in local_names:
        if name in scope.asset_names:
            return f"GMRuntime.gml_script_call(GMRuntime.gml_asset_get_index({quoted}), {arguments})"
        if scope.static_scope is None or name not in scope.static_names:
            return f"GMRuntime.gml_call_named({quoted}, {arguments})"
    callee = _emit_name(name, local_names, scope)[0]
    return f"GMRuntime.gml_call_value({callee}, {arguments}, {quoted})"


def _emit_bound_function(
    expr: _FunctionLiteral, local_names: Iterable[str], scope: ScopeContext, bind: bool,
) -> tuple[str, int]:
    literal = _emit_function_literal(expr, local_names, scope_context=scope)
    if expr.static_scope_id is not None:
        literal = f"GMRuntime.gml_static_bind({literal}, {json.dumps(expr.static_scope_id)}, {json.dumps(expr.name or '')})"
    if not bind:
        return literal, PRIMARY_PRECEDENCE
    receiver = "gml_receiver_constructor" if expr.is_constructor else "gml_receiver_method"
    return f"GMRuntime.{receiver}({scope.self_expression}, {literal})", POSTFIX_PRECEDENCE


_Access: TypeAlias = _Index | _ArrayRefAccess | _StructAccess | _DSMapAccess | _DSListAccess | _DSGridAccess | Member


def _emit_access(expr: _Access, local_names: Iterable[str], scope: ScopeContext) -> str:
    """Apply selectors inside out without recursing once per field or subscript."""
    chain = [expr]
    while isinstance(expr.target, _Access):
        expr = expr.target
        chain.append(expr)
    if isinstance(expr, Member):
        if uses_direct_member_access(expr, scope):
            chain.pop()
            base = _emit_child(expr.target, POSTFIX_PRECEDENCE, local_names=local_names, scope_context=scope)
            target = f"{base}.{sanitize_gdscript_identifier(expr.member)}"
        else:
            target = emit_instance_keyword_argument(expr.target, local_names, scope)
    elif _is_alarm_array_access(expr, local_names):
        chain.pop()
        index = _emit_expression(expr.index, local_names, scope_context=scope)[0]
        target = f"GMRuntime.gml_alarm_get({scope.self_expression}, {index})"
    else:
        target = _emit_expression(expr.target, local_names, scope_context=scope)[0]
    for access in reversed(chain):
        if isinstance(access, Member):
            target = f"GMRuntime.gml_selector_get({target}, {json.dumps(access.member)})"
        else:
            helper, args = _access_arguments(access)
            values = _emit_arguments(args, local_names, scope)
            target = f"GMRuntime.{helper}({target}, {values})"
    return target


def _access_arguments(
    access: _Index | _ArrayRefAccess | _StructAccess | _DSMapAccess | _DSListAccess | _DSGridAccess,
) -> tuple[str, tuple[_Expression, ...]]:
    if isinstance(access, _Index | _ArrayRefAccess):
        return "gml_array_get", (access.index,)
    if isinstance(access, _StructAccess):
        return "gml_struct_get", (access.key,)
    if isinstance(access, _DSMapAccess):
        return "gml_ds_map_find_value", (access.key,)
    if isinstance(access, _DSListAccess):
        return "gml_ds_list_find_value", (access.index,)
    return "gml_ds_grid_get", (access.x_index, access.y_index)


def emit_gml_expression(
    expr: GMLExpression,
    local_names: Iterable[str] | None = None,
    bind_function_literals: bool = True,
    scope_context: ScopeContext | None = None,
) -> GMLExpressionEmission:
    text, precedence = _emit_expression(
        expr,
        local_names,
        bind_function_literals=bind_function_literals,
        scope_context=scope_context,
    )
    return GMLExpressionEmission(text=text, precedence=precedence)


def _emit_template_string(
    expr: _TemplateStringLiteral,
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> tuple[str, int]:
    emitted_parts: list[str] = []
    for part in expr.parts:
        if isinstance(part, str):
            if part:
                emitted_parts.append(json.dumps(part))
            continue
        emitted = _emit_expression(
            part,
            local_names,
            scope_context=scope_context,
        )[0]
        emitted_parts.append(emitted)

    if not emitted_parts:
        return '""', PRIMARY_PRECEDENCE
    if len(emitted_parts) == 1:
        precedence = (
            PRIMARY_PRECEDENCE
            if isinstance(expr.parts[0], str)
            else POSTFIX_PRECEDENCE
        )
        result = (
            emitted_parts[0]
            if isinstance(expr.parts[0], str)
            else f"GMRuntime.gml_string({emitted_parts[0]})"
        )
        return result, precedence

    return (
        f"GMRuntime.gml_string_join([{', '.join(emitted_parts)}], \"\")",
        POSTFIX_PRECEDENCE,
    )


def uses_direct_member_access(
    expr: Member,
    scope_context: ScopeContext | None = None,
) -> bool:
    scope_context = _normalize_scope_context(scope_context)
    if not isinstance(expr.target, _Name):
        return False
    if expr.target.value == "self" and scope_context.self_expression != "self":
        return False
    if expr.target.value == "self" and expr.member in BUILTIN_INSTANCE_VARIABLES:
        # Built-in variables such as x, bbox_left or speed are not plain
        # script variables of the converted instance.
        return False
    if expr.target.value == "other":
        # other holds whichever instance or struct the event or with block
        # set, so its members are looked up at run time like any instance's.
        return False
    return expr.target.value in DIRECT_MEMBER_TARGETS


def _emit_value_call(
    callee_expr: _Expression,
    args: str,
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> str:
    """A call of the value an expression produces: inst.method(args), f()(args)."""
    if isinstance(callee_expr, _Name):
        return _emit_named_call(callee_expr.value, args, local_names, scope_context)
    if isinstance(callee_expr, Member) and not uses_direct_member_access(
        callee_expr,
        scope_context=scope_context,
    ):
        # A method that is not bound to a struct runs with the struct it is
        # called through as self.
        member_target = emit_instance_keyword_argument(
            callee_expr.target,
            local_names,
            scope_context=scope_context,
        )
        return (
            "GMRuntime.gml_call_member("
            f"{member_target}, {json.dumps(callee_expr.member)}, [{args}], "
            f"{scope_context.self_expression}, {scope_context.other_expression})"
        )
    callee = _emit_child(
        callee_expr,
        POSTFIX_PRECEDENCE,
        local_names=local_names,
        scope_context=scope_context,
    )
    return (
        "GMRuntime.gml_call_value("
        f"{callee}, [{args}], {scope_context.self_expression}, {scope_context.other_expression})"
    )


def _emit_function_literal(
    expr: _FunctionLiteral,
    local_names: Iterable[str],
    scope_context: ScopeContext | None = None,
) -> str:
    scope_context = _normalize_scope_context(scope_context)
    name = f" {sanitize_gdscript_identifier(expr.name)}" if expr.name is not None else ""
    parameter_names = [parameter.name for parameter in expr.parameters]
    emitted_parameters = [
        f"{sanitize_gdscript_identifier(parameter.name)} = null"
        for parameter in expr.parameters
    ]
    if expr.is_constructor:
        emitted_parameters.insert(0, "_gml_constructor_other = null")
        emitted_parameters.insert(0, "_gml_constructor_self = null")
        function_self_expression = "_gml_constructor_self"
        function_other_expression = "_gml_constructor_other"
    else:
        emitted_parameters.insert(0, "_gml_method_other = null")
        emitted_parameters.insert(0, "_gml_method_self = null")
        function_self_expression = "_gml_method_self"
        function_other_expression = "_gml_method_other"
    parameters = ", ".join(emitted_parameters)
    # A function's instance variables are its receiver's (see
    # ScopeContext): the members of the script it is declared in are not.
    function_scope_context = ScopeContext(
        self_expression=function_self_expression,
        other_expression=function_other_expression,
        instance_target=function_self_expression,
        global_scope=scope_context.global_scope,
        global_names=scope_context.global_names,
        asset_names=scope_context.asset_names,
        direct_instance_names=frozenset(),
        dynamic_instance_names=scope_context.dynamic_instance_names,
        static_prefix=scope_context.static_prefix,
        extension_functions=scope_context.extension_functions,
        extension_function_mappings=scope_context.extension_function_mappings,
    )
    default_lines = _emit_function_parameter_default_lines(
        expr.parameters,
        parameter_names,
        scope_context=function_scope_context,
    )
    body_lines = _rename_function_literal_locals(
        [*default_lines, *expr.body_lines],
        local_names,
    )
    if _can_emit_single_line_function_literal(body_lines):
        return f"func{name}({parameters}): {body_lines[0]}"
    body = "\n".join(_prefix_multiline(line, "\t") for line in body_lines)
    return f"func{name}({parameters}):\n{body}\n"


# A GDScript local declaration (var or a for loop variable).
_GDSCRIPT_LOCAL_DECLARATION_RE = re.compile(r"\b(?:var|for)\s+([A-Za-z_]\w*)")
# String literals and comments (left as they are), or a bare name that is not
# a member access and not called.
_GDSCRIPT_LOCAL_REFERENCE_RE = re.compile(
    r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|#[^\n]*|(?<![\w.])[A-Za-z_]\w*(?![\w(])'
)
_GDSCRIPT_NAME_RE = re.compile(r"[A-Za-z_]\w*")


def _rename_function_literal_locals(body_lines: list[str], enclosing_names: Iterable[str]) -> list[str]:
    # Each GML function or method has its own local variables (manual:
    # Local Variables), so a method may declare a local with the name of a
    # local or parameter of the function it is written in. A GDScript lambda
    # shares its enclosing function's scope, where that redeclaration is a
    # parse error, so such locals get a name of their own. A method reaches
    # anything outside it through its receiver, never as a bare name, so
    # every bare use of the name in the body is the method's own local (or
    # a nested method's, renamed alike).
    text = "\n".join(body_lines)
    visible_names = {sanitize_gdscript_identifier(name) for name in enclosing_names}
    colliding_names = set(_GDSCRIPT_LOCAL_DECLARATION_RE.findall(text)) & visible_names
    if not colliding_names:
        return body_lines
    used_names = set(_GDSCRIPT_NAME_RE.findall(text)) | visible_names
    aliases: dict[str, str] = {}
    for name in sorted(colliding_names):
        alias = f"_gml_local_{name}"
        suffix = 2
        while alias in used_names:
            alias = f"_gml_local_{name}_{suffix}"
            suffix += 1
        used_names.add(alias)
        aliases[name] = alias
    return [
        _GDSCRIPT_LOCAL_REFERENCE_RE.sub(lambda match: aliases.get(match.group(0), match.group(0)), line)
        for line in body_lines
    ]


def _can_emit_single_line_function_literal(body_lines: list[str]) -> bool:
    if len(body_lines) != 1:
        return False
    line = body_lines[0]
    if "\n" in line:
        return False
    stripped = line.lstrip("\t")
    return stripped == "pass" or stripped == "return" or stripped.startswith("return ")


def _emit_struct_literal(
    expr: _StructLiteral,
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> str:
    # A struct literal may repeat a variable name: every value is evaluated
    # in order and the last one wins. A GDScript dictionary literal cannot
    # repeat a key, so each repeat starts another dictionary, and the
    # runtime merges them in order (the key keeps its first place).
    groups: list[list[str]] = [[]]
    group_names: set[str] = set()
    for field_name, field_value in expr.fields:
        if field_name in group_names:
            groups.append([])
            group_names = set()
        group_names.add(field_name)
        groups[-1].append(_emit_struct_field(field_name, field_value, local_names, scope_context=scope_context))
    dictionaries = [f"{{{', '.join(group)}}}" for group in groups]
    if len(dictionaries) == 1:
        return f"GMRuntime.gml_struct({dictionaries[0]})"
    return f"GMRuntime.gml_struct_repeated_fields([{', '.join(dictionaries)}])"


def _emit_struct_field(
    field_name: str,
    field_value: _Expression,
    local_names: Iterable[str],
    scope_context: ScopeContext | None = None,
) -> str:
    unwrapped_value = _unwrap_grouped_expression(field_value)
    bind_function_literal = not isinstance(unwrapped_value, _FunctionLiteral)
    field_text = _emit_expression(
        field_value,
        local_names,
        bind_function_literal,
        scope_context=scope_context,
    )[0]
    if isinstance(unwrapped_value, _FunctionLiteral):
        helper = (
            "gml_receiver_constructor"
            if unwrapped_value.is_constructor
            else "gml_receiver_method"
        )
        field_text = (
            f"GMRuntime.{helper}(GMRuntime.gml_undefined(), {field_text})"
        )
    return f"{json.dumps(field_name)}: {field_text}"


def _emit_function_parameter_default_lines(
    parameters: Iterable[_FunctionParameter],
    local_names: Iterable[str],
    scope_context: ScopeContext | None = None,
) -> list[str]:
    default_lines: list[str] = []
    for parameter in parameters:
        parameter_name = sanitize_gdscript_identifier(parameter.name)
        if parameter.default is None:
            default_lines.append(f"if {parameter_name} == null: {parameter_name} = GMRuntime.gml_undefined()")
            continue
        default_value = _emit_expression(
            parameter.default,
            local_names,
            scope_context=scope_context,
        )[0]
        default_lines.append(
            f"if {parameter_name} == null or GMRuntime.is_undefined({parameter_name}): "
            f"{parameter_name} = {default_value}",
        )
    return default_lines


def _emit_builtin_call(
    expr: _Call,
    local_names: Iterable[str],
    scope_context: ScopeContext | None = None,
) -> str | None:
    scope_context = _normalize_scope_context(scope_context)
    if not isinstance(expr.callee, _Name):
        return None

    descriptor = get_gml_function_descriptor(expr.callee.value)
    if descriptor is not None and descriptor.lowering_kind != "runtime_platform_service_api":
        return _emit_descriptor_call(
            descriptor,
            expr.args,
            local_names,
            scope_context=scope_context,
        )

    extension_mapping = scope_context.extension_function_mappings.get(expr.callee.value)
    if extension_mapping is not None:
        arity_diagnostic = validate_extension_mapping_arity(extension_mapping, len(expr.args))
        if arity_diagnostic is not None:
            raise GMLTranspileError(arity_diagnostic)
        emitted_args = _emit_arguments(expr.args, local_names, scope_context)
        return f"{extension_mapping.target}({emitted_args})"

    extension_function = scope_context.extension_functions.get(expr.callee.value)
    if extension_function is not None:
        return _emit_unsupported_call(
            expr,
            diagnostic_for_unmapped_extension_function(extension_function),
            local_names,
            scope_context,
        )

    if expr.callee.value.startswith("AdMob_"):
        emitted_args = _emit_arguments(expr.args, local_names, scope_context)
        return (
            "GMRuntime.gml_admob_extension_call("
            f"{json.dumps(expr.callee.value)}, [{emitted_args}])"
        )

    if descriptor is not None:
        return _emit_descriptor_call(
            descriptor,
            expr.args,
            local_names,
            scope_context=scope_context,
        )

    diagnostic = diagnostic_for_unimplemented_gml_api(expr.callee.value)
    if diagnostic is not None:
        return _emit_unsupported_call(expr, diagnostic, local_names, scope_context)
    return None


# A call the converted game cannot run fails on its own, as the HTML5 runner's
# ErrorFunction does: it reports an error and returns undefined while the rest
# of the script or event keeps running. Its arguments are still evaluated.
def _emit_unsupported_call(
    expr: _Call,
    reason: str,
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> str:
    assert isinstance(expr.callee, _Name)
    emitted_args = _emit_arguments(expr.args, local_names, scope_context)
    return (
        f"GMRuntime.{UNSUPPORTED_CALL_RUNTIME_FUNCTION}("
        f"{json.dumps(expr.callee.value)}, {json.dumps(reason)}, [{emitted_args}])"
    )


def _emit_descriptor_call(
    descriptor: GMLFunctionDescriptor,
    args: tuple[_Expression, ...],
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> str:
    arity_diagnostic = validate_gml_function_arity(descriptor, len(args))
    if arity_diagnostic is not None:
        raise GMLTranspileError(arity_diagnostic)

    if descriptor.lowering_kind == "keyboard_check":
        key = args[0]
        if isinstance(key, _Name) and key.value in VIRTUAL_KEY_ACTIONS:
            return f'Input.is_action_pressed("{VIRTUAL_KEY_ACTIONS[key.value]}")'
        if isinstance(key, _Name) and key.value in VIRTUAL_KEY_CONSTANTS:
            return f"Input.is_key_pressed({VIRTUAL_KEY_CONSTANTS[key.value]})"
        raise GMLTranspileError(
            "GML API 'keyboard_check' currently supports mapped vk_* constants only; "
            f"tracked by #{descriptor.issue_number}."
        )

    if descriptor.lowering_kind == "method":
        scope = _emit_expression(args[0], local_names, scope_context=scope_context)[0]
        if scope == NAME_REPLACEMENTS["undefined"]:
            scope = scope_context.self_expression
        function_reference = _unwrap_grouped_expression(args[1])
        if (
            isinstance(function_reference, _Name)
            and function_reference.value not in local_names
            and function_reference.value in scope_context.asset_names
        ):
            function_value = (
                "GMRuntime.gml_script_get_callable("
                f"GMRuntime.gml_asset_get_index({json.dumps(function_reference.value)}))"
            )
        else:
            function_value = _emit_expression(
                args[1],
                local_names,
                scope_context=scope_context,
            )[0]
        return f"GMRuntime.{descriptor.lowering_target}({scope}, {function_value})"

    values = _emit_call_arguments(descriptor, args, local_names, scope_context)
    kind = descriptor.lowering_kind
    if kind == "runtime_platform_service_api":
        return (
            f"GMRuntime.gml_platform_service_call({json.dumps(descriptor.lowering_target)}, "
            f"{json.dumps(descriptor.name)}, [{', '.join(values)}])"
        )
    _apply_call_convention(descriptor, values, scope_context)
    return f"GMRuntime.{descriptor.lowering_target}({', '.join(values)})"


_ASSET_DOMAINS: dict[GMLFunctionLoweringKind, AssetLoweringDomain] = {
    "runtime": "script",
    "runtime_variadic_1": "script",
    "runtime_audio_api": "audio",
    "runtime_draw_api": "draw",
    "runtime_room_api": "room",
    "runtime_layer_api": "layer",
    "runtime_sequence_api": "sequence_timeline",
}


def _emit_call_arguments(
    descriptor: GMLFunctionDescriptor,
    args: tuple[_Expression, ...],
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> list[str]:
    """Choose each argument's conversion before emitting it once."""
    kind = descriptor.lowering_kind
    name = descriptor.name
    domain = _ASSET_DOMAINS.get(kind)
    assets: frozenset[int] = asset_argument_indices(name, domain) if domain else frozenset()
    selectors: frozenset[int] = frozenset()
    if kind in ("with_targets", "runtime_instance_keyword_first_arg"):
        selectors = frozenset({0})
    elif domain is None:
        selectors = _INSTANCE_SELECTOR_ARG_INDICES.get(name, _COLLISION_SELECTOR_ARG_INDICES.get(name, frozenset()))
        selectors = selectors.union(asset_argument_indices(name, "path"))

    values: list[str] = []
    for index, arg in enumerate(args):
        if index in selectors:
            values.append(emit_instance_keyword_argument(arg, local_names, scope_context))
        elif index in assets and (asset := _asset_reference(arg, scope_context)) is not None:
            # Resource APIs diagnose ambiguous globals. Script selectors prefer the asset.
            if domain != "script":
                _emit_expression(arg, local_names, scope_context=scope_context)
            values.append(asset)
        else:
            values.append(_emit_expression(arg, local_names, scope_context=scope_context)[0])
    return values


def _apply_call_convention(
    descriptor: GMLFunctionDescriptor, values: list[str], scope: ScopeContext,
) -> None:
    kind = descriptor.lowering_kind
    if kind in ("print", "runtime_variadic_1"):
        values[1:] = [f"[{', '.join(values[1:])}]"]
        if descriptor.name == "script_execute":
            values.extend((scope.self_expression, scope.other_expression))
    elif kind == "runtime_variadic_all":
        values[:] = [f"[{', '.join(values)}]"]
    elif kind in ("runtime_method_call", "runtime_call_scope", "runtime_array_sort", "runtime_array_foreach"):
        # Fill optional slots before the implicit self and other arguments.
        if kind == "runtime_method_call":
            values.extend(("null", "0", "null")[len(values) - 1:])
        elif kind == "runtime_array_foreach":
            values.extend(("0", "null")[len(values) - 2:])
        elif descriptor.name == "array_reduce" and len(values) == 2:
            values.append("null")
        values.extend((scope.self_expression, scope.other_expression))
    elif kind in (
        "runtime_collision_api", "runtime_prepend_self", "runtime_time_api", "runtime_motion_api", "runtime_path_api",
    ):
        values.insert(0, scope.self_expression)
    elif kind == "runtime_append_self":
        # After the required arguments, before any optional ones.
        values.insert(descriptor.min_args, scope.self_expression)
    elif not values and (kind == "runtime_self_default" or descriptor.name == "timeline_step"):
        values.append(scope.self_expression)


def emit_instance_keyword_argument(
    expr: GMLExpression,
    local_names: Iterable[str],
    scope_context: ScopeContext | None = None,
) -> str:
    scope_context = _normalize_scope_context(scope_context)
    legacy_keyword = _legacy_instance_keyword_value(expr)
    if legacy_keyword == -1:
        return scope_context.self_expression
    if legacy_keyword == -2:
        return scope_context.other_expression
    if legacy_keyword == -3:
        return "GMRuntime.gml_instance_all()"
    if legacy_keyword == -4:
        return "GMRuntime.gml_instance_noone()"
    asset = _asset_reference(expr, scope_context)
    return asset if asset is not None else _emit_expression(expr, local_names, scope_context=scope_context)[0]


def _asset_reference(expr: _Expression, scope: ScopeContext) -> str | None:
    ref = _unwrap_grouped_expression(expr)
    if isinstance(ref, _Name) and ref.value in scope.asset_names:
        return f"GMRuntime.gml_asset_get_index({json.dumps(ref.value)})"
    return None


def _legacy_instance_keyword_value(expr: _Expression) -> int | None:
    unwrapped_expr = _unwrap_grouped_expression(expr)
    if not isinstance(unwrapped_expr, _Unary) or unwrapped_expr.operator != "-":
        return None
    operand = _unwrap_grouped_expression(unwrapped_expr.operand)
    if not isinstance(operand, _NumberLiteral) or operand.is_float_like:
        return None
    try:
        value = int(operand.value, 0)
    except ValueError:
        return None
    if value in (1, 2, 3, 4):
        return -value
    return None


_BINARY_HELPERS = {
    **ARITHMETIC_RUNTIME_FUNCTIONS,
    **BITWISE_RUNTIME_FUNCTIONS,
    **COMPARISON_RUNTIME_FUNCTIONS,
    "/": "gml_div",
    "div": "gml_int_div",
}


def _emit_binary(expr: _Binary, local_names: Iterable[str], scope_context: ScopeContext) -> tuple[str, int]:
    # A left-associative sequence can be arbitrarily long even with no nesting in the source.
    chain = [expr]
    while isinstance(expr.left, _Binary):
        expr = expr.left
        chain.append(expr)
    result = _emit_expression(expr.left, local_names, scope_context=scope_context)
    for operation in reversed(chain):
        right = _emit_expression(operation.right, local_names, scope_context=scope_context)
        result = _combine_binary(operation, result, right)
    return result


def _combine_binary(expr: _Binary, lhs: tuple[str, int], rhs: tuple[str, int]) -> tuple[str, int]:
    left, left_precedence = lhs
    right, right_precedence = rhs
    operator = OPERATOR_REPLACEMENTS.get(expr.operator, expr.operator)
    if expr.operator in ("&&", "and", "||", "or", "^^"):
        if expr.operator == "^^":
            operator = "!="
        left = _truthy_text(expr.left, left)
        right = _truthy_text(expr.right, right)
        return f"{left} {operator} {right}", BINARY_PRECEDENCE[expr.operator]
    if expr.operator == "??":
        if right_precedence < TERNARY_PRECEDENCE:
            right = f"({right})"
        return f"{left} if not GMRuntime.gml_is_nullish({left}) else {right}", TERNARY_PRECEDENCE

    helper = _BINARY_HELPERS.get(expr.operator)
    if expr.operator in ("=", "==", "!=") and _needs_runtime_equality(expr):
        helper = "gml_ne" if expr.operator == "!=" else "gml_eq"
    if helper is not None:
        return f"GMRuntime.{helper}({left}, {right})", POSTFIX_PRECEDENCE

    precedence = BINARY_PRECEDENCE[expr.operator]
    if left_precedence < precedence:
        left = f"({left})"
    if right_precedence < precedence or (right_precedence == precedence and expr.operator not in RIGHT_ASSOCIATIVE):
        right = f"({right})"
    return f"{left} {operator} {right}", precedence


def _needs_runtime_equality(expr: _Expression) -> bool:
    pending = [expr]
    while pending:
        node = pending.pop()
        if isinstance(node, _Name) and node.value not in {"true", "false", "INF"}:
            # NaN, undefined, pointers and handles all need GameMaker comparison.
            return True
        if isinstance(node, (_ArrayLiteral, _StructLiteral, _FunctionLiteral, _Call, _NewCall)):
            return True
        if isinstance(node, (_Index, _StructAccess, _DSMapAccess, _DSListAccess, Member)):
            return True
        if isinstance(node, (_Grouped, _Unary, _Binary, _Ternary)):
            pending.extend(expression_children(node))
    return False


def emit_gml_truthy_expression(
    expr: GMLExpression,
    local_names: Iterable[str],
    scope_context: ScopeContext | None = None,
) -> str:
    text = _emit_expression(expr, local_names, scope_context=scope_context)[0]
    return _truthy_text(expr, text)


def _truthy_text(expr: _Expression, text: str) -> str:
    return text if _emits_boolean_result(expr) else _gml_bool_call(text)


def _emits_boolean_result(expr: _Expression) -> bool:
    expr = _unwrap_grouped_expression(expr)
    if isinstance(expr, _Name):
        return expr.value in ("true", "false")
    if isinstance(expr, _Unary):
        return expr.operator in ("!", "not")
    if isinstance(expr, _Binary):
        return expr.operator in BOOLEAN_RESULT_BINARY_OPERATORS
    if isinstance(expr, _Call) and isinstance(expr.callee, _Name):
        return expr.callee.value in BOOLEAN_RESULT_FUNCTIONS
    return False


def _gml_bool_call(expression: str) -> str:
    return f"GMRuntime.gml_bool({expression})"


def _emit_child(
    expr: _Expression,
    parent_precedence: int,
    *,
    local_names: Iterable[str],
    scope_context: ScopeContext,
) -> str:
    text, precedence = _emit_expression(expr, local_names, scope_context=scope_context)
    return f"({text})" if precedence < parent_precedence else text
