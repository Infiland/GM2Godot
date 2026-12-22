from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Callable, Iterable, Literal, Mapping, MutableMapping, MutableSet, TypeGuard

from .constants import (
    BUILTIN_ARRAY_VARIABLES,
    BUILTIN_GLOBAL_VARIABLES,
    BUILTIN_INSTANCE_VARIABLES,
    COMPOUND_RUNTIME_FUNCTIONS,
    GML_LITERAL_IDENTIFIERS,
)
from .expression_api import (
    emit_gml_expression,
    emit_instance_keyword_argument,
    name_resolves_to_global,
    parse_gml_expression,
    reject_constant_assignment_target_name,
    reject_constant_declaration_name,
    reject_enum_assignment_target,
    reject_readonly_builtin_assignment_target,
    transpile_gml_expression,
    uses_direct_builtin_instance_members,
    uses_direct_member_access,
)
from .expression_models import (
    ArrayRefAccess as _ArrayRefAccess,
    Call as _Call,
    DSGridAccess as _DSGridAccess,
    DSListAccess as _DSListAccess,
    DSMapAccess as _DSMapAccess,
    Expression as _Expression,
    Index as _Index,
    Member as _Member,
    Name as _Name,
    StructAccess as _StructAccess,
)
from .lexical_api import (
    is_plain_identifier,
    reject_asset_identifier_name,
    sanitize_gdscript_identifier,
    tokenize_gml_expression,
    validate_gml_identifier,
)
from .shared_models import (
    GMLTranspileError,
    IncrementDelta as _IncrementDelta,
    IncrementMode as _IncrementMode,
    ScopeContext as _ScopeContext,
    Token as _Token,
)
from .statement_models import ControlFlowCapture
from .utils import (
    cache_assignment_part,
    indent_lines,
    next_generated_name_from_counter,
    normalize_scope_context,
    split_assignment,
    split_top_level,
    unwrap_grouped_expression,
)

_MOTION_SYNCHRONIZED_BUILTINS = frozenset({"direction", "hspeed", "speed", "vspeed"})
# What a bare return (or an exit) inside a function gives: undefined, like
# a function whose body ends without a return. A bare GDScript return would
# give null, which is not a GML value.
_UNDEFINED_RETURN = "return GMRuntime.gml_undefined()"


def _is_alarm_array_access(
    expr: _Expression,
    local_names: Iterable[str] | None,
) -> TypeGuard[_Index]:
    local_name_set = frozenset(local_names or ())
    return (
        isinstance(expr, _Index)
        and isinstance(expr.target, _Name)
        and expr.target.value == "alarm"
        and expr.target.value not in local_name_set
    )


def _alarm_array_index(
    target_expr: _Index,
    local_names: Iterable[str],
    scope_context: _ScopeContext,
) -> str:
    return emit_gml_expression(
        target_expr.index,
        local_names,
        scope_context=scope_context,
    ).text


def _alarm_array_get(scope_context: _ScopeContext, index: str) -> str:
    return f"GMRuntime.gml_alarm_get({scope_context.self_expression}, {index})"


def _alarm_array_set(scope_context: _ScopeContext, index: str, value: str) -> str:
    return f"GMRuntime.gml_alarm_set({scope_context.self_expression}, {index}, {value})"


def transpile_statement(
    statement: str,
    local_names: MutableSet[str] | None = None,
    declared_local_names: MutableSet[str] | None = None,
    instance_variables: MutableSet[str] | None = None,
    loop_depth: int = 0,
    continue_depth: int = 0,
    return_depth: int = 0,
    finally_depth: int = 0,
    enum_values: MutableMapping[str, dict[str, int]] | None = None,
    enum_names: Iterable[str] | None = None,
    scope_context: _ScopeContext | None = None,
    inherited_event_call: str | None = None,
    macro_values: Mapping[str, str] | None = None,
    generated_counter: list[int] | None = None,
    control_flow_capture: ControlFlowCapture | None = None,
) -> list[str]:
    if not statement:
        return []
    emitter = _StatementEmitter(
        local_names if local_names is not None else set(),
        instance_variables, enum_values, enum_names, normalize_scope_context(scope_context),
        macro_values or {}, generated_counter if generated_counter is not None else [0],
    )
    control = emitter.control_flow(
        statement, loop_depth, continue_depth, return_depth, finally_depth, control_flow_capture,
    )
    if control is not None:
        return control
    inherited = _transpile_event_inherited_statement(statement, inherited_event_call)
    if inherited is not None:
        return inherited
    if statement.startswith("delete "):
        expr = emitter.parse_target(statement[7:].strip(), mode="statement")
        return _delete_target_lines(expr, emitter.local_names, emitter.scope)
    if statement.startswith("var "):
        declared: MutableSet[str] = declared_local_names if declared_local_names is not None else set()
        return emitter.declare(statement[4:].strip(), declared)
    if increment := _parse_increment_expression(statement):
        target, delta, _ = increment
        return emitter.increment(target, delta)
    if assignment := split_assignment(statement):
        return emitter.assign(*assignment)
    prelude, value = emitter.value(statement)
    return [*prelude, value]


