from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, TypeAlias

from .identifiers import validate_gml_identifier
from .result_models import GMLPreprocessorDiagnostic, GMLPreprocessResult
from .shared_models import GMLTranspileError
from .source_layout import blank_layout_span, source_views
from .utils import (
    join_macro_continuation_lines,
    macro_configuration_matches,
    strip_comments,
)

_DIRECTIVE_RE = re.compile(r"^\s*#([A-Za-z_][A-Za-z0-9_]*)\b(.*)$")
_DEFINE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)(?:\s+(.*))?$")
_MACRO_RE = re.compile(r"^(?:(?P<configuration>[A-Za-z_][A-Za-z0-9_]*):)?(?P<name>[A-Za-z_][A-Za-z0-9_]*)(?:\s+(?P<value>.*))?$")
_CONDITION_TOKEN_RE = re.compile(
    r"\s*("
    r"&&|\|\||\^\^|==|!=|<=|>=|[()!<>+-]"
    r"|\$[0-9A-Fa-f_]+"
    r"|0[xX][0-9A-Fa-f_]+"
    r"|0[bB][01_]+"
    r"|(?:\d[\d_]*(?:\.[\d_]*)?|\.[\d_]+)"
    r"|[A-Za-z_][A-Za-z0-9_]*"
    r"|\"(?:\\.|[^\"])*\"|'(?:\\.|[^'])*'"
    r")",
    re.IGNORECASE,
)
_EDITOR_ONLY_DIRECTIVES = frozenset({"#region", "#endregion"})
_PreprocessValue: TypeAlias = bool | float | str


@dataclass
class _ConditionalFrame:
    parent_active: bool
    current_active: bool
    condition_satisfied: bool
    else_seen: bool = False


def _source_line_spans(source: str) -> tuple[tuple[int, int], ...]:
    # Only CR, LF and CRLF terminate physical lines in layout-preserving mode.
    return tuple(match.span() for match in re.finditer(r"[^\r\n]*(?:\r\n?|\n)|[^\r\n]+\Z", source))


def _line_content(source: str, span: tuple[int, int]) -> str:
    start, end = span
    return source[start:end].rstrip("\r\n")


def _logical_macro_line(
    comments_masked: str,
    line_spans: tuple[tuple[int, int], ...],
    line_index: int,
) -> tuple[str, int]:
    logical_line = _line_content(comments_masked, line_spans[line_index])
    last_line_index = line_index
    while logical_line.lstrip().casefold().startswith("#macro") and logical_line.rstrip().endswith("\\"):
        logical_line = logical_line.rstrip()[:-1].rstrip()
        if last_line_index + 1 >= len(line_spans):
            break
        last_line_index += 1
        continuation = _line_content(comments_masked, line_spans[last_line_index])
        logical_line = f"{logical_line} {continuation.lstrip()}"
    return logical_line, last_line_index


