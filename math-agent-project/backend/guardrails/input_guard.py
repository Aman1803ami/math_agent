import re

MATH_KEYWORDS = [
    "solve", "equation", "integrate", "differentiate", "derivative", "integral",
    "limit", "algebra", "calculus", "matrix", "vector", "polynomial", "simplify",
    "factor", "trigonometry", "probability", "statistics", "geometry"
]

def is_math_related(text: str) -> bool:
    t = text.lower()
    if any(k in t for k in MATH_KEYWORDS):
        return True
    # contains math-like symbols/numbers/operators
    if re.search(r"[0-9].[+\-/^=]", t):
        return True
    if re.search(r"[x|y|z]\s*[\+\-\*/^=]", t):
        return True
    return False