@dataclass(frozen=True)
class _StatementEmitter:
    """Share name bindings and the temporary counter through nested expressions."""

    local_names: MutableSet[str]
    instance_variables: MutableSet[str] | None
    enum_values: MutableMapping[str, dict[str, int]] | None
    enum_names: Iterable[str] | None
    scope: _ScopeContext
    macros: Mapping[str, str]
    counter: list[int]

    def control_flow(
        self, statement: str, loop_depth: int, continue_depth: int, return_depth: int,
        finally_depth: int, capture: ControlFlowCapture | None,
    ) -> list[str] | None:
        if statement == "return" or statement.startswith("return "):
            _reject_finally_control_flow(finally_depth)
            if return_depth <= 0:
                raise GMLTranspileError("return used outside a function or method")
            prelude: list[str] = []
            value = "GMRuntime.gml_undefined()"
            if statement != "return":
                prelude, value = self.value(statement[7:].strip())
            if capture is not None and capture.capture_return:
                return [*prelude, *_captured_control_flow_lines(capture, "return", value)]
            return [*prelude, f"return {value}"]
        if statement in ("break", "continue"):
            _reject_finally_control_flow(finally_depth)
            depth = loop_depth if statement == "break" else continue_depth
            if depth <= 0:
                raise GMLTranspileError(f"{statement} used outside a loop")
            if capture is not None and _capture_handles_kind(capture, statement):
                captured_depth = capture.loop_depth if statement == "break" else capture.continue_depth
                if depth == captured_depth:
                    return _captured_control_flow_lines(capture, statement)
            return [statement]
        if statement == "exit":
            _reject_finally_control_flow(finally_depth)
            if capture is not None and capture.capture_exit:
                return _captured_control_flow_lines(capture, "exit")
            return [_UNDEFINED_RETURN if return_depth > 0 else "return"]
        if statement == "throw":
            raise GMLTranspileError("throw requires an expression")
        if statement.startswith("throw "):
            prelude, value = self.value(statement[6:].strip())
            thrown = f"GMRuntime.gml_throw({value})"
            if capture is not None and capture.capture_throw:
                return [*prelude, *_captured_control_flow_lines(capture, "throw", thrown)]
            if return_depth > 0:
                return [*prelude, f"return {thrown}"]
            return [*prelude, thrown, "return"]
        return None

    def declare(self, statement: str, declared: MutableSet[str]) -> list[str]:
        lines: list[str] = []
        enum_names = frozenset(self.enum_names or ())
        for declaration in split_top_level(statement, ","):
            declaration = declaration.strip()
            if not declaration:
                continue
            assignment = split_assignment(declaration)
            if assignment is not None and assignment[1] not in ("=", ":="):
                raise GMLTranspileError("Variable declarations only support simple assignments")
            name = declaration if assignment is None else assignment[0].strip()
            validate_gml_identifier(name)
            reject_asset_identifier_name(name, self.scope)
            reject_constant_declaration_name(name, self.macros.keys())
            if name in enum_names:
                raise GMLTranspileError("Cannot redeclare enum")
            value = "GMRuntime.gml_undefined()"
            if assignment is not None:
                prelude, value = self.assignment_value(assignment[2])
                lines.extend(prelude)
            prefix = "" if name in declared else "var "
            lines.append(f"{prefix}{sanitize_gdscript_identifier(name)} = {value}")
            self.local_names.add(name)
            declared.add(name)
        return lines

    def value(self, source: str) -> tuple[list[str], str]:
        prelude, source = self.lower_mutations(source)
        return prelude, transpile_gml_expression(
            source, self.local_names, self.enum_values, self.enum_names,
            scope_context=self.scope, macro_values=self.macros,
        )

    def lower_mutations(self, source: str) -> tuple[list[str], str]:
        prelude: list[str] = []
        while mutation := _find_next_mutation_expression(source):
            start, end, target, delta, mode = mutation
            lines, replacement = self.increment_value(target, delta, mode)
            prelude.extend(lines)
            source = source[:start] + replacement + source[end:]
        return prelude, source

    def parse_target(
        self, source: str, *, mode: Literal["expression", "statement", "increment"],
    ) -> _Expression:
        reject_constant_assignment_target_name(source, self.macros.keys())
        expr = parse_gml_expression(
            source, self.enum_values, self.enum_names, macro_values=self.macros, scope_context=self.scope,
        )
        if mode == "expression":
            expr = unwrap_grouped_expression(expr)
        reject_enum_assignment_target(expr, self.enum_names)
        if mode == "increment" and not _is_increment_target_expression(expr):
            raise GMLTranspileError("Increment target must be assignable")
        reject_readonly_builtin_assignment_target(expr, self.local_names)
        if isinstance(expr, _Name):
            reject_asset_identifier_name(expr.value, self.scope)
        return expr

    def increment(self, target: str, delta: _IncrementDelta) -> list[str]:
        expr = self.parse_target(target, mode="increment")
        prelude: list[str] = []
        destination = _assignment_target(
            target, expr, self.local_names, self.instance_variables, self.scope, self.counter, prelude, mode="increment",
        )
        return _assignment_lines(destination, "+=" if delta > 0 else "-=", "1", prelude, [], self.counter)

    def increment_value(
        self, target: str, delta: _IncrementDelta, mode: _IncrementMode,
    ) -> tuple[list[str], str]:
        expr = self.parse_target(target, mode="expression")
        if not _is_increment_target_expression(expr):
            raise GMLTranspileError("Increment expression target must be assignable")
        prelude: list[str] = []
        destination = _assignment_target(
            target, expr, self.local_names, self.instance_variables, self.scope, self.counter, prelude,
        )
        helper = "gml_add" if delta > 0 else "gml_sub"
        result = _next_expression_generated_name(self.counter, "_gm2gd_mutation_value", self.local_names)
        if mode == "postfix":
            return [
                *prelude,
                f"var {result} = {destination.read}",
                *destination.write(f"GMRuntime.{helper}({result}, 1)"),
            ], result
        return [
            *prelude,
            f"var {result} = GMRuntime.{helper}({destination.read}, 1)",
            *destination.write(result),
        ], result

    def assign(self, target: str, operator: str, value: str) -> list[str]:
        prelude: list[str] = []
        if _has_postincrement_index(target):
            prelude, target = self.lower_mutations(target)
        if split_assignment(value) is not None:
            if operator not in ("=", ":="):
                raise GMLTranspileError("Chained compound assignments are not supported")
            lines, _ = self.assignment_value(f"{target} {operator} {value}", result_required=False)
            return [*prelude, *lines]
        increment = _parse_increment_expression(value)
        if operator in ("=", ":=") and increment is not None:
            return [*prelude, *self.assign_increment(target, *increment)]

        expr = self.parse_target(target, mode="statement")
        rhs_lines, value = self.value(value)
        if operator != "??=":
            prelude.extend(rhs_lines)
        destination = _assignment_target(
            target, expr, self.local_names, self.instance_variables, self.scope, self.counter,
            prelude, mode="statement", cache=operator not in ("=", ":="),
        )
        return _assignment_lines(destination, operator, value, prelude, rhs_lines, self.counter)

    def assign_increment(
        self, target: str, source: str, delta: _IncrementDelta, mode: _IncrementMode,
    ) -> list[str]:
        expr = parse_gml_expression(
            source, self.enum_values, self.enum_names, macro_values=self.macros, scope_context=self.scope,
        )
        if not _is_increment_target_expression(expr):
            raise GMLTranspileError("Increment expression target must be assignable")
        value = emit_gml_expression(expr, self.local_names, scope_context=self.scope).text
        lines: list[str] = []
        if mode == "postfix":
            previous = next_generated_name_from_counter(self.counter, "_gml_increment_value")
            lines.append(f"var {previous} = {value}")
            self.local_names.add(previous)
            value = previous
        lines.extend(self.increment(source, delta))
        destination = _assignment_target(
            target, self.parse_target(target, mode="statement"), self.local_names, self.instance_variables,
            self.scope, self.counter, lines, mode="emitted", cache=False,
        )
        return [*lines, *destination.write(value)]

    def assignment_value(self, source: str, *, result_required: bool = True) -> tuple[list[str], str]:
        assignment = split_assignment(source)
        if assignment is None:
            return self.value(source)

        target, operator, value = assignment
        expr = self.parse_target(target, mode="expression")
        prelude: list[str] = []
        destination = _assignment_target(
            target, expr, self.local_names, self.instance_variables, self.scope, self.counter, prelude,
        )

        # Reserve the result before lowering a lazy RHS, afterwards for all other operators.
        def result_variable() -> str:
            name = next_generated_name_from_counter(self.counter, "_gml_assignment_value")
            self.local_names.add(name)
            return name

        result = result_variable() if operator == "??=" else None
        rhs_lines, rhs_value = self.assignment_value(value)
        if result is not None:
            return [
                *prelude,
                f"var {result} = {destination.read}",
                f"if GMRuntime.gml_is_nullish({result}):",
                *indent_lines([*rhs_lines, f"{result} = {rhs_value}", *destination.write(result)]),
            ], result

        if operator in ("=", ":="):
            if not result_required:
                return [*prelude, *rhs_lines, *destination.write(rhs_value)], rhs_value
        elif operator in COMPOUND_RUNTIME_FUNCTIONS:
            helper = COMPOUND_RUNTIME_FUNCTIONS[operator]
            rhs_value = f"GMRuntime.{helper}({destination.read}, {rhs_value})"
        else:
            raise GMLTranspileError("Unsupported assignment expression operator")
        result = result_variable()
        return [
            *prelude, *rhs_lines,
            f"var {result} = {rhs_value}",
            *destination.write(result),
        ], result