class _Preprocessor:
    """Both output formats follow the same conditional stack and symbol rules."""

    def __init__(self, configuration: str | None, active_symbols: Iterable[str] | None) -> None:
        self.configuration = configuration
        self.symbols = {symbol.casefold() for symbol in (active_symbols or ())}
        if configuration:
            self.symbols.add(configuration.casefold())
        self.values: dict[str, str] = {}
        self.diagnostics: list[GMLPreprocessorDiagnostic] = []
        self.frames: list[_ConditionalFrame] = []

    @property
    def active(self) -> bool:
        return not self.frames or self.frames[-1].current_active

    def process(self, number: int, line: str, match: re.Match[str] | None) -> str | None:
        """Return normalized text, or None for a line to mask in either output."""
        if match is None:
            return line if self.active else None
        directive = f"#{match[1]}".casefold()
        body = match[2].strip()
        if directive in ("#if", "#ifdef", "#ifndef", "#elif", "#else", "#endif"):
            self.conditional(number, line, directive, body)
            return None
        if not self.active or directive in _EDITOR_ONLY_DIRECTIVES:
            return None
        if directive == "#macro":
            _preprocess_macro(body, self.symbols, self.values, self.configuration)
            return line
        if directive == "#define":
            return _preprocess_define(body, self.symbols, self.values, self.diagnostics, number, line)
        _add_diagnostic(self.diagnostics, number, directive, f"Unsupported preprocessor directive {directive}", line)
        return None

    def conditional(self, number: int, line: str, directive: str, body: str) -> None:
        def evaluate() -> bool:
            return _evaluate_conditional(
                directive, body, self.symbols, self.values, self.diagnostics, number, line,
            )

        if directive in ("#if", "#ifdef", "#ifndef"):
            # Each frame incorporates the parent's activity. Never evaluate a skipped branch.
            active = self.active and evaluate()
            self.frames.append(_ConditionalFrame(self.active, active, active))
            return
        if not self.frames:
            _add_diagnostic(self.diagnostics, number, directive, f"Unmatched preprocessor directive {directive}", line)
            return
        if directive == "#endif":
            self.frames.pop()
            return

        frame = self.frames[-1]
        if frame.else_seen:
            error = (
                "Duplicate preprocessor directive #else"
                if directive == "#else" else "#elif after #else is not supported"
            )
            _add_diagnostic(self.diagnostics, number, directive, error, line)
            frame.current_active = False
            return
        eligible = frame.parent_active and not frame.condition_satisfied
        if directive == "#else":
            frame.current_active = eligible
            frame.condition_satisfied = frame.else_seen = True
        else:
            frame.current_active = eligible and evaluate()
            frame.condition_satisfied |= frame.current_active

    def finish(self, text: str, line_count: int) -> GMLPreprocessResult:
        if self.frames:
            _add_diagnostic(self.diagnostics, line_count or 1, "#if", "Unclosed preprocessor conditional", "#if")
        if self.diagnostics:
            raise GMLTranspileError(self.diagnostics[0].format())
        return GMLPreprocessResult(text, ())


def preprocess_gml_source(
    source: str,
    *,
    macro_configuration: str | None = None,
    active_symbols: Iterable[str] | None = None,
) -> GMLPreprocessResult:
    """Apply compile-time directive handling before tokenization."""
    processor = _Preprocessor(macro_configuration, active_symbols)
    lines = join_macro_continuation_lines(strip_comments(source)).splitlines()
    output = (
        processor.process(number, line, _DIRECTIVE_RE.match(line)) or ""
        for number, line in enumerate(lines, start=1)
    )
    return processor.finish("\n".join(output), len(lines))


def preprocess_gml_source_preserving_layout(
    source: str,
    *,
    macro_configuration: str | None = None,
    active_symbols: Iterable[str] | None = None,
) -> GMLPreprocessResult:
    """Mask inactive code while keeping script discovery offsets and original line endings."""
    processor = _Preprocessor(macro_configuration, active_symbols)
    comments_masked, code_only, _ = source_views(source, strict_strings=False)
    spans = _source_line_spans(source)
    output: list[str] = []
    index = 0
    while index < len(spans):
        start = index
        line = _line_content(comments_masked, spans[start])
        # An apparent directive inside a multiline string is ordinary source.
        match = _DIRECTIVE_RE.match(line) if _DIRECTIVE_RE.match(_line_content(code_only, spans[start])) else None
        if match and match[1].casefold() == "macro":
            line, index = _logical_macro_line(comments_masked, spans, start)
            match = _DIRECTIVE_RE.match(line)
        original = source[spans[start][0]:spans[index][1]]
        inactive = processor.process(start + 1, line, match) is None
        output.append(blank_layout_span(original) if inactive else original)
        index += 1

    rendered = "".join(output)
    if len(rendered) != len(source):
        raise AssertionError("Layout-preserving preprocessing changed source length")
    return processor.finish(rendered, len(spans))


def _preprocess_define(
    directive_body: str,
    symbols: set[str],
    symbol_values: dict[str, str],
    diagnostics: list[GMLPreprocessorDiagnostic],
    line_number: int,
    line: str,
) -> str:
    match = _DEFINE_RE.match(directive_body)
    if match is None:
        _add_diagnostic(diagnostics, line_number, "#define", "Invalid preprocessor directive #define", line)
        return ""
    name = match.group(1)
    value = (match.group(2) or "").strip()
    try:
        validate_gml_identifier(name)
    except GMLTranspileError as exc:
        _add_diagnostic(diagnostics, line_number, "#define", str(exc), line)
        return ""
    symbols.add(name.casefold())
    if value:
        symbol_values[name.casefold()] = value
        return f"#macro {name} {value}"
    return ""


