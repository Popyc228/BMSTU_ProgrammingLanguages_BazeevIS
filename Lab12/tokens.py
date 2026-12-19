from dataclasses import dataclass


@dataclass
class Token:
    kind: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f"{self.kind}:{self.value!r}@{self.line}:{self.col}"


KEYWORDS = {"if", "else", "while", "print", "and", "or", "not", "True", "False"}