def _reject_finally_control_flow(finally_depth: int) -> None:
    if finally_depth > 0:
        raise GMLTranspileError("break, continue, exit, and return are not allowed inside finally")


def _delete_target_lines(
    target_expr: _Expression,
    local_names: Iterable[str],
    scope_context: _ScopeContext,
) -> list[str]:
    def emit(expr: _Expression) -> str:
        return emit_gml_expression(expr, local_names, scope_context=scope_context).text

    if isinstance(target_expr, _Name):
        struct = _static_scope_assignment_parts(target_expr, scope_context)
        if struct is None:
            struct = _global_scope_assignment_parts(target_expr, local_names, scope_context)
        if struct is not None:
            owner, name = struct
            return [f"GMRuntime.gml_struct_set({owner}, {name}, GMRuntime.gml_undefined())"]
        instance = _instance_assignment_parts(target_expr, local_names, scope_context)
        if instance is not None:
            owner, name = instance
            return [f"GMRuntime.gml_variable_instance_set({owner}, {name}, GMRuntime.gml_undefined())"]
        return [f"{emit(target_expr)} = GMRuntime.gml_undefined()"]
    if isinstance(target_expr, _Member):
        return [f"GMRuntime.gml_struct_remove({emit(target_expr.target)}, {json.dumps(target_expr.member)})"]
    if isinstance(target_expr, _StructAccess):
        return [f"GMRuntime.gml_struct_remove({emit(target_expr.target)}, {emit(target_expr.key)})"]
    if isinstance(target_expr, _Index | _ArrayRefAccess):
        return [f"GMRuntime.gml_array_delete({emit(target_expr.target)}, {emit(target_expr.index)}, 1)"]
    if isinstance(target_expr, _DSMapAccess):
        return [f"GMRuntime.gml_ds_map_delete({emit(target_expr.target)}, {emit(target_expr.key)})"]
    if isinstance(target_expr, _DSListAccess):
        return [f"GMRuntime.gml_ds_list_delete({emit(target_expr.target)}, {emit(target_expr.index)})"]
    if isinstance(target_expr, _DSGridAccess):
        raise GMLTranspileError("delete does not support DS grid accessors")
    raise GMLTranspileError("delete can only be used with variables")


