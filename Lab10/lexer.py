from tokens import Token, KEYWORDS, OP_SINGLE, SEP, DOUBLE, ESCAPES


class LexError(Exception):
    def __init__(self, message, line, col):
        super().__init__(message)
        self.message, self.line, self.col = message, line, col

    def __str__(self):
        return f"LexError [{self.line}:{self.col}]: {self.message}"


def is_ident_start(ch):
    return ("A" <= ch <= "Z" or "a" <= ch <= "z"
            or "А" <= ch <= "Я" or "а" <= ch <= "я"
            or ch in "Ёё" or ch == "_")


def is_ident_char(ch):
    return is_ident_start(ch) or "0" <= ch <= "9"


class Lexer:
    def __init__(self, source):
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1

    def advance(self):
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def peek(self, offset=0):
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def tokenize(self):
        tokens, errors = [], []
        while self.pos < len(self.src):
            ch = self.peek()
            try:
                if ch.isspace():
                    self.advance()
                elif ch == "/" and self.peek(1) == "/":
                    self.skip_line_comment()
                elif ch == "/" and self.peek(1) == "*":
                    self.skip_block_comment()
                elif ch.isdigit() or (ch == "." and self.peek(1).isdigit()):
                    tokens.append(self.read_number())
                elif is_ident_start(ch):
                    tokens.append(self.read_identifier())
                elif ch == '"':
                    tokens.append(self.read_string())
                elif ch in OP_SINGLE:
                    tokens.append(self.read_operator())
                elif ch in SEP:
                    tokens.append(self.read_separator())
                else:
                    raise LexError(f"недопустимый символ {ch!r}",
                                   self.line, self.col)
            except LexError as e:
                errors.append(e)
                if self.pos < len(self.src) and self.src[self.pos] == ch:
                    self.advance()
        tokens.append(Token("EOF", "", self.line, self.col))
        return tokens, errors

    def read_operator(self):
        line, col = self.line, self.col
        one = self.advance()
        two = one + self.peek()
        if two in DOUBLE:
            self.advance()
            return Token("OP", two, line, col)
        return Token("OP", one, line, col)

    def read_separator(self):
        line, col = self.line, self.col
        ch = self.advance()
        return Token("SEP", ch, line, col)

    def read_number(self):
        line, col, start = self.line, self.col, self.pos
        kind = "INT"
        if self.peek() == "0" and self.peek(1) and self.peek(1) in "xXbB":
            prefix = self.advance() + self.advance()
            digits = ("0123456789abcdefABCDEF"
                      if prefix.lower() == "0x" else "01")
            if not self.peek() or self.peek() not in digits:
                raise LexError(f"ожидаются цифры после {prefix!r}",
                               line, col)
            while self.peek() and self.peek() in digits:
                self.advance()
        else:
            while self.peek().isdigit():
                self.advance()
            if self.peek() == "." and self.peek(1).isdigit():
                self.advance()
                while self.peek().isdigit():
                    self.advance()
                kind = "FLOAT"
            if self.peek() and self.peek() in "eE":
                self.advance()
                if self.peek() and self.peek() in "+-":
                    self.advance()
                if not self.peek().isdigit():
                    raise LexError("ожидаются цифры в экспоненте",
                                   self.line, self.col)
                while self.peek().isdigit():
                    self.advance()
                kind = "FLOAT"
        lexeme = self.src[start:self.pos]
        return Token(kind, lexeme, line, col)

    def read_identifier(self):
        line, col, start = self.line, self.col, self.pos
        while self.peek() and is_ident_char(self.peek()):
            self.advance()
        lexeme = self.src[start:self.pos]
        kind = "KW" if lexeme in KEYWORDS else "ID"
        return Token(kind, lexeme, line, col)

    def read_string(self):
        line, col = self.line, self.col
        self.advance()
        parts = []
        while True:
            ch = self.peek()
            if ch == "":
                raise LexError("незакрытый строковый литерал", line, col)
            if ch == "\n":
                raise LexError("перевод строки внутри литерала",
                               self.line, self.col)
            if ch == '"':
                self.advance()
                return Token("STR", "".join(parts), line, col)
            if ch == "\\":
                esc_line, esc_col = self.line, self.col
                self.advance()
                esc = self.peek()
                if esc not in ESCAPES:
                    raise LexError(
                        f"неизвестная escape-последовательность \\{esc}",
                        esc_line, esc_col)
                parts.append(ESCAPES[esc])
                self.advance()
            else:
                parts.append(self.advance())

    def skip_line_comment(self):
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self):
        line, col = self.line, self.col
        self.advance(); self.advance()
        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance(); self.advance(); return
            self.advance()
        raise LexError("незакрытый блочный комментарий", line, col)
