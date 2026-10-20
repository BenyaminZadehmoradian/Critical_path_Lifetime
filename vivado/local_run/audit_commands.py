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
  close_saif, get_objects, ...) are checked with Vivado's help as well (UG835 documents the
  simulator Tcl commands).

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
    """Text from start to the end of this command: the matching ']' or ';' or end of line."""
    depth = 0
    for i in range(start, len(text)):
        c = text[i]
        if c == "[":
            depth += 1
        elif c == "]":
            if depth == 0:
                return text[start:i]
            depth -= 1
        elif c in ";\n" and depth == 0:
            return text[start:i]
    return text[start:]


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
set in  [lindex $argv 0]
set out [lindex $argv 1]
set fi [open $in r]; set fo [open $out w]
while {[gets $fi line] >= 0} {
    set f [split $line "\t"]
    set cmd [lindex $f 0]
    set opts [lindex $f 1]
    if {[llength [info commands $cmd]] == 0 && [llength [info procs $cmd]] == 0} {
        puts $fo "$cmd\tnot_a_command\t\t"; continue
    }
    set txt ""
    if {[catch {set txt [help -syntax $cmd]}] || [string trim $txt] eq "" || [string match -nocase "*no help*" $txt]} {
        puts $fo "$cmd\tno_vivado_help\t\t"; continue
    }
    set documented [regexp -all -inline -- {-[A-Za-z][A-Za-z0-9_]*} $txt]
    set bad {}
    foreach o [split $opts " "] {
        if {$o eq ""} { continue }
        if {[lsearch -exact $documented $o] < 0} { lappend bad $o }
    }
    puts $fo "$cmd\tvivado\t[join $bad { }]\t[string map {\n { } \t { }} [string range $txt 0 200]]"
}
close $fi; close $fo
"""


def vivado_check(cmd_opts: dict[str, set[str]]) -> dict[str, dict]:
    res = {}
    with tempfile.TemporaryDirectory() as td:
        tin, tout, chk = Path(td) / "in.tsv", Path(td) / "out.tsv", Path(td) / "check.tcl"
        tin.write_text("".join(f"{c}\t{' '.join(sorted(o))}\n" for c, o in sorted(cmd_opts.items())))
        chk.write_text(CHECKER)
        r = subprocess.run(["vivado", "-mode", "batch", "-nojournal", "-nolog", "-source", str(chk),
                            "-tclargs", str(tin), str(tout)], capture_output=True, text=True)
        if not tout.exists():
            raise RuntimeError("Vivado checker failed:\n" + (r.stdout + r.stderr)[-2000:])
        for line in tout.read_text().splitlines():
            c, cls, bad, syn = (line.split("\t") + ["", "", "", ""])[:4]
            res[c] = dict(cls=cls, bad=bad.split() if bad else [], syntax=syn)
    return res


def cli_check(tool: str, opts: set[str]) -> list[str]:
    r = subprocess.run([tool, "--help"], capture_output=True, text=True)
    txt = r.stdout + r.stderr
    return sorted(o for o in opts if not re.search(r"(^|[^A-Za-z0-9_-])" + re.escape(o) + r"([^A-Za-z0-9_]|$)", txt))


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
    cli_cmds: dict[str, set[str]] = {}
    for u in uses:
        c = u["command"]
        if u["context"] == "cli":
            cli_cmds.setdefault(c, set()).update(u["options"])
        elif c not in procs and c not in TCL_BUILTINS:
            vivado_cmds.setdefault(c, set()).update(u["options"])
    vres = vivado_check(vivado_cmds)
    cres = {t: cli_check(t, o) for t, o in cli_cmds.items() if shutil.which(t)}
    rows, fails = [], 0
    for u in uses:
        c = u["command"]
        if u["context"] == "cli":
            cls = "cli (tool --help)" if c in cres else "cli (tool not found)"
            bad = sorted(set(u["options"]) & set(cres.get(c, [])))
        elif c in procs:
            cls, bad = "project proc", []
        elif c in TCL_BUILTINS:
            cls, bad = "tcl builtin", []
        else:
            v = vres.get(c, {"cls": "unchecked", "bad": []})
            if v["cls"] == "not_a_command":
                if u["context"] != "xsim batch":
                    continue                  # Tcl data, not a command
                v = {"cls": "no_vivado_help", "bad": []}
            cls = {"vivado": "vivado (help -syntax)", "no_vivado_help": "NOT DOCUMENTED"}.get(v["cls"], v["cls"])
            bad = sorted(set(u["options"]) & set(v["bad"]))
        ok = not bad and cls not in ("NOT DOCUMENTED", "cli (tool not found)", "unchecked")
        fails += not ok
        rows.append(dict(file=u["file"], line=u["line"], context=u["context"], command=c, cls=cls,
                         options=" ".join(u["options"]), undocumented_options=" ".join(bad),
                         result="ok" if ok else "FAIL"))
    ver = subprocess.run(["vivado", "-version"], capture_output=True, text=True).stdout.splitlines()[:1]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="") as fh:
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
            print(f"FAIL {r['file']}:{r['line']} {r['command']} ({r['cls']}) {r['undocumented_options']}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
