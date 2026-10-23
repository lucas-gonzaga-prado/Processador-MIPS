#!/usr/bin/env python3
"""Assembler for the 32-bit ISA implemented by Processador.v and ucontrole.v."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

OPCODE = {
    "ADD": 0, "ADDI": 1, "SUB": 2, "SUBI": 3,
    "MUL": 4, "MULI": 5, "DIV": 6, "DIVI": 7,
    "AND": 8, "ANDI": 9, "OR": 10, "ORI": 11,
    "NOR": 12, "XNOR": 13, "SL": 14, "SR": 15,
    "MOV": 16, "MOVI": 17, "LOADR": 18, "LOADD": 19,
    "LOADI": 20, "STORER": 21, "STORED": 22, "STOREI": 23,
    "PUSH": 24, "POP": 25, "BEQ": 26, "BNE": 27,
    "BLT": 28, "BGT": 29, "JMP": 30, "JAL": 31,
    "JR": 32, "IN": 33, "OUT": 34, "NOP": 35, "HLT": 36,
}

REG3 = {"ADD", "SUB", "MUL", "DIV", "AND", "OR", "NOR", "XNOR"}
IMM14 = {"ADDI", "SUBI", "MULI", "DIVI", "ANDI", "ORI", "SL", "SR", "LOADD", "STORED"}
REG2 = {"MOV", "LOADR", "STORER"}
IMM20 = {"MOVI", "LOADI", "STOREI"}
REG1 = {"PUSH", "POP", "JR", "IN"}
BRANCH = {"BEQ", "BNE", "BLT", "BGT"}
JUMP = {"JMP", "JAL"}
NO_ARGS = {"NOP", "HLT"}


def immediate(text: str, width: int) -> int:
    try:
        value = int(text, 16) if re.fullmatch(r"-?0[xX][0-9a-fA-F]+", text) else int(text, 10)
    except ValueError as exc:
        raise ValueError(f"imediato inválido: {text!r}") from exc
    # Accept signed values and raw unsigned bit patterns (for example 0xFFFFF).
    if not -(1 << (width - 1)) <= value < (1 << width):
        raise ValueError(f"imediato {text!r} não cabe em {width} bits")
    return value & ((1 << width) - 1)


def register(text: str) -> int:
    match = re.fullmatch(r"R(\d+)", text, re.IGNORECASE)
    if not match:
        raise ValueError(f"registrador inválido: {text!r}; use R0 a R63")
    value = int(match.group(1))
    if value > 63:
        raise ValueError(f"registrador fora do intervalo R0 a R63: {text!r}")
    return value


def parse_source(source: str) -> tuple[list[tuple[int, str, list[str]]], dict[str, int]]:
    instructions: list[tuple[int, str, list[str]]] = []
    labels: dict[str, int] = {}
    for line_number, raw in enumerate(source.splitlines(), 1):
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        label_match = re.match(r"^(\w+):\s*(.*)$", line)
        if label_match:
            name, line = label_match.groups()
            if name in labels:
                raise ValueError(f"linha {line_number}: rótulo repetido: {name}")
            labels[name] = len(instructions)
            line = line.strip()
            if not line:
                continue
        tokens = [part for part in re.split(r"[\s,]+", line) if part]
        mnemonic = tokens[0].upper()
        if mnemonic not in OPCODE:
            raise ValueError(f"linha {line_number}: instrução desconhecida: {tokens[0]!r}")
        instructions.append((line_number, mnemonic, tokens))
    return instructions, labels


def assemble(source: str) -> list[tuple[int, str, int]]:
    instructions, labels = parse_source(source)
    binary: list[tuple[int, str, int]] = []
    for address, (line_number, mnemonic, tokens) in enumerate(instructions):
        operands = tokens[1:]
        expected = (3 if mnemonic in REG3 | IMM14 | BRANCH else
                    2 if mnemonic in REG2 | IMM20 else
                    1 if mnemonic in REG1 | JUMP | {"OUT"} else
                    0 if mnemonic in NO_ARGS else -1)
        if len(operands) != expected:
            raise ValueError(f"linha {line_number}: {mnemonic} espera {expected} operando(s), recebeu {len(operands)}")

        word = OPCODE[mnemonic] << 26
        if mnemonic in REG3:
            word |= register(operands[0]) << 20
            word |= register(operands[1]) << 14
            word |= register(operands[2]) << 8
        elif mnemonic in IMM14:
            word |= register(operands[0]) << 20
            word |= register(operands[1]) << 14
            word |= immediate(operands[2], 14)
        elif mnemonic in REG2:
            word |= register(operands[0]) << 20
            word |= register(operands[1]) << 14
        elif mnemonic in IMM20:
            word |= register(operands[0]) << 20
            word |= immediate(operands[1], 20)
        elif mnemonic in REG1:
            word |= register(operands[0]) << 20
        elif mnemonic == "OUT":
            word |= register(operands[0]) << 14
        elif mnemonic in BRANCH:
            rs, rd, target = register(operands[0]), register(operands[1]), operands[2]
            if target not in labels:
                raise ValueError(f"linha {line_number}: rótulo não encontrado: {target!r}")
            offset = labels[target] - (address + 1)
            word |= rd << 20 | rs << 14 | immediate(str(offset), 14)
        elif mnemonic in JUMP:
            target = operands[0]
            if target not in labels:
                raise ValueError(f"linha {line_number}: rótulo não encontrado: {target!r}")
            word |= immediate(str(labels[target]), 26)

        binary.append((line_number, mnemonic, word))
    return binary


def main() -> int:
    parser = argparse.ArgumentParser(description="Converte assembly do processador em palavras binárias de 32 bits.")
    parser.add_argument("arquivo", type=Path, help="programa assembly de entrada (.asm)")
    parser.add_argument("-o", "--output", type=Path, default=Path("instrucoes.txt"),
                        help="arquivo binário de saída (padrão: instrucoes.txt)")
    parser.add_argument("--listing", action="store_true", help="mostra o endereço e o binário de cada instrução")
    args = parser.parse_args()

    try:
        result = assemble(args.arquivo.read_text(encoding="utf-8-sig"))
        args.output.write_text("".join(f"{word:032b}\n" for _, _, word in result), encoding="ascii", newline="\n")
    except (OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    if args.listing:
        for address, (line_number, mnemonic, word) in enumerate(result):
            print(f"{address:3d}  {word:032b}  linha {line_number}: {mnemonic}")
    print(f"OK: {len(result)} instruções gravadas em {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
