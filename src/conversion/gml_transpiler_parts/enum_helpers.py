from __future__ import annotations

from typing import Iterable, Mapping

from .constants import GML_BUILTIN_CONSTANT_IDENTIFIERS, READ_ONLY_BUILTIN_VARIABLES
from .expression_models import (
    Binary as _Binary,
    Call as _Call,
    DSListAccess as _DSListAccess,
    DSMapAccess as _DSMapAccess,
    EnumMember as _EnumMember,
    GMLExpression,
    Index as _Index,
    Member as _Member,
    Name as _Name,
    NumberLiteral as _NumberLiteral,
    StructAccess as _StructAccess,
    Unary as _Unary,
)
from .expression_parser import parse_gml_expression as _parse_gml_expression
from .expression_walk import walk_expression
from .lexical_api import tokenize_gml_expression
from .shared_models import (
    GMLTranspileError,
    Token,
)
from .utils import (
    normalize_local_names as _normalize_local_names,
    tokens_to_source as _tokens_to_source,
    unwrap_grouped_expression as _unwrap_grouped_expression,
    wrap_int64 as _wrap_int64,
)


def evaluate_enum_value_tokens(
    tokens: Iterable[Token],
    enum_values: Mapping[str, Mapping[str, int]],
    current_enum_values: Mapping[str, int],
    macro_values: Mapping[str, str] | None = None,
) -> int:
    source = _tokens_to_source(tokens)
    value = _evaluate_enum_expression(
        _parse_gml_expression(source, macro_values=macro_values),
        enum_values,
        current_enum_values,
    )
    if value is None:
        raise GMLTranspileError("Enum values must be integer compile-time constants")
    return value


def _evaluate_enum_expression(
    expr: GMLExpression,
    enum_values: Mapping[str, Mapping[str, int]],
    current_enum_values: Mapping[str, int],
) -> int | None:
    expr = _unwrap_grouped_expression(expr)
    if isinstance(expr, _NumberLiteral):
        return _parse_enum_int_literal(expr)
    if isinstance(expr, _EnumMember):
        return expr.value
    if isinstance(expr, _Name):
        if expr.value in ("true", "false"):
            return int(expr.value == "true")
        return current_enum_values.get(expr.value)
    if isinstance(expr, _Member) and isinstance(expr.target, _Name):
        members = enum_values.get(expr.target.value)
        return members.get(expr.member) if members is not None else None
    if isinstance(expr, _Unary):
        operand = _evaluate_enum_expression(expr.operand, enum_values, current_enum_values)
        return _evaluate_enum_unary(expr.operator, operand)
    if isinstance(expr, _Binary):
        left = _evaluate_enum_expression(expr.left, enum_values, current_enum_values)
        right = _evaluate_enum_expression(expr.right, enum_values, current_enum_values)
        if left is None or right is None:
            return None
        return _evaluate_enum_binary(expr.operator, left, right)
    if isinstance(expr, _Call) and isinstance(expr.callee, _Name):
        args: list[int] = []
        for arg in expr.args:
            value = _evaluate_enum_expression(arg, enum_values, current_enum_values)
            if value is None:
                return None
            args.append(value)
        return _evaluate_enum_call(expr.callee.value, args)
    return None


def _evaluate_enum_unary(operator: str, operand: int | None) -> int | None:
    if operand is None or operator == "+":
        return operand
    if operator == "-":
        return _wrap_int64(-operand)
    if operator == "~":
        return ~operand
    return None


def _parse_enum_int_literal(expr: _NumberLiteral) -> int | None:
    if expr.is_float_like:
        return None
    try:
        # A hex or binary literal of 2^63 or more is the int64 with that bit
        # pattern, as it is in the generated code.
        return _wrap_int64(int(expr.value, 0))
    except ValueError:
        return None


def _truncated_quotient(left: int, right: int) -> int:
    quotient = abs(left) // abs(right)
    return quotient if (left < 0) == (right < 0) else -quotient


def _truncated_remainder(left: int, right: int) -> int:
    remainder = abs(left) % abs(right)
    return -remainder if left < 0 else remainder


