from dataclasses import dataclass
from typing import Any


@dataclass
class Number:
    value: Any


@dataclass
class Variable:
    name: str


@dataclass
class BinOp:
    op: str
    left: Any
    right: Any


@dataclass
class UnaryOp:
    op: str
    operand: Any


@dataclass
class ListLiteral:              # v4
    elements: list


@dataclass
class Subscript:                # v4
    target: Any
    index: Any


@dataclass
class Assign:
    name: str
    expr: Any


@dataclass
class SubscriptAssign:          # v4
    target: Any
    index: Any
    expr: Any


@dataclass
class Print:
    expr: Any


@dataclass
class If:
    condition: Any
    then_body: list
    else_body: list


@dataclass
class While:
    condition: Any
    body: list
