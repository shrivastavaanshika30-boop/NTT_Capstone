import sys
import os

COMP_TABLE = {
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "M":   "1110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "!M":  "1110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "-M":  "1110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "M+1": "1110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "M-1": "1110010",
    "D+A": "0000010",
    "D+M": "1000010",
    "D-A": "0010011",
    "D-M": "1010011",
    "A-D": "0000111",
    "M-D": "1000111",
    "D&A": "0000000",
    "D&M": "1000000",
    "D|A": "0010101",
    "D|M": "1010101",
}

DEST_TABLE = {
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "DM":  "011",
    "A":   "100",
    "AM":  "101",
    "MA":  "101",
    "AD":  "110",
    "DA":  "110",
    "AMD": "111",
    "ADM": "111",
    "MAD": "111",
    "MDA": "111",
    "DAM": "111",
    "DMA": "111",
}

JUMP_TABLE = {
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}

DEFAULT_SYMBOLS = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "R0": 0, "R1": 1, "R2": 2, "R3": 3, "R4": 4,
    "R5": 5, "R6": 6, "R7": 7, "R8": 8, "R9": 9,
    "R10": 10, "R11": 11, "R12": 12, "R13": 13, "R14": 14, "R15": 15,
    "SCREEN": 16384,
    "KBD": 24576,
}


def clean_line(raw_line: str) -> str:
    no_comment = raw_line.split("//", 1)[0]
    return no_comment.strip()


def parse_c_instruction(line: str, line_no: int):
    dest = ""
    rest = line

    if "=" in rest:
        dest_part, rest = rest.split("=", 1)
        dest = dest_part.strip()

    jump = ""
    if ";" in rest:
        comp_part, jump_part = rest.split(";", 1)
        comp = comp_part.strip()
        jump = jump_part.strip()
    else:
        comp = rest.strip()

    if comp not in COMP_TABLE:
        raise ValueError(f"Line {line_no}: Invalid comp expression '{comp}'")
    if dest not in DEST_TABLE:
        raise ValueError(f"Line {line_no}: Invalid dest expression '{dest}'")
    if jump not in JUMP_TABLE:
        raise ValueError(f"Line {line_no}: Invalid jump expression '{jump}'")

    return f"111{COMP_TABLE[comp]}{DEST_TABLE[dest]}{JUMP_TABLE[jump]}"


def assemble(asm_path: str):
    with open(asm_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    symbols = dict(DEFAULT_SYMBOLS)
    defined_labels = {}
    instructions = []

    # Pass 1: Record labels and collect non-label lines
    rom_address = 0
    for idx, raw in enumerate(raw_lines, start=1):
        line = clean_line(raw)
        if not line:
            continue

        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1].strip()
            if not label:
                raise ValueError(f"Line {idx}: Empty label definition")
            if label in defined_labels:
                print(
                    f"Warning: Line {idx}: duplicate label '({label})' "
                    f"(already defined at ROM {defined_labels[label]})."
                )
            else:
                defined_labels[label] = rom_address
            symbols[label] = rom_address
        else:
            instructions.append((idx, line))
            rom_address += 1

    # Pass 2: Translate A-instructions and C-instructions
    next_var_addr = 16
    binary_lines = []

    for line_no, line in instructions:
        if line.startswith("@"):
            operand = line[1:].strip()
            if not operand:
                raise ValueError(f"Line {line_no}: Empty @ operand")

            if operand.isdigit():
                addr_val = int(operand)
            else:
                if operand not in symbols:
                    symbols[operand] = next_var_addr
                    next_var_addr += 1
                addr_val = symbols[operand]

            if addr_val < 0 or addr_val > 32767:
                raise ValueError(f"Line {line_no}: Address {addr_val} out of 15-bit range")

            binary_lines.append(f"0{addr_val:015b}")
        else:
            binary_lines.append(parse_c_instruction(line, line_no))

    out_path = os.path.splitext(asm_path)[0] + ".hack"
    with open(out_path, "w", encoding="utf-8", newline="\n") as out_f:
        out_f.write("\n".join(binary_lines) + ("\n" if binary_lines else ""))

    print("Assembly successful!")
    print(f"Output: {os.path.basename(out_path)}")
    print(f"Total instructions: {len(binary_lines)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <program.asm>")
        sys.exit(1)
    assemble(sys.argv[1])