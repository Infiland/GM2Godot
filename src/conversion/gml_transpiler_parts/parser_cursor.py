"""Shared cursor for the expression and statement grammars."""

from .constants import EOF
from .lexical_api import validate_gml_identifier
from .shared_models import GMLTranspileError, Token


class TokenCursor:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens: list[Token] = tokens
        self.position: int = 0

    def _peek(self) -> Token:
        return self.tokens[self.position] if self.position < len(self.tokens) else EOF

    def _at_end(self) -> bool:
        return self._peek().kind == "EOF"

    def _advance(self) -> Token:
        token = self._peek()
        if token.kind != "EOF":
            self.position += 1
        return token

    def _check(self, value: str | None) -> bool:
        return value is not None and self._peek().value == value

    def _check_identifier(self, value: str) -> bool:
        token = self._peek()
        return token.kind == "IDENT" and token.value == value

    def _match(self, value: str) -> bool:
        if not self._check(value):
            return False
        self.position += 1
        return True

    def _match_identifier(self, value: str) -> bool:
        if not self._check_identifier(value):
            return False
        self.position += 1
        return True

    def _consume(self, value: str) -> None:
        if not self._match(value):
            raise self._error(f"Expected '{value}', got: {self._peek().value}")

    def _consume_identifier_name(self) -> str:
        token = self._advance()
        if token.kind != "IDENT":
            raise GMLTranspileError(f"Expected identifier, got: {token.value}", line=token.line, column=token.column)
        try:
            validate_gml_identifier(token.value)
        except GMLTranspileError as exc:
            raise exc.with_location(token.line, token.column) from exc
        return token.value

    def _read_balanced_tokens(self, opener: str, closer: str) -> list[Token]:
        """Read the contents after an opener, consuming the matching closer."""
        start = self.position
        depth = 1
        while not self._at_end():
            token = self._advance()
            if token.value == opener:
                depth += 1
            elif token.value == closer:
                depth -= 1
                if depth == 0:
                    return self.tokens[start:self.position - 1]
        raise self._error(f"Expected '{closer}'")

    def _error(self, message: str) -> GMLTranspileError:
        token = self._peek()
        return GMLTranspileError(message, line=token.line, column=token.column)