def _captured_control_flow_lines(
    capture: ControlFlowCapture,
    kind: str,
    value: str = "GMRuntime.gml_undefined()",
) -> list[str]:
    return [
        f'{capture.variable_name} = {{"kind": {json.dumps(kind)}, "value": {value}}}',
        "break",
    ]


def control_flow_dispatch_lines(
    control_name: str,
    source_capture: ControlFlowCapture,
    parent_capture: ControlFlowCapture | None = None,
    *,
    return_value_allowed: bool = True,
) -> list[str]:
    lines: list[str] = []
    for kind in ("return", "exit", "break", "continue", "throw"):
        if not _capture_handles_kind(source_capture, kind):
            continue
        lines.append(
            f"if not GMRuntime.is_undefined({control_name}) and "
            f'{control_name}["kind"] == {json.dumps(kind)}:'
        )
        if parent_capture is not None and _capture_handles_kind(parent_capture, kind):
            lines.extend(
                indent_lines(
                    _captured_control_flow_lines(
                        parent_capture,
                        kind,
                        f'{control_name}["value"]',
                    )
                )
            )
            continue
        if kind == "return":
            lines.append(
                f'\treturn {control_name}["value"]'
                if return_value_allowed
                else "\treturn"
            )
        elif kind == "exit":
            lines.append(f"\t{_UNDEFINED_RETURN}" if return_value_allowed else "\treturn")
        elif kind == "break":
            lines.append("\tbreak")
        elif kind == "continue":
            lines.append("\tcontinue")
        elif kind == "throw":
            lines.append(
                f'\treturn {control_name}["value"]'
                if return_value_allowed
                else "\treturn"
            )
    return lines


def _capture_handles_kind(capture: ControlFlowCapture, kind: str) -> bool:
    if kind == "return":
        return capture.capture_return
    if kind == "exit":
        return capture.capture_exit
    if kind == "throw":
        return capture.capture_throw
    if kind == "break":
        return capture.capture_break
    if kind == "continue":
        return capture.capture_continue
    return False


