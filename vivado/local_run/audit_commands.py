"""Check every command and option the Vivado drivers use against the tools' own documentation.

    python3 vivado/local_run/audit_commands.py            # needs vivado/xvlog/xelab/xsim on the PATH
    python3 vivado/local_run/audit_commands.py --extract-only

Why: the simulation and timing flow must use only documented Vivado features. The reference
is the documentation that ships with the installed tools, which is the same text as the
official Tcl Command Reference (UG835) and Logic Simulation guide (UG900):

* Vivado Tcl commands: `help -syntax <command>` inside Vivado (UG835, command "help"). A
  command passes if Vivado has help for it; each option passes if it appears in that syntax.
* xvlog / xelab / xsim command-line options: `<tool> --help` (UG900, "Simulator Command-Line
  Reference"). Each option passes if it appears in the tool's help text.
* Tcl built-in commands (Tcl 8.6 manual, the Tcl of Vivado) and the project's own procs (found
  as `proc <name>` in the scanned files) are listed but not checked against Vivado help.
* Commands written into the xsim batch script (run_activity.tcl: open_saif, log_saif, run,
  close_saif, get_objects, ...) are checked inside xsim itself (`xsim <snapshot> -tclbatch`
  on an empty snapshot), with the simulator's own `help`, because Vivado's batch mode does not
  load the simulator commands.
* For each command the checker uses `help -syntax <cmd>` and falls back to `help <cmd>`, then
  (after create_project -in_memory) to `<cmd> -help`, which every Vivado command accepts:
  synth_design has no help topic in Vivado 2025.2.1 batch mode ("No topics matched"). When
  no source gives text, the error message is kept in the "note" column.

Output: docs/command_audit.csv (file, line, command, class, options, undocumented options,
result) and a summary. Exit code 1 if any Vivado/simulator command or option is not documented.
Words that are not commands at all (Tcl data such as list literals) are dropped, by asking
Vivado `info commands`.
"""

from __future__ import annotations

import argparse
import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = sorted(HERE.glob("run_*.tcl")) + sorted(HERE.glob("lib*.tcl")) + [ROOT / "vivado" / "export_timing_paths.tcl",
                                                                         HERE / "check_parts.tcl"]
OUT = ROOT / "docs" / "command_audit.csv"
CLI_TOOLS = ("xvlog", "xelab", "xsim")

# Tcl 8.6 built-in commands (https://www.tcl-lang.org/man/tcl8.6/TclCmd/contents.htm)
TCL_BUILTINS = set("""after append apply array binary break catch cd chan clock close concat continue coroutine dict
encoding eof error eval exec exit expr fblocked fconfigure fcopy file fileevent flush for foreach format gets glob
global if incr info interp join lappend lassign lindex linsert list llength lmap load lrange lrepeat lreplace
lreverse lsearch lset lsort namespace open package pid proc puts pwd read regexp regsub rename return scan seek set
socket source split string subst switch tailcall tell throw time trace try unload unset update uplevel upvar
variable vwait while yield yieldto zlib else elseif then""".split())

_CMD = re.compile(r"(?:^|\[|;|\{|\bthen\b|\belse\b)\s*([A-Za-z_][A-Za-z0-9_:]*)")
_OPT = re.compile(r"(?<![\w$-])(-{1,2}[A-Za-z][A-Za-z0-9_]*)")
_PROC = re.compile(r"^\s*proc\s+([A-Za-z_][A-Za-z0-9_:]*)", re.M)
_XSIM_LINE = re.compile(r'puts\s+\$fh\s+"(.*)"\s*$')


def _segment(text: str, start: int) -> str:
    """Words of this command only: from start to its end (the closing ']' or '}' at depth 0,
    ';' or end of line), without the text of nested [command substitutions], whose options
    belong to the nested command (found separately)."""
    depth, brace, out = 0, 0, []
    for i in range(start, len(text)):
        c = text[i]
        if c == "[":
            depth += 1
            continue
        if c == "]":
            if depth == 0:
                break
            depth -= 1
            continue
        if depth:
            continue
        if c == "{":
            brace += 1
        elif c == "}":
            if brace == 0:
                break
            brace -= 1
        elif c in ";\n" and brace == 0:
            break
        out.append(c)
    return "".join(out)


