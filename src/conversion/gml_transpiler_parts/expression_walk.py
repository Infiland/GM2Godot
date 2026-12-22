"""Traversal shared by the statement and expression passes."""

from collections.abc import Iterator

from .expression_models import (
    ArrayLiteral,
    Binary,
    Call,
    DSGridAccess,
    DSListAccess,
    DSMapAccess,
    GMLExpression,
    Grouped,
    Index,
    Member,
    StructAccess,
    StructLiteral,
    TemplateStringLiteral,
    Ternary,
    Unary,
)


def expression_children(expr: GMLExpression) -> tuple[GMLExpression, ...]:
    """Operands shared by assignment caching and enum mutation checks, in source order.

    Calls, new expressions and grid accesses have pass-specific rules.
    Array reference accesses and function bodies are opaque to both passes.
    """
    if isinstance(expr, Grouped):
        return (expr.expr,)
    if isinstance(expr, Unary):
        return (expr.operand,)
    if isinstance(expr, Binary):
        return expr.left, expr.right
    if isinstance(expr, Ternary):
        return expr.condition, expr.true_expr, expr.false_expr
    if isinstance(expr, TemplateStringLiteral):
        return tuple(part for part in expr.parts if not isinstance(part, str))
    if isinstance(expr, ArrayLiteral):
        return expr.elements
    if isinstance(expr, StructLiteral):
        return tuple(value for _, value in expr.fields)
    if isinstance(expr, Index | DSListAccess):
        return expr.target, expr.index
    if isinstance(expr, StructAccess | DSMapAccess):
        return expr.target, expr.key
    if isinstance(expr, Member):
        return (expr.target,)
    return ()


def walk_expression(
    root: GMLExpression, *, enter_calls: bool = False, enter_grids: bool = False
) -> Iterator[GMLExpression]:
    """Visit nodes in source order without consuming the Python stack on long access chains."""
    pending = [root]
    while pending:
        node = pending.pop()
        yield node
        if enter_calls and isinstance(node, Call):
            pending.extend(reversed(node.args))
            pending.append(node.callee)
        elif enter_grids and isinstance(node, DSGridAccess):
            pending.extend((node.y_index, node.x_index, node.target))
        else:
            pending.extend(reversed(expression_children(node)))
