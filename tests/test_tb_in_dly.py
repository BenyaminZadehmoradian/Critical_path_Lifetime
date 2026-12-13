"""IN_DLY (timing-simulation stimulus, 2026-12-12) must not change what the DUT sees cycle by cycle.

Each testbench is run on the RTL with IN_DLY = 0 (the stimulus of all functional runs) and IN_DLY = 0.8 *
CLK_HALF_PERIOD (the timing variant of tier tightx); DUT outputs sampled at every rising edge must be identical.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

LOCAL = Path(__file__).resolve().parents[1] / "vivado" / "local_run"
ivl = pytest.mark.skipif(shutil.which("iverilog") is None, reason="iverilog not installed")

CASES = [
    ("tb_aes", "tb_bus_activity.v", "aes", "dut.read_data, dut.core.result", 0),
    ("tb_aes", "tb_bus_activity.v", "aes", "dut.read_data, dut.core.result", 1),
    ("tb_sha256", "tb_bus_activity.v", "sha256", "dut.read_data, dut.core.H0_reg", 0),
    ("tb_sha512", "tb_bus_activity.v", "sha512", "dut.read_data", 0),
    ("tb_chacha", "tb_bus_activity.v", "chacha", "dut.read_data", 0),
    ("tb_blake2s", "tb_bus_activity.v", "blake2s", "dut.read_data", 0),
    ("tb_xgmii_tx", "tb_axis_activity.v", "xgmii_tx", "dut.xgmii_txd, dut.xgmii_txc", 0),
    ("tb_picorv32_activity", "tb_picorv32_activity.v", "picorv32", "dut.mem_addr, dut.mem_wdata, dut.mem_valid", None),
    ("tb_serv_activity", "tb_serv_activity.v", "serv", "dut.o_ibus_adr, dut.o_dbus_dat", None),
]


def _trace(tmp, tb, tbfile, design, mon, wl, dly):
    sig = ", ".join(f"{tb}.{s.strip()}" for s in mon.split(","))
    out = tmp / f"{tb}_{wl}_{dly}.txt"
    (tmp / "mon.v").write_text(
        f'module mon; integer fh; initial fh = $fopen("{out}");\n'
        f'always @(posedge {tb}.clk) $fdisplay(fh, "%h", {{{sig}}});\n'
        "initial begin #20000; $fclose(fh); $finish; end endmodule\n", encoding="utf-8")
    P = [f"-P{tb}.IN_DLY={dly}"]
    if wl is not None:
        P.append(f"-P{tb}.WORKLOAD={wl}")
    else:
        P.append(f'-P{tb}.FIRMWARE="{LOCAL / "tb" / "firmware.hex"}"')
    srcs = [str(p) for p in sorted((LOCAL / "designs" / design).glob("*.v"))]
    subprocess.run(["iverilog", "-g2012", "-s", tb, "-s", "mon", *P, "-o", str(tmp / "a.vvp"),
                    str(LOCAL / "tb" / tbfile), str(tmp / "mon.v"), *srcs], check=True, capture_output=True)
    subprocess.run(["vvp", str(tmp / "a.vvp")], check=True, capture_output=True, timeout=300)
    return out.read_text(encoding="utf-8").splitlines()


@ivl
@pytest.mark.parametrize("tb,tbfile,design,mon,wl", CASES, ids=lambda v: str(v))
def test_in_dly_cycle_equivalent(tmp_path, tb, tbfile, design, mon, wl):
    a = _trace(tmp_path, tb, tbfile, design, mon, wl, 0.0)
    b = _trace(tmp_path, tb, tbfile, design, mon, wl, 4.0)
    assert len(a) > 1000 and a == b
    assert len(set(a)) > 2 or wl == 2   # the trace moves (the comparison is not of two constant streams)


def test_timing_variant_passes_in_dly():
    tcl = (LOCAL / "run_activity.tcl").read_text(encoding="utf-8")
    assert '-generic_top "IN_DLY=[expr {0.8 * $half}]"' in tcl
    for f in ("tb_bus_activity.v", "tb_axis_activity.v", "tb_picorv32_activity.v", "tb_serv_activity.v"):
        assert "parameter IN_DLY = 0.0" in (LOCAL / "tb" / f).read_text(encoding="utf-8"), f
