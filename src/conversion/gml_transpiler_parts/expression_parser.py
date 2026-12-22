from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from typing import Callable, Iterable, Mapping, MutableMapping

from .constants import (
    BINARY_PRECEDENCE,
    NAME_REPLACEMENTS,
    RIGHT_ASSOCIATIVE,
    TERNARY_PRECEDENCE,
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
    Grouped as _Grouped,
    Index as _Index,
    Member as _Member,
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
from .lexical_api import (
    decode_gml_string_literal,
    decode_gml_verbatim_string_literal,
    reject_asset_identifier_name,
    split_template_string,
    tokenize_gml_expression,
    validate_gml_identifier,
)
from .parser_cursor import TokenCursor
from .shared_models import (
    GMLTranspileError,
    ScopeContext,
    Token as _Token,
)
from .statement_models import GMLStatementRequest
from .utils import (
    normalize_scope_context as _normalize_scope_context,
    strip_comments as _strip_comments,
)

_ACCESSORS: dict[str, Callable[[_Expression, _Expression], _Expression]] = {
    "$": _StructAccess,
    "?": _DSMapAccess,
    "|": _DSListAccess,
    "@": _ArrayRefAccess,
}


class _ExpressionParser(TokenCursor):
    def __init__(
        self,
        tokens: list[_Token],
        enum_values: MutableMapping[str, dict[str, int]] | None = None,
        enum_names: Iterable[str] | None = None,
        scope_context: ScopeContext | None = None,
        macro_values: Mapping[str, str] | None = None,
        macro_expansion_stack: frozenset[str] | None = None,
    ) -> None:
        super().__init__(tokens)
        self.enum_values: MutableMapping[str, dict[str, int]] = (
            enum_values if enum_values is not None else {}
        )
        self.enum_names: set[str] = set(self.enum_values)
        self.enum_names.update(enum_names or [])
        self.scope_context = _normalize_scope_context(scope_context)
        self.macro_values: MutableMapping[str, str] = dict(macro_values or {})
        self.macro_expansion_stack = macro_expansion_stack or frozenset()

    def parse(self) -> _Expression:
        expr = self._parse_expression()
        if not self._at_end():
            raise self._error(f"Unexpected token: {self._peek().value}")
        return expr

    def _parse_expression(self, min_precedence: int = 0) -> _Expression:
        operators: list[str] = []
        while self._check_identifier("not") or self._peek().value in ("+", "-", "!", "~"):
            operators.append(self._advance().value)
        left = self._parse_postfix()
        for operator in reversed(operators):
            left = _Unary(operator, left)

        while True:
            if self._match("?"):
                if TERNARY_PRECEDENCE < min_precedence:
                    self.position -= 1
                    break
                true_expr = self._parse_expression()
                self._consume(":")
                false_expr = self._parse_expression(TERNARY_PRECEDENCE)
                left = _Ternary(left, true_expr, false_expr)
                continue

            operator = self._current_operator()
            if operator is None:
                break

            precedence = BINARY_PRECEDENCE[operator]
            if precedence < min_precedence:
                break

            self._advance()
            next_precedence = precedence if operator in RIGHT_ASSOCIATIVE else precedence + 1
            right = self._parse_expression(next_precedence)
            left = _Binary(left, operator, right)

        return left

    def _parse_postfix(self) -> _Expression:
        expr = self._parse_primary()
        while True:
            if self._match("("):
                expr = _Call(expr, self._parse_arguments())
            elif self._match("["):
                expr = self._parse_subscript(expr)
            elif self._match("."):
                member = self._consume_identifier_name()
                if isinstance(expr, _Name) and expr.value in self.enum_names:
                    members = self.enum_values.get(expr.value, {})
                    if member not in members:
                        raise GMLTranspileError(f"Unknown enum member {expr.value}.{member}")
                    expr = _EnumMember(enum_name=expr.value, member=member, value=members[member])
                else:
                    expr = _Member(expr, member)
            else:
                return expr

    def _parse_arguments(self) -> tuple[_Expression, ...]:
        # Omitted arguments, including one after a trailing comma, count as undefined.
        if self._match(")"):
            return ()
        args: list[_Expression] = []
        while True:
            if self._peek().value in (",", ")"):
                args.append(_Name(NAME_REPLACEMENTS["undefined"]))
            else:
                args.append(self._parse_expression())
            if not self._match(","):
                self._consume(")")
                return tuple(args)

    def _parse_subscript(self, target: _Expression) -> _Expression:
        if self._match("#"):
            x = self._parse_expression()
            self._consume(",")
            access = _DSGridAccess(target, x, self._parse_expression())
        else:
            build = _ACCESSORS.get(self._peek().value)
            if build is not None:
                self._advance()
            else:
                build = _Index
            access = build(target, self._parse_expression())
        self._consume("]")
        return access

    def _parse_primary(self) -> _Expression:
        token = self._advance()
        if token.kind == "NUMBER":
            return _NumberLiteral(token.value, "." in token.value)
        if token.kind == "STRING":
            decoded = decode_gml_string_literal(token.value)
            emitted = json.dumps(decoded)
            if token.value.startswith("'"):
                emitted = "'" + emitted[1:-1].replace('\\"', '"').replace("'", "\\'") + "'"
            return _StringLiteral(emitted)
        if token.kind == "VERBATIM_STRING":
            return _StringLiteral(
                json.dumps(decode_gml_verbatim_string_literal(token.value))
            )
        if token.kind == "TEMPLATE_STRING":
            return self._parse_template_string(token.value)
        if token.kind == "IDENT" and token.value == "new":
            return self._parse_new_expression()
        if token.kind == "IDENT":
            return self._parse_identifier(token.value)
        if token.value == "[":
            return _ArrayLiteral(tuple([self._parse_expression() for _ in self._items("]")]))
        if token.value == "{":
            return _StructLiteral(tuple([self._parse_field() for _ in self._items("}")]))
        if token.value == "(":
            expr = self._parse_expression()
            self._consume(")")
            return _Grouped(expr)
        raise GMLTranspileError(f"Expected expression, got: {token.value}", line=token.line, column=token.column)

    def _parse_identifier(self, name: str) -> _Expression:
        if name == "nameof":
            return self._parse_nameof_expression()
        if name == "function":
            return self._parse_function_literal()
        macro = self._parse_macro_expansion(name)
        return macro if macro is not None else _Name(NAME_REPLACEMENTS.get(name, name))

    def _items(self, closer: str) -> Iterable[None]:
        # The caller parses one element at a time. Both literals allow a trailing comma.
        while not self._check(closer):
            yield
            if not self._match(","):
                break
        self._consume(closer)

    def _parse_field(self) -> tuple[str, _Expression]:
        token = self._peek()
        if token.kind == "STRING":
            if not token.value.startswith('"'):
                raise self._error("Quoted struct field names must use double quotes")
            name = decode_gml_string_literal(token.value)
            if not name:
                raise self._error("Struct field names cannot be empty")
            self._advance()
            self._consume(":")
        else:
            name = self._consume_identifier_name()
            if not self._match(":"):
                return name, _Name(NAME_REPLACEMENTS.get(name, name))
        return name, self._parse_expression()

    def _parse_template_string(self, source: str) -> _TemplateStringLiteral:
        parts: list[str | _Expression] = []
        for part_kind, part_source in split_template_string(source):
            if part_kind == "text":
                parts.append(part_source)
                continue
            parts.append(
                parse_gml_expression(
                    _strip_comments(part_source),
                    self.enum_values,
                    self.enum_names,
                    self.macro_values,
                    self.macro_expansion_stack,
                    scope_context=self.scope_context,
                )
            )
        return _TemplateStringLiteral(tuple(parts))

    def _parse_macro_expansion(self, name: str) -> _Expression | None:
        macro_source = self.macro_values.get(name)
        if macro_source is None:
            return None
        if name in self.macro_expansion_stack:
            raise GMLTranspileError(f"Recursive macro expansion for {name}")
        return parse_gml_expression(
            macro_source,
            self.enum_values,
            self.enum_names,
            self.macro_values,
            self.macro_expansion_stack | {name},
            scope_context=self.scope_context,
        )

    def _parse_new_expression(self) -> _Expression:
        constructor = self._parse_primary()
        while self._match("."):
            constructor = _Member(constructor, self._consume_identifier_name())

        self._consume("(")
        return _NewCall(constructor, self._parse_arguments())

    def _parse_nameof_expression(self) -> _Expression:
        self._consume("(")
        name = self._parse_nameof_argument_name()
        self._consume(")")
        return _NameOf(name)

    def _parse_nameof_argument_name(self) -> str:
        token = self._advance()
        if token.kind != "IDENT":
            raise GMLTranspileError("nameof requires an identifier")

        name = token.value
        while self._match("."):
            name = self._consume_identifier_name()

        if self._match("("):
            self._read_balanced_tokens("(", ")")

        if not self._check(")"):
            raise GMLTranspileError("nameof requires an identifier, enum member, or function-call syntax")
        return name

    def _parse_function_literal(self) -> _Expression:
        from .statement_api import (
            collect_static_declarations,
            parse_gml_statements,
            static_scope_id as build_static_scope_id,
        )

        name = None
        if self._peek().kind == "IDENT":
            name = self._consume_identifier_name()

        parameters: list[_FunctionParameter] = []
        self._consume("(")
        if not self._check(")"):
            while True:
                parameter_name = self._consume_identifier_name()
                default = self._parse_expression() if self._match("=") else None
                parameters.append(_FunctionParameter(parameter_name, default))
                if not self._match(","):
                    break
        self._consume(")")
        parent_constructor: _Expression | None = None
        if self._match(":"):
            parent_constructor = self._parse_expression()
        is_constructor = self._match_identifier("constructor")
        self._consume("{")
        body_tokens = self._read_balanced_tokens("{", "}")
        static_declarations = collect_static_declarations(body_tokens)
        parameter_names = [parameter.name for parameter in parameters]
        for parameter_name in parameter_names:
            validate_gml_identifier(parameter_name)
            reject_asset_identifier_name(parameter_name, self.scope_context)
        scope_context = self.scope_context
        static_scope_id = None
        # Statics belong to the function that declares them (manual: Static
        # Variables, "static variables are scoped to the function you define
        # them in"). A function written inside another one reaches the
        # enclosing function's statics through self and the static chain, as
        # every other member, so a child constructor's override is found.
        static_scope_name = None
        static_prefix = scope_context.static_prefix
        if static_declarations:
            static_scope_id = build_static_scope_id(static_prefix, name, self.position, body_tokens)
            static_scope_name = (
                f"_gml_static_scope_{hashlib.sha1(static_scope_id.encode('utf-8')).hexdigest()[:12]}"
            )
            static_prefix = static_scope_id
        static_names = frozenset(declaration.name for declaration in static_declarations)
        # Constructors bind a new struct. Ordinary functions use the receiver
        # supplied by method(), which can change after declaration.
        receiver = "_gml_constructor" if is_constructor else "_gml_method"
        scope_context = replace(
            scope_context,
            self_expression=receiver + "_self",
            other_expression=receiver + "_other",
            instance_target=receiver + "_self",
            global_scope=False if is_constructor else scope_context.global_scope,
            direct_instance_names=frozenset(),
            static_scope=static_scope_name,
            static_names=static_names,
            static_prefix=static_prefix,
        )
        statement_result = parse_gml_statements(
            GMLStatementRequest(
                tokens=tuple(body_tokens),
                local_names=frozenset(parameter_names),
                return_depth=1,
                enum_values=self.enum_values,
                enum_names=frozenset(self.enum_names),
                scope_context=scope_context,
                macro_values=self.macro_values,
                global_names=scope_context.global_names,
            )
        )
        body_lines = list(statement_result.lines)
        # A function whose body ends without a return gives undefined (a GML
        # value), not the null a GDScript function gives. A constructor's
        # result is the struct it builds.
        if not is_constructor and not (
            body_lines and (body_lines[-1] == "return" or body_lines[-1].startswith("return "))
        ):
            body_lines.append("return GMRuntime.gml_undefined()")
        prelude_lines: list[str] = []
        if parent_constructor is not None:
            if not is_constructor:
                raise GMLTranspileError("Constructor inheritance requires a constructor function")
            from .function_helpers import (
                emit_constructor_inheritance_line as _emit_constructor_inheritance_line,
            )

            prelude_lines.append(
                _emit_constructor_inheritance_line(
                    parent_constructor,
                    parameter_names,
                    scope_context,
                    self.scope_context,
                )
            )
        if static_declarations:
            from .function_helpers import (
                emit_static_initialization_lines as _emit_static_initialization_lines,
            )

            prelude_lines.extend(
                _emit_static_initialization_lines(
                    static_scope_name,
                    static_scope_id,
                    static_declarations,
                    parameter_names,
                    scope_context,
                    self.enum_values,
                    self.enum_names,
                    self.macro_values,
                )
            )
        if prelude_lines:
            body_lines = [*prelude_lines, *body_lines]
        return _FunctionLiteral(
            name,
            tuple(parameters),
            tuple(body_lines or ["pass"]),
            is_constructor,
            static_scope_id if static_declarations else None,
        )

    def _current_operator(self) -> str | None:
        value = self._peek().value
        return value if value in BINARY_PRECEDENCE else None


def parse_gml_expression(
    source: str,
    enum_values: MutableMapping[str, dict[str, int]] | None = None,
    enum_names: Iterable[str] | None = None,
    macro_values: Mapping[str, str] | None = None,
    macro_expansion_stack: frozenset[str] | None = None,
    scope_context: ScopeContext | None = None,
) -> GMLExpression:
    parser = _ExpressionParser(
        tokenize_gml_expression(source),
        enum_values=enum_values,
        enum_names=enum_names,
        scope_context=scope_context,
        macro_values=macro_values,
        macro_expansion_stack=macro_expansion_stack,
    )
    return parser.parse()
