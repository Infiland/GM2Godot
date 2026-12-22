from __future__ import annotations

from dataclasses import replace
from typing import Iterable, Mapping

from .constants import ASSIGNMENT_OPERATORS
from .expression_models import (
    Call as _Call,
    FunctionLiteral as _FunctionLiteral,
    GMLExpression,
    Grouped as _Grouped,
    NewCall as _NewCall,
)
from .expression_walk import walk_expression
from .shared_models import (
    DEFAULT_SCOPE_CONTEXT as _DEFAULT_SCOPE_CONTEXT,
    AssignmentOperator,
    GMLExtensionFunction,
    GMLExtensionFunctionMapping,
    ScopeContext,
    Token,
)
from .source_layout import literal_end, source_regions


def normalize_local_names(local_names: Iterable[str] | None) -> frozenset[str]:
    return frozenset(local_names or [])


_INT64_MIN = -(1 << 63)
_INT64_MAX = (1 << 63) - 1


def wrap_int64(value: int) -> int:
    """Return the signed 64-bit integer that holds the low 64 bits of value."""
    return ((value - _INT64_MIN) & ((1 << 64) - 1)) + _INT64_MIN


def int64_literal_source(value: int) -> str:
    """Return the GDScript source for a signed 64-bit integer value.

    The magnitude of INT64_MIN has no integer literal to negate, so it is
    written as a difference.
    """
    if value == _INT64_MIN:
        return f"({_INT64_MIN + 1} - 1)"
    return str(value)


def number_literal_source(text: str, is_float_like: bool) -> str:
    """Return the GDScript source for a GML number literal.

    GDScript clamps an integer literal beyond the int64 range to INT64_MAX
    and logs "Cannot represent ... as a 64-bit signed integer". A hex or
    binary literal of 2^63 or more is an int64 in GML with that bit pattern
    (0xFFFFFFFFFFFFFFFF == -1), so it is written as the signed value. A
    decimal integer literal of 2^63 or more is a real in GML, so it is
    written as a float literal.
    """
    if is_float_like:
        return text
    if text[:2] in ("0x", "0X", "0b", "0B"):
        try:
            value = int(text, 0)
        except ValueError:
            return text
        if value <= _INT64_MAX:
            return text
        wrapped = wrap_int64(value)
        source = int64_literal_source(wrapped)
        return f"({source})" if wrapped < 0 and wrapped != _INT64_MIN else source
    if text.isdecimal() and int(text) > _INT64_MAX:
        return f"{text}.0"
    return text


def tokens_to_source(tokens: Iterable[Token]) -> str:
    return " ".join(token.value for token in tokens if token.kind not in ("EOF", "NEWLINE"))


def unwrap_grouped_expression(expr: GMLExpression) -> GMLExpression:
    while isinstance(expr, _Grouped):
        expr = expr.expr
    return expr


def split_top_level_tokens(
    tokens: Iterable[Token], separator: str
) -> list[list[Token]]:
    parts: list[list[Token]] = [[]]
    depth = 0
    for token in tokens:
        if token.value in "([{":
            depth += 1
        elif token.value in ")]}" and depth > 0:
            depth -= 1

        if depth == 0 and token.value == separator:
            parts.append([])
            continue
        parts[-1].append(token)
    return parts


def indent_lines(lines: Iterable[str]) -> list[str]:
    return [prefix_multiline(line, "\t") if line else "" for line in lines]


def prefix_multiline(text: str, prefix: str) -> str:
    return "\n".join(f"{prefix}{line}" if line else "" for line in text.split("\n"))


def insert_lines_before_continue(
    lines: Iterable[str],
    inserted_lines: Iterable[str],
) -> list[str]:
    inserted = list(inserted_lines)
    result: list[str] = []
    for line in lines:
        stripped = line.lstrip("\t")
        if stripped == "continue":
            indentation = line[: len(line) - len(stripped)]
            result.extend(prefix_multiline(inserted_line, indentation) for inserted_line in inserted)
        result.append(line)
    return result


def insert_until_check_before_continue(
    lines: Iterable[str], condition: str
) -> list[str]:
    return insert_lines_before_continue(lines, [f"if {condition}:", "\tbreak"])


def next_generated_name_from_counter(generated_counter: list[int], prefix: str) -> str:
    index = generated_counter[0]
    generated_counter[0] += 1
    return f"{prefix}_{index}"