def _preprocess_macro(
    directive_body: str,
    symbols: set[str],
    symbol_values: dict[str, str],
    macro_configuration: str | None,
) -> None:
    match = _MACRO_RE.match(directive_body)
    if match is None:
        return
    configuration = match.group("configuration")
    if configuration is not None and not macro_configuration_matches(configuration, macro_configuration):
        return
    name = match.group("name")
    value = (match.group("value") or "").strip()
    symbols.add(name.casefold())
    if value:
        symbol_values[name.casefold()] = value


def _evaluate_conditional(
    directive: str,
    expression: str,
    symbols: set[str],
    symbol_values: dict[str, str],
    diagnostics: list[GMLPreprocessorDiagnostic],
    line_number: int,
    line: str,
) -> bool:
    if directive == "#ifdef":
        return _symbol_defined(expression, symbols)
    if directive == "#ifndef":
        return not _symbol_defined(expression, symbols)

    value = _evaluate_condition_expression(expression, symbols, symbol_values)
    if value is None:
        _add_diagnostic(
            diagnostics,
            line_number,
            directive,
            f"Unsupported preprocessor condition {expression!r}",
            line,
        )
        return False
    return value


def _evaluate_condition_expression(
    expression: str,
    symbols: set[str],
    symbol_values: dict[str, str],
) -> bool | None:
    tokens = _condition_tokens(expression)
    if not tokens:
        return None
    parser = _ConditionParser(tokens, symbols, symbol_values)
    value = parser.parse()
    if value is None or not parser.at_end():
        return None
    return _condition_truthy(value)


def _condition_tokens(expression: str) -> list[str]:
    tokens: list[str] = []
    index = 0
    while index < len(expression):
        match = _CONDITION_TOKEN_RE.match(expression, index)
        if match is None:
            if expression[index:].strip() == "":
                break
            return []
        tokens.append(match.group(1))
        index = match.end()
    return tokens


class _ConditionParser:
    def __init__(
        self,
        tokens: list[str],
        symbols: set[str],
        symbol_values: dict[str, str],
    ) -> None:
        self.tokens = tokens
        self.symbols = symbols
        self.symbol_values = symbol_values
        self.position = 0

    def at_end(self) -> bool:
        return self.position >= len(self.tokens)

    def parse(self) -> _PreprocessValue | None:
        return self._parse_or()

    def _parse_or(self) -> _PreprocessValue | None:
        left = self._parse_and()
        if left is None:
            return None
        while self._check("||", "or", "^^", "xor"):
            operator = self._advance()
            right = self._parse_and()
            if right is None:
                return None
            if operator.casefold() in ("^^", "xor"):
                left = _condition_truthy(left) != _condition_truthy(right)
            else:
                left = _condition_truthy(left) or _condition_truthy(right)
        return left

    def _parse_and(self) -> _PreprocessValue | None:
        left = self._parse_comparison()
        if left is None:
            return None
        while self._match("&&", "and"):
            right = self._parse_comparison()
            if right is None:
                return None
            left = _condition_truthy(left) and _condition_truthy(right)
        return left

    def _parse_comparison(self) -> _PreprocessValue | None:
        left = self._parse_unary()
        if left is None:
            return None
        while self._check("==", "!=", "<", "<=", ">", ">="):
            operator = self._advance()
            right = self._parse_unary()
            if right is None:
                return None
            compared = _compare_condition_values(left, right, operator)
            if compared is None:
                return None
            left = compared
        return left

    def _parse_unary(self) -> _PreprocessValue | None:
        if self._match("!", "not"):
            value = self._parse_unary()
            return None if value is None else not _condition_truthy(value)
        if self._match("+"):
            value = self._parse_unary()
            return _condition_numeric_value(value) if value is not None else None
        if self._match("-"):
            value = self._parse_unary()
            number = _condition_numeric_value(value) if value is not None else None
            return None if number is None else -number
        return self._parse_primary()

    def _parse_primary(self) -> _PreprocessValue | None:
        if self._match("("):
            value = self._parse_or()
            if value is None or not self._match(")"):
                return None
            return value
        if self._match("defined"):
            if not self._match("(") or self.at_end():
                return None
            name = self._advance()
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or not self._match(")"):
                return None
            return _symbol_defined(name, self.symbols)
        if self.at_end():
            return None
        token = self._advance()
        return _condition_token_value(token, self.symbols, self.symbol_values)

    def _match(self, *values: str) -> bool:
        if self._check(*values):
            self.position += 1
            return True
        return False

    def _check(self, *values: str) -> bool:
        if self.at_end():
            return False
        current = self.tokens[self.position]
        return any(current.casefold() == value.casefold() for value in values)

    def _advance(self) -> str:
        token = self.tokens[self.position]
        self.position += 1
        return token


