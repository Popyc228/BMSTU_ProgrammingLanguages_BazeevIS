class VMRuntimeError(Exception):
    pass


def run(compiler):
    stack = []
    variables = [None] * len(compiler.names)
    code = compiler.code
    ip = 0
    output = []

    while ip < len(code):
        instr = code[ip]
        ip += 1
        op, arg = instr.op, instr.arg

        match op:
            case "LOAD_CONST":
                stack.append(compiler.consts[arg])
            case "LOAD_VAR":
                v = variables[arg]
                if v is None:
                    raise VMRuntimeError(
                        f"переменная с индексом {arg} не инициализирована")
                stack.append(v)
            case "STORE_VAR":
                variables[arg] = stack.pop()
            case "ADD":
                r = stack.pop(); l = stack.pop(); stack.append(l + r)
            case "SUB":
                r = stack.pop(); l = stack.pop(); stack.append(l - r)
            case "MUL":
                r = stack.pop(); l = stack.pop(); stack.append(l * r)
            case "DIV":
                r = stack.pop(); l = stack.pop(); stack.append(l / r)
            case "MOD":
                r = stack.pop(); l = stack.pop(); stack.append(l % r)
            case "UMINUS":
                stack.append(-stack.pop())
            case "NOT":
                stack.append(not stack.pop())
            case "EQ":
                r = stack.pop(); l = stack.pop(); stack.append(l == r)
            case "NE":
                r = stack.pop(); l = stack.pop(); stack.append(l != r)
            case "LT":
                r = stack.pop(); l = stack.pop(); stack.append(l < r)
            case "GT":
                r = stack.pop(); l = stack.pop(); stack.append(l > r)
            case "LE":
                r = stack.pop(); l = stack.pop(); stack.append(l <= r)
            case "GE":
                r = stack.pop(); l = stack.pop(); stack.append(l >= r)
            case "AND":
                r = stack.pop(); l = stack.pop()
                stack.append(bool(l) and bool(r))
            case "OR":
                r = stack.pop(); l = stack.pop()
                stack.append(bool(l) or bool(r))
            case "BUILD_LIST":
                items = [stack.pop() for _ in range(arg)][::-1]
                stack.append(items)
            case "GET_INDEX":
                index = stack.pop()
                container = stack.pop()
                stack.append(container[index])
            case "STORE_INDEX":
                value = stack.pop()
                index = stack.pop()
                container = stack.pop()
                container[index] = value
            case "JUMP_IF_FALSE":
                if not stack.pop():
                    ip = arg
            case "JUMP_FWD" | "LOOP":
                ip = arg
            case "PRINT":
                v = stack.pop()
                print(v)
                output.append(v)
            case "HALT":
                break
            case _:
                raise VMRuntimeError(f"неизвестная инструкция: {op}")

    if stack:
        raise VMRuntimeError(f"стек не пуст после HALT: {stack}")
    return output
