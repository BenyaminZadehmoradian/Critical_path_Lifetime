#!/usr/bin/env python3
"""Hand-assembled RV32I firmware for the picorv32 activity simulation (run 6).

No RISC-V toolchain is needed. The program loops forever over ALU, shift, load, store and
branch instructions so that the datapath toggles under a mixed workload; it never traps.
Writes firmware.hex (one 32-bit word per line, $readmemh format). Encodings are checked
against reference words in the self-test at the bottom (python3 make_picorv32_firmware.py).
"""
import sys

OP = {"lui": 0x37, "jal": 0x6F, "op": 0x33, "opimm": 0x13, "load": 0x03, "store": 0x23, "branch": 0x63}


def r(funct7, rs2, rs1, funct3, rd):
    return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | OP["op"]


def i(imm, rs1, funct3, rd, op):
    return ((imm & 0xFFF) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | OP[op]


def s(imm, rs2, rs1, funct3):
    return (((imm >> 5) & 0x7F) << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | ((imm & 0x1F) << 7) | OP["store"]


def b(imm, rs2, rs1, funct3):
    imm &= 0x1FFF
    return (((imm >> 12) & 1) << 31) | (((imm >> 5) & 0x3F) << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) \
        | (((imm >> 1) & 0xF) << 8) | (((imm >> 11) & 1) << 7) | OP["branch"]


def jal(imm, rd):
    imm &= 0x1FFFFF
    return (((imm >> 20) & 1) << 31) | (((imm >> 1) & 0x3FF) << 21) | (((imm >> 11) & 1) << 20) \
        | (((imm >> 12) & 0xFF) << 12) | (rd << 7) | OP["jal"]


def lui(imm20, rd):
    return ((imm20 & 0xFFFFF) << 12) | (rd << 7) | OP["lui"]


addi = lambda rd, rs1, imm: i(imm, rs1, 0, rd, "opimm")
andi = lambda rd, rs1, imm: i(imm, rs1, 7, rd, "opimm")
xori = lambda rd, rs1, imm: i(imm, rs1, 4, rd, "opimm")
slli = lambda rd, rs1, sh: i(sh, rs1, 1, rd, "opimm")
srli = lambda rd, rs1, sh: i(sh, rs1, 5, rd, "opimm")
add = lambda rd, rs1, rs2: r(0, rs2, rs1, 0, rd)
sub = lambda rd, rs1, rs2: r(0x20, rs2, rs1, 0, rd)
xor = lambda rd, rs1, rs2: r(0, rs2, rs1, 4, rd)
or_ = lambda rd, rs1, rs2: r(0, rs2, rs1, 6, rd)
and_ = lambda rd, rs1, rs2: r(0, rs2, rs1, 7, rd)
sll = lambda rd, rs1, rs2: r(0, rs2, rs1, 1, rd)
srl = lambda rd, rs1, rs2: r(0, rs2, rs1, 5, rd)
lw = lambda rd, rs1, imm: i(imm, rs1, 2, rd, "load")
sw = lambda rs2, rs1, imm: s(imm, rs2, rs1, 2)
bne = lambda rs1, rs2, imm: b(imm, rs2, rs1, 1)
beq = lambda rs1, rs2, imm: b(imm, rs2, rs1, 0)

# Program (word addresses). Data area at 0x1000 (within the 16 KiB memory of the testbench).
PROG = [
    addi(1, 0, 0),          # 00 x1 = 0           loop counter
    lui(1, 2),              # 04 x2 = 0x1000      data base
    addi(3, 0, 1),          # 08 x3 = 1           accumulator
    addi(8, 0, 0x55),       # 0c x8 = 0x55        pattern
    # loop:
    add(3, 3, 1),           # 10 x3 += x1
    xor(4, 3, 8),           # 14 x4 = x3 ^ x8
    slli(5, 4, 3),          # 18 x5 = x4 << 3
    srli(6, 5, 1),          # 1c x6 = x5 >> 1
    sub(9, 6, 3),           # 20 x9 = x6 - x3
    or_(10, 9, 4),          # 24 x10 = x9 | x4
    and_(11, 10, 5),        # 28 x11 = x10 & x5
    sw(6, 2, 0),            # 2c mem[x2+0] = x6
    sw(11, 2, 4),           # 30 mem[x2+4] = x11
    lw(7, 2, 0),            # 34 x7 = mem[x2+0]
    lw(12, 2, 4),           # 38 x12 = mem[x2+4]
    add(3, 3, 7),           # 3c x3 += x7
    xor(8, 8, 12),          # 40 x8 ^= x12        pattern evolves
    addi(1, 1, 1),          # 44 x1 += 1
    andi(1, 1, 0xFF),       # 48 x1 &= 0xff       bounded counter
    bne(1, 0, 8),           # 4c if x1 != 0 goto 0x54 (skip the re-seed)
    addi(3, 0, 1),          # 50 x3 = 1           re-seed every 256 iterations
    jal(-0x44, 0),          # 54 goto loop (0x10)
]


# Workload-sensitivity study (activity-9):
#   constant: the same instructions, but the loop jumps back to 0x00 and re-initialises x1, x3, x8
#             every iteration, so every iteration computes and stores exactly the same values
#   idle    : "jal x0, 0" at the reset address: the core fetches one instruction forever
PROG_CONST = PROG[:-1] + [jal(-0x54, 0)]     # 54 goto 0x00
PROG_IDLE = [jal(0, 0)]                     # 00 goto 0x00
VARIANTS = {"firmware.hex": PROG, "firmware_const.hex": PROG_CONST, "firmware_idle.hex": PROG_IDLE}


def selftest():
    assert addi(1, 0, 5) == 0x00500093
    assert addi(0, 0, 0) == 0x00000013           # nop
    assert jal(-4, 0) == 0xFFDFF06F              # jal x0, -4
    assert lui(1, 2) == 0x00001137               # lui x2, 1
    assert sw(6, 2, 0) == 0x00612023             # sw x6, 0(x2)
    assert lw(7, 2, 0) == 0x00012383             # lw x7, 0(x2)
    assert bne(1, 0, 8) == 0x00009463            # bne x1, x0, +8
    assert add(3, 3, 1) == 0x001181B3
    assert sub(9, 6, 3) == 0x403304B3
    assert srli(6, 5, 1) == 0x0012D313
    assert andi(1, 1, 0xFF) == 0x0FF0F093
    assert PROG[-1] == jal(-(0x54 - 0x10), 0)
    assert jal(0, 0) == 0x0000006F               # jal x0, 0
    assert len(PROG_CONST) == len(PROG) and PROG_CONST[:-1] == PROG[:-1]
    return True


if __name__ == "__main__":
    selftest()
    from pathlib import Path
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    for name, prog in VARIANTS.items():
        with open(outdir / name, "w", encoding="utf-8") as fh:
            for w in prog:
                fh.write(f"{w:08x}\n")
        print(f"{len(prog)} words -> {outdir / name}")