def _nullish_assignment_lines(
    prelude_lines: Iterable[str],
    current_value: str,
    value_prelude_lines: Iterable[str],
    assignment_lines: Iterable[str],
) -> list[str]:
    return [
        *prelude_lines,
        f"if GMRuntime.gml_is_nullish({current_value}):",
        *indent_lines(value_prelude_lines),
        *indent_lines(assignment_lines),
    ]


def _transpile_event_inherited_statement(
    statement: str,
    inherited_event_call: str | None,
) -> list[str] | None:
    if not statement.strip().startswith("event_inherited"):
        return None

    expr = parse_gml_expression(statement)
    expr = unwrap_grouped_expression(expr)
    if not (
        isinstance(expr, _Call)
        and isinstance(expr.callee, _Name)
        and expr.callee.value == "event_inherited"
    ):
        return None

    if expr.args:
        raise GMLTranspileError("event_inherited does not accept arguments")

    if inherited_event_call is None:
        return ["pass"]
    return [inherited_event_call]


def _instance_assignment_parts(
    target_expr: _Expression,
    local_names: Iterable[str],
    scope_context: _ScopeContext | None = None,
) -> tuple[str, str] | None:
    scope_context = normalize_scope_context(scope_context)
    if not isinstance(target_expr, _Name):
        return None

    name = target_expr.value
    if (
        name in local_names
        or name in scope_context.direct_instance_names
        or name in GML_LITERAL_IDENTIFIERS
        or name in BUILTIN_ARRAY_VARIABLES
        or name in BUILTIN_GLOBAL_VARIABLES
        or (
            name in BUILTIN_INSTANCE_VARIABLES
            and uses_direct_builtin_instance_members(scope_context)
        )
        or not is_plain_identifier(name)
    ):
        return None
    if name in scope_context.dynamic_instance_names:
        return scope_context.self_expression, json.dumps(name)
    if scope_context.instance_target is not None:
        return scope_context.instance_target, json.dumps(name)
    return None


def _motion_assignment_parts(
    target_expr: _Expression,
    local_names: Iterable[str],
    scope_context: _ScopeContext | None = None,
) -> tuple[str, str] | None:
    scope_context = normalize_scope_context(scope_context)
    if not isinstance(target_expr, _Name):
        return None
    name = target_expr.value
    if name in local_names or name not in _MOTION_SYNCHRONIZED_BUILTINS:
        return None
    instance_target = scope_context.instance_target or scope_context.self_expression
    return instance_target, name


def _motion_current_value(
    instance_target: str,
    member_name: str,
    scope_context: _ScopeContext | None = None,
) -> str:
    scope_context = normalize_scope_context(scope_context)
    if scope_context.instance_target is not None:
        return f"GMRuntime.gml_variable_instance_get({instance_target}, {json.dumps(member_name)})"
    return sanitize_gdscript_identifier(member_name)


def _static_scope_assignment_parts(
    target_expr: _Expression,
    scope_context: _ScopeContext | None = None,
) -> tuple[str, str] | None:
    scope_context = normalize_scope_context(scope_context)
    if scope_context.static_scope is None or not isinstance(target_expr, _Name):
        return None
    name = target_expr.value
    if name not in scope_context.static_names:
        return None
    return scope_context.static_scope, json.dumps(name)


def _global_scope_assignment_parts(
    target_expr: _Expression,
    local_names: Iterable[str],
    scope_context: _ScopeContext | None = None,
) -> tuple[str, str] | None:
    scope_context = normalize_scope_context(scope_context)
    if not isinstance(target_expr, _Name):
        return None
    name = target_expr.value
    if name in BUILTIN_GLOBAL_VARIABLES and name not in local_names:
        return "GMRuntime.gml_global_scope()", json.dumps(name)
    if not name_resolves_to_global(name, local_names, scope_context):
        return None
    return "GMRuntime.gml_global_scope()", json.dumps(name)


# Global built-ins the runtime owns: they are read and assigned through
# GMRuntime.gml_builtin_global and gml_builtin_global_set, not the global
# struct (room_speed is the game speed).
_RUNTIME_OWNED_GLOBAL_VARIABLES = frozenset({"room_speed"})


def _global_scope_read(global_scope: str, member_name: str) -> str:
    if json.loads(member_name) in _RUNTIME_OWNED_GLOBAL_VARIABLES:
        return f"GMRuntime.gml_builtin_global({member_name})"
    return f"GMRuntime.gml_struct_get({global_scope}, {member_name})"


def _global_scope_write(global_scope: str, member_name: str, value: str) -> str:
    if json.loads(member_name) in _RUNTIME_OWNED_GLOBAL_VARIABLES:
        return f"GMRuntime.gml_builtin_global_set({member_name}, {value})"
    return f"GMRuntime.gml_struct_set({global_scope}, {member_name}, {value})"


