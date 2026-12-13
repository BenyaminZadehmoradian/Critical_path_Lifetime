"""Tiers of run_activity.tcl activity-15 and run_xdomain.tcl xdomain-3 (review 2026-11-18, items V4-V13) under
tclsh with mocked Vivado; clock wrappers and the new testbenches on the RTL with Icarus Verilog."""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "vivado" / "local_run"
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(LOCAL / "designs_clk"))
tcl = pytest.mark.skipif(shutil.which("tclsh") is None, reason="tclsh not installed")
ivl = pytest.mark.skipif(shutil.which("iverilog") is None, reason="iverilog not installed")

from test_workload import REAL_XSIM, _run  # noqa: E402

PART = "xc7a35tcpg236-1"
SPREAD = ("Default", "Explore", "ExtraTimingOpt", "ExtraNetDelay_high", "WLDrivenBlockPlacement", "tight")

# commands used only by the deep export
DEEP_MOCK = r'''
proc all_registers {args} { return {r0/D r1/D} }
rename get_timing_paths _gtp15
proc get_timing_paths {args} {
    lappend ::GTP $args
    return [_gtp15 {*}$args]
}
rename get_nets _gn15
proc get_nets {args} {
    if {[lsearch $args -segments] >= 0} { return [list [lindex $args end] "[lindex $args end]_seg"] }
    return [_gn15 {*}$args]
}
set ::GTP {}
'''


@pytest.fixture(scope="module")
def deepq(tmp_path_factory):
    out = _run(tmp_path_factory.mktemp("deepq"), "deepq", REAL_XSIM + DEEP_MOCK)
    return out


