from ast_nodes import (
    Number, Variable, BinOp, UnaryOp, ListLiteral,
    Subscript, Assign, SubscriptAssign, Print, If, While,
)


class Parser:
    def __init__(self, toks):
        self.toks = toks
        self.pos = 0

    def peek(self, k=0):
        j = self.pos + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

    def advance(self):
        t = self.peek()
        if t.kind != "EOF":
            self.pos += 1
        return t

    def match(self, kind, val=None):
        t = self.peek()
        if t.kind == kind and (val is None or t.value == val):
            self.pos += 1
            return t
        return None

    def expect(self, kind, val=None):
        t = self.match(kind, val)
        if t is None:
            got = self.peek()
            raise SyntaxError(
                f"ожидалось {val or kind}, получено {got.value!r} "
                f"в [{got.line}:{got.col}]")
        return t

    def parse_program(self):
        stmts = []
        while self.peek().kind != "EOF":
            stmts.append(self.parse_statement())
            if self.peek().kind == "EOF":
                break
            self.expect("OP", ";")
        return stmts

    def parse_block(self):
        self.expect("OP", "{")
        stmts = []
        while self.peek().kind != "EOF" and not (
                self.peek().kind == "OP" and self.peek().value == "}"):
            stmts.append(self.parse_statement())
            if self.peek().kind == "OP" and self.peek().value == ";":
                self.advance()
        self.expect("OP", "}")
        return stmts

    def parse_statement(self):
        t = self.peek()
        if t.kind == "KW":
            if t.value == "if":
                return self.parse_if()
            if t.value == "while":
                return self.parse_while()
            if t.value == "print":
                return self.parse_print()
        if t.kind == "NAME":
            nxt = self.peek(1)
            if nxt.kind == "OP" and nxt.value == "=":
                name = self.advance().value
                self.advance()
                return Assign(name=name, expr=self.parse_expr())
            if nxt.kind == "OP" and nxt.value == "[":
                name = self.advance().value
                self.advance()
                index = self.parse_expr()
                self.expect("OP", "]")
                self.expect("OP", "=")
                return SubscriptAssign(
                    target=Variable(name), index=index,
                    expr=self.parse_expr())
        raise SyntaxError(
            f"неожиданный токен {t.value!r} в [{t.line}:{t.col}]")

    def parse_if(self):
        self.expect("KW", "if")
        cond = self.parse_expr()
        then_body = self.parse_block()
        else_body = []
        if self.peek().kind == "KW" and self.peek().value == "else":
            self.advance()
            else_body = self.parse_block()
        return If(condition=cond, then_body=then_body, else_body=else_body)

    def parse_while(self):
        self.expect("KW", "while")
        cond = self.parse_expr()
        body = self.parse_block()
        return While(condition=cond, body=body)

    def parse_print(self):
        self.expect("KW", "print")
        if self.peek().kind == "OP" and self.peek().value == "(":
            self.advance()
            expr = self.parse_expr()
            self.expect("OP", ")")
        else:
            expr = self.parse_expr()
        return Print(expr=expr)

    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        while self.peek().kind == "KW" and self.peek().value == "or":
            self.advance()
            node = BinOp("or", node, self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_not()
        while self.peek().kind == "KW" and self.peek().value == "and":
            self.advance()
            node = BinOp("and", node, self.parse_not())
        return node

    def parse_not(self):
        if self.peek().kind == "KW" and self.peek().value == "not":
            self.advance()
            return UnaryOp("not", self.parse_not())
        return self.parse_cmp()

    def parse_cmp(self):
        node = self.parse_add()
        while self.peek().kind == "OP" and self.peek().value in (
                "==", "!=", "<", ">", "<=", ">="):
            op = self.advance().value
            node = BinOp(op, node, self.parse_add())
        return node

    def parse_add(self):
        node = self.parse_mul()
        while self.peek().kind == "OP" and self.peek().value in ("+", "-"):
            op = self.advance().value
            node = BinOp(op, node, self.parse_mul())
        return node

    def parse_mul(self):
        node = self.parse_unary()
        while self.peek().kind == "OP" and self.peek().value in ("*", "/", "%"):
            op = self.advance().value
            node = BinOp(op, node, self.parse_unary())
        return node

    def parse_unary(self):
        if self.peek().kind == "OP" and self.peek().value == "-":
            self.advance()
            return UnaryOp("-", self.parse_unary())
        return self.parse_postfix()

    def parse_postfix(self):
        node = self.parse_primary()
        while self.peek().kind == "OP" and self.peek().value == "[":
            self.advance()
            index = self.parse_expr()
            self.expect("OP", "]")
            node = Subscript(target=node, index=index)
        return node

    def parse_primary(self):
        t = self.peek()
        if t.kind == "NUMBER":
            self.advance()
            if "." in t.value:
                return Number(float(t.value))
            return Number(int(t.value))
        if t.kind == "NAME":
            self.advance()
            return Variable(t.value)
        if t.kind == "OP" and t.value == "(":
            self.advance()
            node = self.parse_expr()
            self.expect("OP", ")")
            return node
        if t.kind == "OP" and t.value == "[":
            self.advance()
            elements = []
            if not (self.peek().kind == "OP" and self.peek().value == "]"):
                elements.append(self.parse_expr())
                while self.peek().kind == "OP" and self.peek().value == ",":
                    self.advance()
                    elements.append(self.parse_expr())
            self.expect("OP", "]")
            return ListLiteral(elements)
        raise SyntaxError(
            f"неожиданный токен {t.value!r} в [{t.line}:{t.col}]")
