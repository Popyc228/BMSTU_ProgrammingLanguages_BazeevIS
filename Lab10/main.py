import sys
from pathlib import Path
from lexer import Lexer

DEFAULT = '''программа
    счёт : целое = 0;
    пока (счёт < 10) {
        если (счёт % 2 == 0) {
            печать("чётное\\n");
        } иначе {
            счёт += 1;
        }
    }
конец
'''


def print_table(tokens):
    print(f"{'No':>3} | {'Лексема':<22} | {'Тип':<6} | "
          f"{'Строка':>6} | {'Столбец':>7}")
    print("-" * 62)
    for i, t in enumerate(tokens, 1):
        print(f"{i:>3} | {t.value!r:<22} | {t.type:<6} | "
              f"{t.line:>6} | {t.col:>7}")


def main():
    if len(sys.argv) > 1:
        source = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        source = DEFAULT
    L = Lexer(source)
    tokens, errors = L.tokenize()
    print_table(tokens)
    if errors:
        print("\nОшибки:")
        for e in errors:
            print(f"  {e}")
    else:
        print("\nОшибок не найдено.")


if __name__ == "__main__":
    main()