def _expression_needs_assignment_cache(expr: GMLExpression) -> bool:
    return any(isinstance(node, _Call | _NewCall | _FunctionLiteral) for node in walk_expression(expr, enter_grids=True))


def cache_assignment_part(
    prelude_lines: list[str],
    expr: GMLExpression,
    emitted: str,
    generated_counter: list[int],
    prefix: str,
) -> str:
    if not _expression_needs_assignment_cache(expr):
        return emitted
    temp_name = next_generated_name_from_counter(generated_counter, prefix)
    prelude_lines.append(f"var {temp_name} = {emitted}")
    return temp_name


def normalize_scope_context(scope_context: ScopeContext | None) -> ScopeContext:
    return scope_context if scope_context is not None else _DEFAULT_SCOPE_CONTEXT


def scope_context_with_global_names(
    scope_context: ScopeContext,
    global_names: Iterable[str] | None,
    top_level_global_scope: bool | None = None,
    asset_names: Iterable[str] | None = None,
    static_prefix: str | None = None,
    extension_functions: Mapping[str, GMLExtensionFunction] | None = None,
    extension_function_mappings: Mapping[str, GMLExtensionFunctionMapping] | None = None,
) -> ScopeContext:
    return replace(
        scope_context,
        global_scope=scope_context.global_scope if top_level_global_scope is None else top_level_global_scope,
        global_names=scope_context.global_names.union(global_names or ()),
        asset_names=scope_context.asset_names.union(asset_names or ()),
        static_prefix=scope_context.static_prefix if static_prefix is None else static_prefix,
        extension_functions={**scope_context.extension_functions, **(extension_functions or {})},
        extension_function_mappings={**scope_context.extension_function_mappings, **(extension_function_mappings or {})},
    )


def macro_configuration_matches(configuration: str, active_configuration: str | None) -> bool:
    if active_configuration is None:
        return False
    return configuration.casefold() == active_configuration.casefold()


def strip_comments(source: str) -> str:
    result: list[str] = []
    cursor = 0
    for start, end, is_comment in source_regions(source, strict_strings=False, locate_errors=True):
        if is_comment:
            result.append(source[cursor:start])
            cursor = end
    result.append(source[cursor:])
    return "".join(result)


def join_macro_continuation_lines(source: str) -> str:
    lines: list[str] = []
    pending_macro: str | None = None
    for line in source.splitlines():
        current = line if pending_macro is None else f"{pending_macro} {line.lstrip()}"
        if current.lstrip().startswith("#macro") and current.rstrip().endswith("\\"):
            pending_macro = current.rstrip()[:-1].rstrip()
            continue
        lines.append(current)
        pending_macro = None

    if pending_macro is not None:
        lines.append(pending_macro)

    return "\n".join(lines)


def _top_level_indices(source: str) -> Iterable[int]:
    """Yield unquoted characters outside nested calls, arrays and structs."""
    depth = 0
    index = 0
    while index < len(source):
        char = source[index]
        end = literal_end(source, index, strict_strings=False)
        if end is not None:
            index = end
            continue
        if char in "([{":
            depth += 1
            index += 1
            continue
        if char in ")]}" and depth > 0:
            depth -= 1
            index += 1
            continue

        if depth == 0:
            yield index
        index += 1


def split_assignment(statement: str) -> tuple[str, AssignmentOperator, str] | None:
    for index in _top_level_indices(statement):
        for operator in ASSIGNMENT_OPERATORS:
            if not statement.startswith(operator, index):
                continue
            if operator == "=" and _is_comparison_assignment_false_positive(statement, index):
                continue
            left = statement[:index].strip()
            right = statement[index + len(operator):].strip()
            if left and right:
                return left, operator, right
    return None


def _is_comparison_assignment_false_positive(statement: str, index: int) -> bool:
    previous_char = statement[index - 1] if index > 0 else ""
    next_char = statement[index + 1] if index + 1 < len(statement) else ""
    return previous_char in "!<>=?" or next_char == "="


def split_top_level(source: str, separator: str) -> list[str]:
    parts: list[str] = []
    start = 0
    for index in _top_level_indices(source):
        if source[index] == separator:
            parts.append(source[start:index])
            start = index + 1
    parts.append(source[start:])
    return parts
