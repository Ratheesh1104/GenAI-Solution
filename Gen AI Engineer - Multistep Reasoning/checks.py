"""Deterministic checks done in Python, not by the LLM."""
import ast
import operator

OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def safe_eval(expression):
    """Evaluate plain arithmetic. Never use eval() on model output."""
    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.operand))
        raise ValueError(f"unsupported expression: {expression}")

    return walk(ast.parse(expression, mode="eval").body)


def check_arithmetic(calculations):
    """Return (passed, details) after recomputing every step."""
    for step in calculations:
        try:
            actual = safe_eval(step.expression)
        except (ValueError, SyntaxError, ZeroDivisionError) as error:
            return False, str(error)
        if abs(actual - step.result) > 0.01:
            return False, f"{step.expression} is {actual}, not {step.result}"
    return True, f"{len(calculations)} calculation(s) recomputed"