def _record_instance_assignment(
    target: str,
    local_names: Iterable[str],
    instance_variables: MutableSet[str] | None,
) -> None:
    if instance_variables is None:
        return

    tokens = tokenize_gml_expression(target.strip())
    if len(tokens) >= 4 and tokens[0].kind == "IDENT" and tokens[1].value == "[":
        name = tokens[0].value
        if name not in local_names and name not in BUILTIN_INSTANCE_VARIABLES:
            instance_variables.add(name)
        return

    if len(tokens) != 2 or tokens[0].kind != "IDENT" or tokens[1].kind != "EOF":
        return

    name = tokens[0].value
    if name in local_names or name in BUILTIN_INSTANCE_VARIABLES:
        return
    instance_variables.add(name)


def _parse_increment_expression(statement: str) -> tuple[str, _IncrementDelta, _IncrementMode] | None:
    stripped = statement.strip()
    mode: _IncrementMode
    if stripped.endswith(("++", "--")):
        target, operator, mode = stripped[:-2].strip(), stripped[-2:], "postfix"
    elif stripped.startswith(("++", "--")):
        target, operator, mode = stripped[2:].strip(), stripped[:2], "prefix"
    else:
        return None
    if split_assignment(target) is not None:
        return None
    return target, 1 if operator == "++" else -1, mode


def _is_increment_target_expression(expr: _Expression) -> bool:
    return isinstance(
        expr,
        _Name
        | _Index
        | _ArrayRefAccess
        | _Member
        | _StructAccess
        | _DSMapAccess
        | _DSListAccess
        | _DSGridAccess,
    )


def _has_postincrement_index(target: str) -> bool:
    tokens = [token for token in tokenize_gml_expression(target) if token.kind != "EOF"]
    if len(tokens) == 5:
        base, opener, index, increment, closer = tokens
    elif len(tokens) == 6 and tokens[2].value == "@":
        base, opener, _array_reference, index, increment, closer = tokens
    else:
        return False
    return (
        base.kind == "IDENT"
        and opener.value == "["
        and index.kind == "IDENT"
        and increment.value == "++"
        and closer.value == "]"
    )


def _function_literal_token_indices(tokens: list[_Token]) -> set[int]:
    # A ++ or -- inside a function literal belongs to that function's body,
    # which runs when the function is called, not where it is declared; the
    # function literal's own parse lowers it.
    indices: set[int] = set()
    index = 0
    while index < len(tokens):
        if tokens[index].kind == "IDENT" and tokens[index].value == "function":
            end = _function_literal_end(tokens, index)
            indices.update(range(index, end))
            index = end
            continue
        index += 1
    return indices


def _function_literal_end(tokens: list[_Token], start: int) -> int:
    depth = 0
    for index in range(start, len(tokens)):
        if tokens[index].value == "{":
            depth += 1
        elif tokens[index].value == "}":
            depth -= 1
            if depth == 0:
                return index + 1
    return len(tokens)


def _find_next_mutation_expression(
    source: str,
) -> tuple[int, int, str, _IncrementDelta, _IncrementMode] | None:
    tokens = [token for token in tokenize_gml_expression(source) if token.kind != "EOF"]
    function_literal_indices = _function_literal_token_indices(tokens)
    for index, token in enumerate(tokens):
        if token.value not in ("++", "--") or index in function_literal_indices:
            continue

        delta: _IncrementDelta = 1 if token.value == "++" else -1
        previous_token_can_end_expression = (
            index > 0 and _token_can_end_expression(tokens[index - 1])
        )
        if not previous_token_can_end_expression:
            target_end = _read_postfix_target_end(tokens, index + 1)
            if target_end is None:
                raise GMLTranspileError("Increment expression target must be assignable")
            source_end = _token_end(tokens[target_end - 1])
            target_source = source[tokens[index + 1].index:source_end].strip()
            return token.index, source_end, target_source, delta, "prefix"

        target_start = _find_postfix_target_start(tokens, index)
        if target_start is None:
            raise GMLTranspileError("Increment expression target must be assignable")
        return (
            tokens[target_start].index,
            _token_end(token),
            source[tokens[target_start].index:token.index].strip(),
            delta,
            "postfix",
        )

    return None


def _token_can_end_expression(token: _Token) -> bool:
    return token.kind in ("IDENT", "NUMBER", "STRING") or token.value in ")]}"


def _find_postfix_target_start(tokens: list[_Token], operator_index: int) -> int | None:
    valid_starts: list[int] = []
    for start in range(operator_index):
        target_end = _read_postfix_target_end(tokens, start)
        if target_end == operator_index:
            valid_starts.append(start)
    if not valid_starts:
        return None
    return min(valid_starts)