def _condition_token_value(
    token: str,
    symbols: set[str],
    symbol_values: dict[str, str],
) -> _PreprocessValue | None:
    lowered = token.casefold()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    literal = _condition_literal_value(token)
    if literal is not None:
        return literal
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", token):
        value = symbol_values.get(lowered)
        if value is not None:
            parsed_value = _condition_literal_value(value)
            return parsed_value
        return _symbol_defined(token, symbols)
    return None


def _condition_literal_value(value: str) -> _PreprocessValue | None:
    stripped = value.strip()
    if stripped.casefold() == "true":
        return True
    if stripped.casefold() == "false":
        return False
    number = _condition_number_value(stripped)
    if number is not None:
        return number
    if len(stripped) >= 2 and stripped[0] == stripped[-1] and stripped[0] in ("'", '"'):
        return stripped[1:-1]
    return None


def _condition_number_value(value: str) -> float | None:
    cleaned = value.replace("_", "")
    sign = 1.0
    if cleaned.startswith(("+", "-")):
        if cleaned[0] == "-":
            sign = -1.0
        cleaned = cleaned[1:]
    if re.fullmatch(r"\$[0-9A-Fa-f]+", cleaned):
        return sign * float(int(cleaned[1:], 16))
    if re.fullmatch(r"0[xX][0-9A-Fa-f]+", cleaned):
        return sign * float(int(cleaned[2:], 16))
    if re.fullmatch(r"0[bB][01]+", cleaned):
        return sign * float(int(cleaned[2:], 2))
    if re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)", cleaned):
        return sign * float(cleaned)
    return None


def _condition_numeric_value(value: _PreprocessValue) -> float | None:
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, float):
        return value
    return None


def _condition_truthy(value: _PreprocessValue) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return value > 0.0
    return value != ""


def _compare_condition_values(
    left: _PreprocessValue,
    right: _PreprocessValue,
    operator: str,
) -> bool | None:
    if isinstance(left, bool):
        left = 1.0 if left else 0.0
    if isinstance(right, bool):
        right = 1.0 if right else 0.0
    if isinstance(left, float) and isinstance(right, float):
        if operator == "==":
            return left == right
        if operator == "!=":
            return left != right
        if operator == "<":
            return left < right
        if operator == "<=":
            return left <= right
        if operator == ">":
            return left > right
        if operator == ">=":
            return left >= right
    if isinstance(left, str) and isinstance(right, str):
        if operator == "==":
            return left == right
        if operator == "!=":
            return left != right
    return None


def _symbol_defined(name: str, symbols: set[str]) -> bool:
    name = name.strip()
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        return False
    return name.casefold() in symbols


def _add_diagnostic(
    diagnostics: list[GMLPreprocessorDiagnostic],
    line_number: int,
    directive: str,
    message: str,
    source: str,
) -> None:
    diagnostics.append(
        GMLPreprocessorDiagnostic(
            line=line_number,
            directive=directive,
            message=message,
            source=source,
        )
    )


__all__ = [
    "GMLPreprocessResult",
    "GMLPreprocessorDiagnostic",
    "preprocess_gml_source",
    "preprocess_gml_source_preserving_layout",
]