def extract(files=FILES) -> tuple[list[dict], set[str]]:
    uses, procs = [], set()
    for f in files:
        if not f.exists():
            continue
        src = f.read_text(errors="replace")
        procs |= set(_PROC.findall(src))
        # logical lines: a line ending in a backslash continues on the next one
        logical, buf, start = [], "", 0
        for ln, raw in enumerate(src.splitlines(), 1):
            if not buf:
                start = ln
            if raw.rstrip().endswith("\\") and not raw.lstrip().startswith("#"):
                buf += raw.rstrip()[:-1] + " "
                continue
            logical.append((start, buf + raw))
            buf = ""
        for ln, line in logical:
            if line.lstrip().startswith("#"):
                continue
            xm = _XSIM_LINE.search(line)
            if xm and f.name == "run_activity.tcl":
                body = xm.group(1).replace('\\"', '"').replace("\\[", "[").replace("\\]", "]").replace("\\$", "$")
                for m in _CMD.finditer(body):
                    seg = _segment(body, m.end())
                    uses.append(dict(file=f.name, line=ln, command=m.group(1), context="xsim batch",
                                     options=sorted(set(_OPT.findall(seg)))))
                continue
            sm = re.search(r"\b(?:set|lappend)\s+sargs\s+(.*)$", line)
            if sm:
                # synth_design {*}$sargs: the option list is built in the variable sargs
                uses.append(dict(file=f.name, line=ln, command="synth_design", context="tcl",
                                 options=sorted(set(_OPT.findall(sm.group(1))))))
            for m in _CMD.finditer(line):
                cmd = m.group(1)
                seg = _segment(line, m.end())
                ctx = "tcl"
                if cmd == "list":
                    # [list xelab ...] = an exec'd command line
                    t = seg.split()
                    if t and t[0] in CLI_TOOLS:
                        cmd, ctx = t[0], "cli"
                        seg = " ".join(t[1:])
                uses.append(dict(file=f.name, line=ln, command=cmd, context=ctx,
                                 options=sorted(set(_OPT.findall(seg)))))
    return uses, procs


CHECKER = r"""
proc _help1 {cmd} {
    if {![catch {set t [help -syntax $cmd]} e] && [string trim $t] ne ""} { return [list ok $t] }
    if {![catch {set t [help $cmd]} e2] && [string trim $t] ne ""} { return [list ok $t] }
    return [list fail "help -syntax: $e | help: [expr {[info exists e2] ? $e2 : {}}]"]
}
proc _help {cmd} {
    # the command's help text: help -syntax, else plain help (UG835 "help"). Some help topics
    # (synth_design in Vivado 2025.2.1: "No topics matched") are only loaded together with a
    # project, so the lookup is repeated once after create_project -in_memory.
    global _audit_project
    set r [_help1 $cmd]
    if {[lindex $r 0] eq "ok"} { return $r }
    if {![info exists _audit_project] && [llength [info commands create_project]]} {
        set _audit_project [expr {[catch {create_project -in_memory -part xc7a35tcpg236-1}] ? 0 : 1}]
        set r [_help1 $cmd]
        if {[lindex $r 0] eq "ok"} { return [list ok [lindex $r 1]] }
    }
    return $r
}
proc audit {in out} {
    set fi [open $in r]; set fo [open $out w]
    while {[gets $fi line] >= 0} {
        set f [split $line "\t"]
        set cmd [lindex $f 0]
        set opts [lindex $f 1]
        if {[llength [info commands $cmd]] == 0 && [llength [info procs $cmd]] == 0} {
            puts $fo "$cmd\tnot_a_command\t\t"; continue
        }
        lassign [_help $cmd] st txt
        if {$st ne "ok"} {
            puts $fo "$cmd\tno_help\t\t[string map {\n { } \t { }} [string range $txt 0 300]]"; continue
        }
        set documented [regexp -all -inline -- {-[A-Za-z][A-Za-z0-9_]*} $txt]
        set bad {}
        foreach o [split $opts " "] {
            if {$o eq ""} { continue }
            if {[lsearch -exact $documented $o] < 0} { lappend bad $o }
        }
        puts $fo "$cmd\thelp\t[join $bad { }]\t[string map {\n { } \t { }} [string range $txt 0 200]]"
    }
    close $fi; close $fo
}
"""