@tcl
def test_deepq_exports(deepq):
    info = (deepq / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-1500:]
    assert "script_version: activity-16" in info
    labels = {r["design"] for r in csv.DictReader(open(deepq / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"aes.{i}.{w}.{PART}" for i in ("Default", "tightb") for w in ("random", "idle")}
    paths = list(csv.DictReader(open(deepq / "deep_paths.csv", encoding="utf-8")))
    impls = {r["impl"] for r in paths}
    assert impls == {f"aes.Default.{PART}", f"aes.tightb.{PART}"}
    assert {r["set"] for r in paths} == {"rise", "fall", "nworst"}
    for i in impls:
        for s in ("rise", "fall", "nworst"):
            f = deepq / "reports" / f"deep_{s}_{i}.txt"
            assert f.exists() and "#### path 0" in f.read_text(encoding="utf-8")
    nets = list(csv.DictReader(open(deepq / "deep_nets.csv", encoding="utf-8")))
    assert nets and all(r["segments"] for r in nets)
    assert (deepq / "deep_luts.csv").read_text(encoding="utf-8").startswith("impl,cell,ref,init,site,bel,inputs,output_net")
    assert "deep (aes.Default" in info and "all_registers -data_pins" in info


PWR_MOCK = r'''
set ::SDF {}
proc write_sdf {args} { lappend ::SDF $args; close [open [lindex $args end] w] }
set ::READ_SAIF {}
set ::RESET_SW 0
proc reset_switching_activity {args} { incr ::RESET_SW }
catch {rename read_saif _mock_read_saif15}
proc read_saif {args} { lappend ::READ_SAIF $args; return "INFO: matched" }
proc report_power {args} {
    set f [lindex $args [expr {[lsearch $args -file] + 1}]]
    set fh [open $f w]
    puts $fh "| Total On-Chip Power (W)  | 0.104 |\n| Dynamic (W)              | 0.033 |\n| Device Static (W)        | 0.071 |\n| Junction Temperature (C) | 25.5 |"
    close $fh
}
proc report_switching_activity {args} {
    set f [lindex $args [expr {[lsearch $args -file] + 1}]]
    set fh [open $f w]; puts $fh "| Name | Static Probability | Signal Rate |"; close $fh
}
'''


@tcl
def test_tightx(tmp_path):
    out = _run(tmp_path / "tx", "tightx:aes", REAL_XSIM + PWR_MOCK)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-1500:]
    labels = {r["design"] for r in csv.DictReader(open(out / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"aes.tightb.{w}.{PART}" for w in ("random", "idle", "timing")}
    cmds = (out / "cmds.txt").read_text(encoding="utf-8")
    assert "-maxdelay" in cmds and "simprims_ver" in cmds          # the timing simulation
    pw = list(csv.DictReader(open(out / "power.csv", encoding="utf-8")))
    # power for the two functional simulations only, vectorless and SAIF, three ambients
    assert {r["design"] for r in pw} == {f"aes.tightb.{w}.{PART}" for w in ("random", "idle")}
    assert {r["mode"] for r in pw} == {"vectorless", "saif"} and len(pw) == 2 * 2 * 3 and all(r["tj_C"] == "25.5" for r in pw)


@tcl
def test_clktree(tmp_path):
    out = _run(tmp_path / "ck", "clktree:aes,serv", REAL_XSIM)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-1500:]
    labels = {r["design"] for r in csv.DictReader(open(out / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"{d}.ck.{w}.{PART}" for d in ("aes", "serv") for w in ("random", "idle")}
    cmds = (out / "cmds.txt").read_text(encoding="utf-8")
    assert "ck_tb_bus_activity.v" in cmds and "ck_tb_serv_activity.v" in cmds
    tbs = (out / f"sim_aes.ck.random.{PART}" / "ck_tb_bus_activity.v").read_text(encoding="utf-8")
    assert "ck_aes dut (" in tbs and "\n    aes dut (" not in tbs and "sha256 dut (" in tbs
    tbs = (out / f"sim_serv.ck.idle.{PART}" / "ck_tb_serv_activity.v").read_text(encoding="utf-8")
    assert "ck_serv_synth_wrapper dut (" in tbs
    assert "firmware_idle.hex" in cmds                                # serv takes the FIRMWARE generic
    for d in ("aes", "serv"):
        assert (out / "reports" / f"clk_setup_{d}.ck.random.{PART}.txt").exists()
        assert (out / "reports" / f"clk_hold_{d}.ck.random.{PART}.txt").exists()
        assert not (out / "reports" / f"clk_hold_{d}.ck.idle.{PART}.txt").exists()
    props = list(csv.DictReader(open(out / "clk_props.csv", encoding="utf-8")))
    assert {r["check"] for r in props} == {"setup", "hold"}


@tcl
def test_dhry(tmp_path):
    out = _run(tmp_path / "dh", "dhry", REAL_XSIM)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-1500:]
    labels = {r["design"] for r in csv.DictReader(open(out / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"picorv32.{i}.dhry.{PART}" for i in SPREAD + ("tightb",)}
    cmds = (out / "cmds.txt").read_text(encoding="utf-8")
    assert "firmware_dhry.hex" in cmds and "MEM_AW=15" in cmds
    assert "run 2000 us" in (out / f"sim_picorv32.Default.dhry.{PART}" / "sim.tcl").read_text(encoding="utf-8")


@tcl
def test_deep_design_list(tmp_path):
    out = _run(tmp_path / "dd", "tightb:serv,xgmii_tx", REAL_XSIM)
    info = (out / "run_info.txt").read_text(encoding="utf-8")
    assert info.rstrip().endswith("done") and "ERROR" not in info, info[-1500:]
    labels = {r["design"] for r in csv.DictReader(open(out / "design_paths.csv", encoding="utf-8"))}
    assert labels == {f"{d}.tightb.{w}.{PART}" for d in ("serv", "xgmii_tx") for w in ("random", "idle")}
    cmds = (out / "cmds.txt").read_text(encoding="utf-8")
    assert "work.tb_xgmii_tx" in cmds and "WORKLOAD=2" in cmds and "work.tb_serv_activity" in cmds


@tcl
def test_xdomain_spread(tmp_path):
    from test_xdomain import _run as xrun
    out = xrun(tmp_path / "xs", "run_xdomain.tcl", f"{PART} xczu3eg-sbva484-1-i", tier="spread")
    summ = list(csv.DictReader(open(out / "timing_summary.csv", encoding="utf-8")))
    assert len(summ) == 12 and {r["impl"] for r in summ} == set(SPREAD[:-1]) | {"tightb"}
    for r in summ:
        for g in ("fa_fa", "fa_gb", "gb_gb", "gb_fa"):
            assert (out / "reports" / f"xd_hold_{g}.{r['impl']}.{r['part']}.txt").exists()


def test_wrappers_up_to_date():
    import make_ck_wrappers as W
    for name, text in W.generate().items():
        assert (LOCAL / "designs_clk" / name).read_text(encoding="utf-8") == text, name


@ivl
@pytest.mark.parametrize("d,top,tb,tbmod", [("aes", "aes", "tb_bus_activity.v", "tb_aes"),
                                             ("picorv32", "picorv32", "tb_picorv32_activity.v", "tb_picorv32_activity"),
                                             ("serv", "serv_synth_wrapper", "tb_serv_activity.v", "tb_serv_activity"),
                                             ("xgmii_tx", "axis_xgmii_tx_64", "tb_axis_activity.v", "tb_xgmii_tx")])
def test_wrapper_elaborates_and_runs(tmp_path, d, top, tb, tbmod):
    """The wrapper has the ports of the design: the testbench with '<top> dut' replaced elaborates and runs."""
    import re
    t = (LOCAL / "tb" / tb).read_text(encoding="utf-8")
    t, n = re.subn(r"\b%s(\s+)dut\b" % top, r"ck_%s\1dut" % top, t)
    assert n == 1
    (tmp_path / "tb.v").write_text(t)
    (tmp_path / "bufg.v").write_text("module BUFG(input I, output O); assign O = I; endmodule\n"
                                     "module stop; initial begin #20000; $display(\"RAN\"); $finish; end endmodule\n")
    srcs = [str(p) for p in sorted((LOCAL / "designs" / d).glob("*.v"))]
    extra = [f"-P{tbmod}.FIRMWARE=\"{LOCAL / 'tb' / 'firmware.hex'}\""] if "FIRMWARE" in t else []
    r = subprocess.run(["iverilog", "-g2012", "-s", tbmod, "-s", "stop", *extra, "-o", str(tmp_path / "a.vvp"), str(tmp_path / "tb.v"),
                        str(tmp_path / "bufg.v"), str(LOCAL / "designs_clk" / f"ck_{top}.v"), *srcs], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    r = subprocess.run(["vvp", str(tmp_path / "a.vvp")], capture_output=True, text=True, timeout=120)
    assert "RAN" in r.stdout and "TRAP" not in r.stdout


@ivl
def test_dhrystone_firmware_runs(tmp_path):
    """firmware_dhry.hex on the RTL: the program reaches the benchmark loop without a trap."""
    (tmp_path / "m.v").write_text('''`timescale 1ns/1ps
module m; integer n = 0;
  always @(posedge tb_picorv32_activity.clk) if (tb_picorv32_activity.mem_valid && tb_picorv32_activity.mem_ready &&
      |tb_picorv32_activity.mem_wstrb && tb_picorv32_activity.mem_addr == 32'h10000000) begin $write("%c", tb_picorv32_activity.mem_wdata[7:0]); n = n + 1; end
  initial begin #600000; $display("\\nSTORES %0d", tb_picorv32_activity.n_stores); $finish; end
endmodule
''')
    fw = LOCAL / "tb" / "firmware_dhry.hex"
    r = subprocess.run(["iverilog", "-g2012", f"-Ptb_picorv32_activity.FIRMWARE=\"{fw}\"", "-Ptb_picorv32_activity.MEM_AW=15",
                        "-Ptb_picorv32_activity.CLK_HALF_PERIOD=1.0", "-s", "tb_picorv32_activity", "-s", "m", "-o", str(tmp_path / "a.vvp"),
                        str(LOCAL / "tb" / "tb_picorv32_activity.v"), str(LOCAL / "designs" / "picorv32" / "picorv32.v"),
                        str(tmp_path / "m.v")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    r = subprocess.run(["vvp", str(tmp_path / "a.vvp")], capture_output=True, text=True, timeout=300)
    assert "Execution starts, 1000000000 runs through Dhrystone" in r.stdout and "TRAP" not in r.stdout
    assert int(r.stdout.rsplit("STORES", 1)[1].split()[0]) > 1000
