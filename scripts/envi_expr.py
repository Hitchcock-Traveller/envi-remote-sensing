"""Whitelisted numerical expression evaluation for ENVI verification specs."""

from __future__ import annotations

import ast
import operator
import re
from typing import TYPE_CHECKING, Any, Never

import numpy as np

if TYPE_CHECKING:
    from numpy.typing import NDArray

_FUNCTIONS = {
    "where": np.where,
    "clip": np.clip,
    "abs": np.abs,
    "isfinite": np.isfinite,
    "floor": np.floor,
    "float32": np.float32,
    "float64": np.float64,
}
_CONSTANTS = {"nan": np.nan, "float32": np.float32, "float64": np.float64}
_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.BitAnd: operator.and_,
    ast.BitOr: operator.or_,
}
_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
    ast.Invert: operator.invert,
}
_COMPARE_OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
}


class SafeExpressionError(ValueError):
    """Reject syntax outside the numerical expression whitelist."""


def _reject(message: str) -> Never:
    raise SafeExpressionError(message)


def _eval_name(node: ast.Name, inputs: dict[str, NDArray[Any]]) -> object:
    if node.id in inputs:
        return inputs[node.id]
    if node.id in _CONSTANTS:
        return _CONSTANTS[node.id]
    _reject(f"unknown name: {node.id}")


def _eval_compare(node: ast.Compare, inputs: dict[str, NDArray[Any]]) -> object:
    left = _eval_node(node.left, inputs)
    result: object = True
    for operation, comparator in zip(node.ops, node.comparators, strict=True):
        if type(operation) not in _COMPARE_OPS:
            _reject("comparison operator not allowed")
        right = _eval_node(comparator, inputs)
        compared = _COMPARE_OPS[type(operation)](left, right)
        result = np.logical_and(np.asarray(result), np.asarray(compared))
        left = right
    return result


def _eval_astype(
    node: ast.Call, func: ast.Attribute, inputs: dict[str, NDArray[Any]]
) -> object:
    if node.keywords or len(node.args) != 1:
        _reject("astype expects exactly one dtype argument")
    target = np.asarray(_eval_node(func.value, inputs))
    dtype = _eval_node(node.args[0], inputs)
    if dtype is not np.float32 and dtype is not np.float64:
        _reject(f"dtype not allowed: {dtype!r}")
    return target.astype(dtype)


def _eval_call(node: ast.Call, inputs: dict[str, NDArray[Any]]) -> object:
    if isinstance(node.func, ast.Attribute):
        if node.func.attr != "astype":
            _reject(f"method not allowed: {node.func.attr}")
        return _eval_astype(node, node.func, inputs)
    if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
        _reject(f"function not allowed: {ast.unparse(node.func)}")
    args = [_eval_node(arg, inputs) for arg in node.args]
    keywords = {
        keyword.arg: _eval_node(keyword.value, inputs)
        for keyword in node.keywords
        if keyword.arg is not None
    }
    if len(keywords) != len(node.keywords):
        _reject("expanded keyword arguments are not allowed")
    return _FUNCTIONS[node.func.id](*args, **keywords)


def _eval_node(node: ast.AST, inputs: dict[str, NDArray[Any]]) -> object:
    if isinstance(node, ast.Expression):
        value = _eval_node(node.body, inputs)
    elif isinstance(node, ast.Name):
        value = _eval_name(node, inputs)
    elif isinstance(node, ast.Constant):
        if not isinstance(node.value, bool | int | float):
            _reject(f"constant not allowed: {node.value!r}")
        value = node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        value = _BIN_OPS[type(node.op)](
            _eval_node(node.left, inputs), _eval_node(node.right, inputs)
        )
    elif isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        value = _UNARY_OPS[type(node.op)](_eval_node(node.operand, inputs))
    elif isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And | ast.Or):
        values = [_eval_node(item, inputs) for item in node.values]
        function = np.logical_and if isinstance(node.op, ast.And) else np.logical_or
        value = np.asarray(function.reduce([np.asarray(item) for item in values]))
    elif isinstance(node, ast.Compare):
        value = _eval_compare(node, inputs)
    elif isinstance(node, ast.Call):
        value = _eval_call(node, inputs)
    else:
        _reject(f"syntax not allowed: {type(node).__name__}")
    return value


def evaluate_expression(
    expression: str, inputs: dict[str, NDArray[Any]]
) -> NDArray[Any]:
    """Evaluate a numpy-style expression without Python eval or attribute access."""
    for name in inputs:
        if not re.fullmatch(r"b[1-9][0-9]*", name):
            _reject(f"invalid input variable: {name}")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        msg = f"invalid expression: {exc.msg}"
        raise SafeExpressionError(msg) from exc
    return np.asarray(_eval_node(tree, inputs))