def _evaluate_enum_binary(operator: str, left: int, right: int) -> int | None:
    """Fold a binary operator over enum values as int64 values compute it.

    div and mod truncate toward zero (-5 mod 3 == -2, -7 div 2 == -3), as the
    runner's integer division and remainder do, and stay exact beyond 2^53.
    The results wrap around 2^64, and a shift count is taken modulo 64, as the
    runner's Long does.
    """
    result: int
    if operator == "+":
        result = left + right
    elif operator == "-":
        result = left - right
    elif operator == "*":
        result = left * right
    elif operator in ("div", "/"):
        if right == 0:
            return None
        result = _truncated_quotient(left, right)
    elif operator in ("mod", "%"):
        if right == 0:
            return None
        result = _truncated_remainder(left, right)
    elif operator == "<<":
        result = left << (right & 63)
    elif operator == ">>":
        result = left >> (right & 63)
    elif operator == "&":
        result = left & right
    elif operator == "|":
        result = left | right
    elif operator == "^":
        result = left ^ right
    else:
        return None
    return _wrap_int64(result)


def _evaluate_enum_call(function_name: str, args: list[int]) -> int | None:
    if len(args) != 1:
        return None
    value = args[0]
    if function_name in ("int64", "real"):
        return _wrap_int64(value)
    if function_name == "bool":
        return int(bool(value))
    if function_name == "abs":
        return _wrap_int64(abs(value))
    return None


def reject_enum_assignment_target(
    target_expr: GMLExpression,
    enum_names: Iterable[str] | None,
) -> None:
    enum_name_set = frozenset(enum_names or [])
    if not enum_name_set:
        return

    unwrapped_target = _unwrap_grouped_expression(target_expr)
    if isinstance(unwrapped_target, _EnumMember):
        raise GMLTranspileError("Cannot assign to enum member")
    if _is_enum_reference(unwrapped_target, enum_name_set):
        raise GMLTranspileError("Cannot assign to enum")
    if _target_chain_starts_with_enum(unwrapped_target, enum_name_set):
        raise GMLTranspileError("Cannot assign to enum member")


def reject_readonly_builtin_assignment_target(
    target_expr: GMLExpression,
    local_names: Iterable[str],
) -> None:
    local_name_set = _normalize_local_names(local_names)
    unwrapped_target = _unwrap_grouped_expression(target_expr)
    if isinstance(unwrapped_target, _Index):
        unwrapped_target = _unwrap_grouped_expression(unwrapped_target.target)
    if isinstance(unwrapped_target, _Name):
        name = unwrapped_target.value
        if name not in local_name_set and name in READ_ONLY_BUILTIN_VARIABLES:
            raise GMLTranspileError(f"Cannot assign to read-only built-in variable {name}")


def reject_constant_assignment_target_name(
    target_source: str,
    macro_names: Iterable[str],
) -> None:
    target_name = _raw_identifier_target_name(target_source)
    if target_name is None:
        return
    if target_name in GML_BUILTIN_CONSTANT_IDENTIFIERS:
        raise GMLTranspileError(f"Cannot assign to built-in constant {target_name}")
    if target_name in macro_names:
        raise GMLTranspileError(f"Cannot assign to macro constant {target_name}")


def reject_constant_declaration_name(
    name: str,
    macro_names: Iterable[str],
) -> None:
    if name in GML_BUILTIN_CONSTANT_IDENTIFIERS:
        raise GMLTranspileError(f"Cannot redeclare built-in constant {name}")
    if name in macro_names:
        raise GMLTranspileError(f"Cannot redeclare macro constant {name}")


def _raw_identifier_target_name(target_source: str) -> str | None:
    tokens = tokenize_gml_expression(target_source)
    if len(tokens) == 2 and tokens[0].kind == "IDENT" and tokens[1].kind == "EOF":
        return tokens[0].value
    return None


def reject_enum_mutation_expression(
    expr: GMLExpression,
    enum_names: Iterable[str] | None,
) -> None:
    enum_name_set = frozenset(enum_names or [])
    if not enum_name_set:
        return

    for node in walk_expression(expr, enter_calls=True):
        if (
            isinstance(node, _Call)
            and isinstance(node.callee, _Name)
            and node.callee.value in ("struct_set", "struct_remove")
            and node.args
            and _is_enum_reference(node.args[0], enum_name_set)
        ):
            raise GMLTranspileError("Cannot mutate enum member")


def _is_enum_reference(expr: GMLExpression, enum_names: Iterable[str]) -> bool:
    unwrapped_expr = _unwrap_grouped_expression(expr)
    return isinstance(unwrapped_expr, _Name) and unwrapped_expr.value in enum_names


def _target_chain_starts_with_enum(expr: GMLExpression, enum_names: Iterable[str]) -> bool:
    target = _unwrap_grouped_expression(expr)
    while isinstance(target, _Member | _StructAccess | _DSMapAccess | _DSListAccess | _Index):
        target = _unwrap_grouped_expression(target.target)
        if isinstance(target, _Name):
            return target.value in enum_names
    return False
