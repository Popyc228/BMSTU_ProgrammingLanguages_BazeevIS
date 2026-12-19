from dataclasses import dataclass
from ast_nodes import (
    Number, Variable, BinOp, UnaryOp, ListLiteral,
    Subscript, Assign, SubscriptAssign, Print, If, While,
)


@dataclass
class Instruction:
    op: str
    arg: int | None = None


class Compiler:
    def __init__(self):
        self.code: list[Instruction] = []
        self.consts: list = []
        self.names: dict[str, int] = {}

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def const_index(self, value):
        if value not in self.consts:
            self.consts.append(value)
        return self.consts.index(value)

    def var_index(self, name):
        if name not in self.names:
            self.names[name] = len(self.names)
        return self.names[name]

    def compile_expr(self, node):
        match node:
            case Number(value):
                self.emit("LOAD_CONST", self.const_index(value))
            case Variable(name):
                self.emit("LOAD_VAR", self.var_index(name))
            case BinOp(op, left, right):
                self.compile_expr(left)
                self.compile_expr(right)
                code = {
                    "+": "ADD", "-": "SUB", "*": "MUL",
                    "/": "DIV", "%": "MOD",
                    "==": "EQ", "!=": "NE",
                    "<": "LT", ">": "GT", "<=": "LE", ">=": "GE",
                    "and": "AND", "or": "OR",
                }[op]
                self.emit(code)
            case UnaryOp(op, operand):
                self.compile_expr(operand)
                self.emit({"-": "UMINUS", "not": "NOT"}[op])
            case ListLiteral(elements):
                for el in elements:
                    self.compile_expr(el)
                self.emit("BUILD_LIST", len(elements))
            case Subscript(target, index):
                self.compile_expr(target)
                self.compile_expr(index)
                self.emit("GET_INDEX")
            case _:
                raise TypeError(f"неизвестный узел: {node!r}")

    def compile_stmt(self, node):
        match node:
            case Assign(name, expr):
                self.compile_expr(expr)
                self.emit("STORE_VAR", self.var_index(name))
            case SubscriptAssign(target, index, expr):
                self.compile_expr(target)
                self.compile_expr(index)
                self.compile_expr(expr)
                self.emit("STORE_INDEX")
            case Print(expr):
                self.compile_expr(expr)
                self.emit("PRINT")
            case If(condition, then_body, else_body):
                self.compile_expr(condition)
                patch_then = self.emit("JUMP_IF_FALSE")
                for s in then_body:
                    self.compile_stmt(s)
                patch_end = self.emit("JUMP_FWD")
                self.code[patch_then].arg = len(self.code)
                for s in else_body:
                    self.compile_stmt(s)
                self.code[patch_end].arg = len(self.code)
            case While(condition, body):
                loop_start = len(self.code)
                self.compile_expr(condition)
                patch_exit = self.emit("JUMP_IF_FALSE")
                for s in body:
                    self.compile_stmt(s)
                self.emit("LOOP", loop_start)
                self.code[patch_exit].arg = len(self.code)
            case _:
                raise TypeError(f"неизвестный оператор: {node!r}")