def _run_checker(launch: list[str], tin: Path, tout: Path, script: Path, cwd: Path) -> dict[str, dict]:
    r = subprocess.run(launch, capture_output=True, text=True, cwd=cwd)
    if not tout.exists():
        raise RuntimeError(f"{launch[0]} checker failed:\n" + (r.stdout + r.stderr)[-2000:])
    res = {}
    for line in tout.read_text(encoding="utf-8").splitlines():
        c, cls, bad, txt = (line.split("\t") + ["", "", "", ""])[:4]
        res[c] = dict(cls=cls, bad=bad.split() if bad else [], text=txt)
    return res


def xsim_check(cmd_opts: dict[str, set[str]]) -> dict[str, dict]:
    """Same check inside xsim (the simulator's own Tcl and help), on an empty snapshot."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "t.v").write_text("module audit_top; endmodule\n", encoding="utf-8")
        tin, tout, chk = td / "in.tsv", td / "out.tsv", td / "check.tcl"
        tin.write_text("".join(f"{c}\t{' '.join(sorted(o))}\n" for c, o in sorted(cmd_opts.items())), encoding="utf-8")
        chk.write_text(CHECKER + f"\naudit {{{tin}}} {{{tout}}}\nquit\n", encoding="utf-8")
        for c in (["xvlog", "t.v"], ["xelab", "audit_top", "-s", "audit_snap"]):
            subprocess.run(c, cwd=td, capture_output=True, text=True)
        return _run_checker(["xsim", "audit_snap", "-tclbatch", str(chk)], tin, tout, chk, td)


def vivado_check(cmd_opts: dict[str, set[str]]) -> dict[str, dict]:
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        tin, tout, chk = td / "in.tsv", td / "out.tsv", td / "check.tcl"
        tin.write_text("".join(f"{c}\t{' '.join(sorted(o))}\n" for c, o in sorted(cmd_opts.items())), encoding="utf-8")
        chk.write_text(CHECKER + "\naudit [lindex $argv 0] [lindex $argv 1]\n", encoding="utf-8")
        res = _run_checker(["vivado", "-mode", "batch", "-nojournal", "-nolog", "-source", str(chk),
                            "-tclargs", str(tin), str(tout)], tin, tout, chk, td)
        missing = sorted(c for c, v in res.items() if v["cls"] == "no_help")
        if missing:
            res.update(dash_help(missing, cmd_opts, td))
        return res


def dash_help(cmds: list[str], cmd_opts: dict[str, set[str]], td: Path) -> dict[str, dict]:
    """Second source for commands without a help topic: `<command> -help`, which every Vivado
    command accepts and which prints the command's usage (same option list as its UG835 entry).
    The text goes to Vivado's stdout, so it is read from there between markers."""
    script = td / "dash_help.tcl"
    script.write_text("".join(f'puts "@@BEGIN {c}"\ncatch {{{c} -help}}\nputs "@@END {c}"\n' for c in cmds), encoding="utf-8")
    r = subprocess.run(["vivado", "-mode", "batch", "-nojournal", "-nolog", "-source", str(script)],
                       capture_output=True, text=True, cwd=td)
    out = {}
    for c in cmds:
        m = re.search(rf"@@BEGIN {re.escape(c)}\n(.*?)@@END {re.escape(c)}", r.stdout, re.S)
        txt = m.group(1) if m else ""
        doc = set(re.findall(r"(?<![A-Za-z0-9_-])(-[A-Za-z][A-Za-z0-9_]*)", txt))
        if txt.strip() and len(doc) > 0:
            out[c] = dict(cls="help", bad=sorted(o for o in cmd_opts.get(c, ()) if o not in doc),
                          text=f"from '{c} -help': " + " ".join(txt.split())[:160])
    return out


