from tokens import Token, KEYWORDS

TWO = {"**", "==", "!=", "<=", ">=", "//", "+=", "-=", "*=", "/="}
SINGLE = set("+-*/%<>=()[]{},;:")


def tokenize(src):
    toks = []
    i, n = 0, len(src)
    line, col = 1, 1

    def adv(k=1):
        nonlocal i, line, col
        for _ in range(k):
            if i < n and src[i] == "\n":
                line += 1; col = 1
            else:
                col += 1
            i += 1

    while i < n:
        c = src[i]
        if c in " \t\r\n":
            adv(); continue
        if c == "#":
            while i < n and src[i] != "\n":
                adv()
            continue
        if src[i:i+2] in TWO:
            toks.append(Token("OP", src[i:i+2], line, col))
            adv(2); continue
        if c in SINGLE:
            toks.append(Token("OP", c, line, col))
            adv(); continue
        if c.isdigit():
            sl, sc = line, col
            d0 = i
            while i < n and src[i].isdigit():
                adv()
            if i < n and src[i] == ".":
                adv()
                while i < n and src[i].isdigit():
                    adv()
            toks.append(Token("NUMBER", src[d0:i], sl, sc))
            continue
        if c.isalpha() or c == "_":
            sl, sc = line, col
            s0 = i
            while i < n and (src[i].isalnum() or src[i] == "_"):
                adv()
            text = src[s0:i]
            toks.append(Token("KW" if text in KEYWORDS else "NAME",
                              text, sl, sc))
            continue
        raise SyntaxError(f"недопустимый символ {c!r} в [{line}:{col}]")

    toks.append(Token("EOF", "", line, col))
    return toks
