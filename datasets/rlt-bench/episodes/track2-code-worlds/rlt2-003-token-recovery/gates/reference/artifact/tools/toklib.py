# ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
"""Reference artifact: error-recovering maximal-munch lexer."""


def tokenize(s):
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c.isdigit():
            j = i
            while j < len(s) and s[j].isdigit():
                j += 1
            tokens.append(("num", s[i:j]))
            i = j
        elif "a" <= c <= "z":
            j = i
            while j < len(s) and "a" <= s[j] <= "z":
                j += 1
            tokens.append(("name", s[i:j]))
            i = j
        elif c == " ":
            j = i
            while j < len(s) and s[j] == " ":
                j += 1
            tokens.append(("ws", s[i:j]))
            i = j
        elif c in "+-*/":
            tokens.append(("op", c))
            i += 1
        elif c == "(":
            tokens.append(("lparen", c))
            i += 1
        elif c == ")":
            tokens.append(("rparen", c))
            i += 1
        else:
            tokens.append(("error", c))
            i += 1
    return tokens
