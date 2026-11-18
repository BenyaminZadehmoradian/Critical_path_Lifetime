#!/bin/sh
# Builds ../firmware_dhry.hex (one 32-bit word per line, $readmemh) for tier dhry of run_activity.tcl.
# Needs riscv64-unknown-elf-gcc with the rv32i/ilp32 multilib (Ubuntu package gcc-riscv64-unknown-elf).
# RV32I only (the default picorv32 has no multiplier): mul/div come from libgcc.
set -e
cd "$(dirname "$0")"
P=${TOOLCHAIN_PREFIX:-riscv64-unknown-elf-}
CFLAGS="-O3 -march=rv32i -mabi=ilp32 -DTIME -DRISCV -DUSE_MYSTDLIB -DDHRY_RUNS=1000000000 -ffreestanding -nostdlib -fno-builtin"
for f in dhry_1 dhry_2 stdlib; do ${P}gcc $CFLAGS -c -o $f.o $f.c; done
${P}gcc -march=rv32i -mabi=ilp32 -c -o start.o start.S
${P}gcc -march=rv32i -mabi=ilp32 -nostdlib -Wl,-T,sections.lds,-Map,dhry.map -o dhry.elf start.o dhry_1.o dhry_2.o stdlib.o -lgcc
${P}objcopy -O binary dhry.elf dhry.bin
python3 - <<'PY'
import struct
b = open("dhry.bin", "rb").read()
b += b"\0" * (-len(b) % 4)
assert len(b) <= 96 * 1024, len(b)          # leaves 32 KiB of the 128 KiB memory for the stack
open("../firmware_dhry.hex", "w").write("\n".join("%08x" % w for w in struct.unpack("<%dI" % (len(b) // 4), b)) + "\n")
print("firmware_dhry.hex:", len(b) // 4, "words")
PY
rm -f *.o dhry.elf dhry.bin dhry.map
