# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference solution: recursive-descent evaluator on top of the invented
error-recovering lexer."""

import toklib


class _Bad(Exception):
    pass


class _Parser:
    def __init__(self, tokens):
        self.tokens = [t for t in tokens if t[0] != "ws"]
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ("eof", "")

    def take(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def expr(self):
        value = self.term()
        while self.peek() == ("op", "+") or self.peek() == ("op", "-"):
            _, op = self.take()
            rhs = self.term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def term(self):
        value = self.factor()
        while self.peek() == ("op", "*") or self.peek() == ("op", "/"):
            _, op = self.take()
            rhs = self.factor()
            value = value * rhs if op == "*" else value / rhs
        return value

    def factor(self):
        kind, text = self.take()
        if (kind, text) == ("op", "-"):
            return -self.factor()
        if kind == "num":
            return int(text)
        if kind == "lparen":
            value = self.expr()
            if self.take()[0] != "rparen":
                raise _Bad
            return value
        raise _Bad


def eval_expr(s):
    tokens = toklib.tokenize(s)
    if any(kind == "error" for kind, _ in tokens):
        return None
    parser = _Parser(tokens)
    try:
        value = parser.expr()
    except (_Bad, ZeroDivisionError):
        return None
    if parser.peek()[0] != "eof":
        return None
    return value