def _read_postfix_target_end(tokens: list[_Token], start: int) -> int | None:
    end = _read_primary_target_end(tokens, start)
    if end is None:
        return None

    while end < len(tokens):
        token = tokens[end]
        if token.value in ("(", "["):
            balanced_end = _read_balanced_token_end(tokens, end)
            if balanced_end is None:
                return None
            end = balanced_end
            continue
        if token.value == ".":
            if end + 1 >= len(tokens) or tokens[end + 1].kind != "IDENT":
                return None
            end += 2
            continue
        break

    return end


def _read_primary_target_end(tokens: list[_Token], start: int) -> int | None:
    if start >= len(tokens):
        return None
    token = tokens[start]
    if token.kind in ("IDENT", "NUMBER", "STRING"):
        return start + 1
    if token.value in ("(", "[", "{"):
        return _read_balanced_token_end(tokens, start)
    return None


def _read_balanced_token_end(tokens: list[_Token], start: int) -> int | None:
    opener = tokens[start].value
    closer = {"(": ")", "[": "]", "{": "}"}.get(opener)
    if closer is None:
        return None

    depth = 0
    for index in range(start, len(tokens)):
        value = tokens[index].value
        if value == opener:
            depth += 1
        elif value == closer:
            depth -= 1
            if depth == 0:
                return index + 1
    return None


def _token_end(token: _Token) -> int:
    return token.index + len(token.value)


def _next_expression_generated_name(
    generated_counter: list[int],
    prefix: str,
    local_names: MutableSet[str],
) -> str:
    while True:
        candidate = next_generated_name_from_counter(generated_counter, prefix)
        if candidate not in local_names:
            local_names.add(candidate)
            return candidate


@dataclass(frozen=True)
class _AssignmentTarget:
    read: str
    write: Callable[[str], list[str]]
    # Statement updates on a selector must run for each matching instance.
    selector_args: str | None = None


def _runtime_target(reader: str, writer: str, args: str) -> _AssignmentTarget:
    return _AssignmentTarget(
        f"GMRuntime.{reader}({args})",
        lambda value: [f"GMRuntime.{writer}({args}, {value})"],
    )


def _named_assignment_target(
    expr: _Expression, local_names: Iterable[str], scope: _ScopeContext,
) -> _AssignmentTarget | None:
    if static := _static_scope_assignment_parts(expr, scope):
        return _runtime_target("gml_struct_get", "gml_struct_set", ", ".join(static))
    if global_target := _global_scope_assignment_parts(expr, local_names, scope):
        global_scope, name = global_target
        return _AssignmentTarget(
            _global_scope_read(global_scope, name),
            lambda value: [_global_scope_write(global_scope, name, value)],
        )
    if motion := _motion_assignment_parts(expr, local_names, scope):
        instance, member = motion
        return _AssignmentTarget(
            _motion_current_value(instance, member, scope),
            lambda value: [f"GMRuntime.gml_motion_set_{member}({instance}, {value})"],
        )
    instance_target = _instance_assignment_parts(expr, local_names, scope)
    if instance_target is not None:
        return _runtime_target("gml_variable_instance_get", "gml_variable_instance_set", ", ".join(instance_target))
    return None


def _collection_target(
    expr: _Expression,
    local_names: MutableSet[str],
    scope: _ScopeContext,
    generated_counter: list[int],
    prelude: list[str],
    *,
    cache: bool,
) -> _AssignmentTarget | None:
    """Cache only the operands shared by a read and a write, in source order."""
    def part(node: _Expression, prefix: str, *, selector: bool = False) -> str:
        if selector:
            text = emit_instance_keyword_argument(node, local_names, scope_context=scope)
        else:
            text = emit_gml_expression(node, local_names, scope_context=scope).text
        if not cache:
            return text
        return cache_assignment_part(prelude, node, text, generated_counter, prefix)

    if isinstance(expr, _Index | _ArrayRefAccess):
        array = part(expr.target, "_gml_array_target")
        index = part(expr.index, "_gml_array_index")
        return _runtime_target("gml_array_get", "gml_array_set", f"{array}, {index}")
    if isinstance(expr, _DSMapAccess):
        container = part(expr.target, "_gml_map_target")
        key = part(expr.key, "_gml_map_key")
        return _runtime_target("gml_ds_map_find_value", "gml_ds_map_set", f"{container}, {key}")
    if isinstance(expr, _DSListAccess):
        container = part(expr.target, "_gml_list_target")
        index = part(expr.index, "_gml_list_index")
        return _runtime_target("gml_ds_list_find_value", "gml_ds_list_set", f"{container}, {index}")
    if isinstance(expr, _DSGridAccess):
        container = part(expr.target, "_gml_grid_target")
        x = part(expr.x_index, "_gml_grid_x")
        y = part(expr.y_index, "_gml_grid_y")
        return _runtime_target("gml_ds_grid_get", "gml_ds_grid_set", f"{container}, {x}, {y}")
    if isinstance(expr, _StructAccess):
        container = part(expr.target, "_gml_struct_target")
        key = part(expr.key, "_gml_struct_key")
        return _runtime_target("gml_struct_get", "gml_struct_set", f"{container}, {key}")
    if isinstance(expr, _Member) and not uses_direct_member_access(expr, scope_context=scope):
        container = part(expr.target, "_gml_selector_target", selector=True)
        args = f"{container}, {json.dumps(expr.member)}"
        return _AssignmentTarget(
            f"GMRuntime.gml_selector_get({args})",
            lambda value: [f"GMRuntime.gml_selector_set({args}, {value})"],
            selector_args=args,
        )
    return None


