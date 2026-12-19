import sys
from lexer import tokenize
from parser import Parser
from compiler import Compiler
from vm import run
from disasm import disasm


def compile_source(source):
    toks = tokenize(source)
    stmts = Parser(toks).parse_program()
    c = Compiler()
    for s in stmts:
        c.compile_stmt(s)
    c.emit("HALT")
    return c


def repl():
    print("mini-Python REPL. Пустая строка — выход.")
    while True:
        try:
            line = input(">>> ")
        except EOFError:
            break
        if not line.strip():
            break
        try:
            c = compile_source(line)
            print(disasm(c))
            run(c)
        except Exception as e:
            print(f"ошибка: {e}")


def main():
    if len(sys.argv) < 2:
        repl()
        return 0
    with open(sys.argv[1], encoding="utf-8") as f:
        src = f.read()
    c = compile_source(src)
    print(disasm(c))
    print("--- исполнение ---")
    run(c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