def cli_check(tool: str, opts: set[str]) -> dict[str, str]:
    """option -> how it is documented in `<tool> --help` ("" = not found). The help lists the
    long options with two dashes (--debug); the drivers write one (-debug), which the tools
    accept (the runs used them), so both spellings are matched and the match is recorded."""
    r = subprocess.run([tool, "--help"], capture_output=True, text=True)
    txt = r.stdout + r.stderr
    found = set(re.findall(r"(?<![A-Za-z0-9_-])(-{1,2}[A-Za-z][A-Za-z0-9_]*)", txt))
    out = {}
    for o in opts:
        bare = o.lstrip("-")
        if o in found:
            out[o] = o
        elif "--" + bare in found:
            out[o] = "--" + bare
        elif "-" + bare in found:
            out[o] = "-" + bare
        else:
            out[o] = ""
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract-only", action="store_true", help="list the commands, do not run Vivado")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    uses, procs = extract()
    if a.extract_only:
        for u in uses:
            print(f"{u['file']}:{u['line']} {u['context']} {u['command']} {' '.join(u['options'])}")
        return 0
    if shutil.which("vivado") is None:
        print("vivado not on PATH (source settings64.sh first)")
        return 4
    vivado_cmds: dict[str, set[str]] = {}
    xsim_cmds: dict[str, set[str]] = {}
    cli_cmds: dict[str, set[str]] = {}
    for u in uses:
        c = u["command"]
        if u["context"] == "cli":
            cli_cmds.setdefault(c, set()).update(u["options"])
        elif c in procs or c in TCL_BUILTINS:
            continue
        elif u["context"] == "xsim batch":
            xsim_cmds.setdefault(c, set()).update(u["options"])
        else:
            vivado_cmds.setdefault(c, set()).update(u["options"])
    vres = vivado_check(vivado_cmds)
    try:
        xres = xsim_check(xsim_cmds) if xsim_cmds and shutil.which("xsim") else {}
    except RuntimeError as e:
        print(f"xsim check failed: {e}")
        xres = {}
    cres = {t: cli_check(t, o) for t, o in cli_cmds.items() if shutil.which(t)}
    rows, fails = [], 0
    for u in uses:
        c = u["command"]
        note = ""
        if u["context"] == "cli":
            cls = f"{c} --help" if c in cres else "cli (tool not found)"
            m = cres.get(c, {})
            bad = sorted(o for o in u["options"] if not m.get(o))
            note = " ".join(f"{o}={m[o]}" for o in u["options"] if m.get(o) and m[o] != o)
        elif c in procs:
            cls, bad = "project proc", []
        elif c in TCL_BUILTINS:
            cls, bad = "tcl builtin", []
        else:
            tool = "xsim" if u["context"] == "xsim batch" else "vivado"
            v = (xres if tool == "xsim" else vres).get(c, {"cls": "unchecked", "bad": [], "text": ""})
            if v["cls"] == "not_a_command" and tool == "vivado":
                continue                      # Tcl data (list literal etc.), not a command
            cls = {"help": f"{tool} help", "no_help": f"NOT DOCUMENTED in {tool} help",
                   "not_a_command": f"NOT A COMMAND in {tool}"}.get(v["cls"], v["cls"])
            bad = sorted(set(u["options"]) & set(v["bad"]))
            if v["cls"] == "no_help" or v.get("text", "").startswith("from '"):
                note = v.get("text", "")[:200]
        ok = not bad and not cls.startswith(("NOT ", "cli (tool not found)", "unchecked"))
        fails += not ok
        rows.append(dict(file=u["file"], line=u["line"], context=u["context"], command=c, cls=cls,
                         options=" ".join(u["options"]), undocumented_options=" ".join(bad),
                         result="ok" if ok else "FAIL", note=note))
    ver = subprocess.run(["vivado", "-version"], capture_output=True, text=True).stdout.splitlines()[:1]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        fh.write(f"# checked with: {ver[0] if ver else 'vivado'}\n")
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by[r["cls"]] = by.get(r["cls"], 0) + 1
    print(f"wrote {out}: {len(rows)} command uses; " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    for r in rows:
        if r["result"] != "ok":
            print(f"FAIL {r['file']}:{r['line']} {r['command']} ({r['cls']}) {r['undocumented_options']} {r['note']}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
