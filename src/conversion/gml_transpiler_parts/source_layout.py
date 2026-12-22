"""Shared string and comment scanning for preprocessing and source diagnostics."""

import re
from collections.abc import Iterator
from io import StringIO

from .shared_models import GMLTranspileError

_REGION_START = re.compile(r"""//[^\r\n]*|/\*|["'@$]""")


def literal_end(source: str, start: int, *, strict_strings: bool) -> int | None:
    """Return an exclusive string boundary, or None at any other character."""
    char = source[start]
    if char not in "\"'@$":
        return None
    # The lexical API exports the preprocessor, which also uses this scanner.
    from .lexical_api import is_verbatim_string_start, read_ordinary_string, read_template_string, read_verbatim_string

    if is_verbatim_string_start(source, start):
        return start + len(read_verbatim_string(source, start))
    if source.startswith('$"', start):
        return start + len(read_template_string(source, start))
    if char not in "\"'":
        return None
    try:
        return start + len(read_ordinary_string(source, start))
    except GMLTranspileError:
        # Preprocessing leaves malformed ordinary strings for the tokenizer.
        if strict_strings:
            raise
        return len(source)


def source_regions(
    source: str, *, strict_strings: bool, locate_errors: bool = False
) -> Iterator[tuple[int, int, bool]]:
    """Yield each literal or comment as (start, exclusive end, is_comment)."""
    end = 0
    while match := _REGION_START.search(source, end):
        index = match.start()
        if source.startswith("//", index):
            end = match.end()
        elif source.startswith("/*", index):
            close = source.find("*/", index + 2)
            end = len(source) if close == -1 else close + 2
        else:
            try:
                end = literal_end(source, index, strict_strings=strict_strings)
            except GMLTranspileError as exc:
                if not locate_errors:
                    raise
                line = source.count("\n", 0, index) + 1
                column = index - source.rfind("\n", 0, index)
                raise exc.with_location(line, column) from exc
            if end is None:
                end = match.end()
                continue
        yield index, end, source[index] == "/"


def blank_layout_span(text: str) -> str:
    if "\n" not in text and "\r" not in text:
        return " " * len(text)
    return re.sub(r"[^\r\n]+", lambda match: " " * len(match[0]), text)


def source_views(source: str, *, strict_strings: bool = True) -> tuple[str, str, str]:
    """Return comment-free, code-only and string-free views with matching offsets and line breaks."""
    comments_masked, code_only, strings_masked = StringIO(), StringIO(), StringIO()
    cursor = 0
    for start, end, is_comment in source_regions(source, strict_strings=strict_strings):
        code = source[cursor:start]
        original = source[start:end]
        blank = blank_layout_span(original)
        comments_masked.write(code + (blank if is_comment else original))
        strings_masked.write(code + (original if is_comment else blank))
        code_only.write(code + blank)
        cursor = end
    if not cursor:
        return source, source, source
    tail = source[cursor:]
    return comments_masked.getvalue() + tail, code_only.getvalue() + tail, strings_masked.getvalue() + tail
