# Which of the given parts are installed in this Vivado (used by run_campaign.py before it
# plans the studies). Usage: vivado -mode batch -source check_parts.tcl -tclargs <out.txt> <part>...
set out [lindex $argv 0]
set fh [open $out w]
puts $fh "vivado_version: [version -short]"
foreach p [lrange $argv 1 end] {
    set ok [expr {[llength [get_parts -quiet $p]] > 0 ? 1 : 0}]
    puts $fh "$p $ok"
}
close $fh
