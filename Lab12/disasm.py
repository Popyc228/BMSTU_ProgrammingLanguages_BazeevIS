def disasm(compiler):
    lines = []
    for index, instr in enumerate(compiler.code):
        arg = "" if instr.arg is None else f"  {instr.arg}"
        lines.append(f"{index:2d}  {instr.op:<14}{arg}")
    return "\n".join(lines)
