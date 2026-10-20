# Event log of a study run (sourced by every 2026-10 driver before the first `log`).
#
# Three files in the study directory, all append-only and flushed after every line:
#   run_info.txt   the human-readable log (unchanged format, read by provenance.py)
#   run_log.tsv    every log line with its UTC time (ms) and the seconds since the driver
#                  started: utc <TAB> elapsed_s <TAB> message
#   events.jsonl   one JSON object per line; written by the driver (src "tcl") and by
#                  start_run.py (src "launcher"). Types written here:
#                    driver_start   script, script_version, tier, parts
#                    plan           phase, units      (units this phase will run; additive)
#                    unit_start     unit, design, part, condition
#                    unit_end       unit, status ok|error|skipped, plus measured values
#                                   (period_ns, wns_ns, slices, runtime_s, ...)
#                    warning/error  message (every log line containing WARNING / ERROR)
#                    driver_end
# Only values the driver measured or was given are written; nothing is estimated.
# monitor.py reads these files; tests/test_logging.py checks that every line is valid JSON.

proc _log_utc {} {
    set ms [clock milliseconds]
    return "[clock format [expr {$ms / 1000}] -format %Y-%m-%dT%H:%M:%S -gmt 1].[format %03d [expr {$ms % 1000}]]Z"
}

proc _log_js {s} {
    set s [string map [list "\\" "\\\\" "\"" "\\\"" "\n" "\\n" "\r" "\\r" "\t" "\\t"] $s]
    # any other control character is dropped (none is expected in Vivado messages)
    regsub -all {[\x00-\x1f]} $s "" s
    return $s
}

proc log_open {out_dir} {
    global info_fh _log_tsv _log_ev _log_t0
    set info_fh [open [file join $out_dir run_info.txt] w]
    set _log_tsv [open [file join $out_dir run_log.tsv] a]
    set _log_ev  [open [file join $out_dir events.jsonl] a]
    set _log_t0  [clock milliseconds]
}

# ev <type> ?key value ...?  numbers are written as JSON numbers, everything else as strings
proc ev {type args} {
    global _log_ev
    if {![info exists _log_ev]} { return }
    set s "{\"t\":\"[_log_utc]\",\"src\":\"tcl\",\"type\":\"[_log_js $type]\""
    foreach {k v} $args {
        if {[regexp {^-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?$} $v]} {
            append s ",\"[_log_js $k]\":$v"
        } else {
            append s ",\"[_log_js $k]\":\"[_log_js $v]\""
        }
    }
    append s "}"
    puts $_log_ev $s
    flush $_log_ev
}

proc log {msg} {
    global info_fh _log_tsv _log_t0
    puts $msg
    puts $info_fh $msg
    flush $info_fh
    if {[info exists _log_tsv]} {
        set el [format %.3f [expr {([clock milliseconds] - $_log_t0) / 1000.0}]]
        puts $_log_tsv "[_log_utc]\t$el\t[string map {"\t" " " "\n" " | "} $msg]"
        flush $_log_tsv
    }
    if {[string first "ERROR" $msg] >= 0} {
        ev error message [string trim $msg]
    } elseif {[string first "WARNING" $msg] >= 0} {
        ev warning message [string trim $msg]
    }
}

proc log_close {} {
    global info_fh _log_tsv _log_ev
    ev driver_end
    catch {close $_log_tsv}
    catch {close $_log_ev}
    unset -nocomplain _log_tsv _log_ev
    catch {close $info_fh}
}