def _assignment_target(
    target_source: str,
    target_expr: _Expression,
    local_names: MutableSet[str],
    instance_variables: MutableSet[str] | None,
    scope_context: _ScopeContext,
    generated_counter: list[int],
    prelude_lines: list[str],
    *,
    mode: Literal["expression", "statement", "increment", "emitted"] = "expression",
    cache: bool = True,
) -> _AssignmentTarget:
    named = _named_assignment_target(target_expr, local_names, scope_context)
    if named is not None:
        return named
    if _is_alarm_array_access(target_expr, local_names):
        index = _alarm_array_index(target_expr, local_names, scope_context)
        if cache:
            index = cache_assignment_part(
                prelude_lines, target_expr.index, index, generated_counter, "_gml_alarm_index",
            )
        return _AssignmentTarget(
            _alarm_array_get(scope_context, index),
            lambda value: [_alarm_array_set(scope_context, index, value)],
        )

    if mode != "increment":
        _record_instance_assignment(target_source, local_names, instance_variables)
    if mode in ("statement", "emitted") and isinstance(target_expr, _Index | _ArrayRefAccess):
        if isinstance(target_expr.target, _Member | _StructAccess):
            return _member_backed_array_target(
                target_expr, local_names, instance_variables, scope_context, generated_counter, prelude_lines,
            )

    # Ordinary statements validate the entire LHS before lowering its operands.
    emitted = None
    if mode == "statement":
        emitted = emit_gml_expression(target_expr, local_names, scope_context=scope_context).text
    collection = _collection_target(
        target_expr, local_names, scope_context, generated_counter, prelude_lines, cache=cache,
    )
    if collection is not None:
        return collection
    if mode == "expression" and not isinstance(target_expr, _Name | _Member):
        raise GMLTranspileError("Assignment target must be assignable")
    if emitted is None:
        emitted = emit_gml_expression(target_expr, local_names, scope_context=scope_context).text
    return _AssignmentTarget(emitted, lambda value: [f"{emitted} = {value}"])


def _member_backed_array_target(
    expr: _Index | _ArrayRefAccess,
    local_names: MutableSet[str],
    instance_variables: MutableSet[str] | None,
    scope: _ScopeContext,
    generated_counter: list[int],
    prelude: list[str],
) -> _AssignmentTarget:
    # Materialize undefined arrays and write the updated array back to its owner.
    owner = _assignment_target("", expr.target, local_names, instance_variables, scope, generated_counter, prelude)
    index = emit_gml_expression(expr.index, local_names, scope_context=scope).text
    index = cache_assignment_part(prelude, expr.index, index, generated_counter, "_gml_array_index")
    array = next_generated_name_from_counter(generated_counter, "_gml_array_target")
    prelude.extend([
        f"var {array} = {owner.read}",
        f"if GMRuntime.is_undefined({array}):",
        f"\t{array} = []",
    ])
    return _AssignmentTarget(
        f"GMRuntime.gml_array_get({array}, {index})",
        lambda value: [f"GMRuntime.gml_array_set({array}, {index}, {value})", *owner.write(array)],
    )


def _assignment_lines(
    target: _AssignmentTarget,
    operator: str,
    value: str,
    prelude: list[str],
    value_prelude: list[str],
    generated_counter: list[int],
) -> list[str]:
    if operator in ("=", ":="):
        return [*prelude, *target.write(value)]

    current = target.read
    args = target.selector_args
    if operator == "??=":
        if args is not None:
            if not value_prelude:
                return [*prelude, f"GMRuntime.gml_selector_set_if_nullish({args}, func(): return {value})"]
            current = next_generated_name_from_counter(generated_counter, "_gml_selector_value")
            prelude.append(f"var {current} = {target.read}")
        return _nullish_assignment_lines(prelude, current, value_prelude, target.write(value))

    helper = COMPOUND_RUNTIME_FUNCTIONS[operator]
    if args is not None:
        current = next_generated_name_from_counter(generated_counter, "_gml_selector_value")
        return [
            *prelude,
            f"GMRuntime.gml_selector_update({args}, func({current}): return GMRuntime.{helper}({current}, {value}))",
        ]
    return [*prelude, *target.write(f"GMRuntime.{helper}({current}, {value})")]
