open_saif {/home/benyamin/Critical_path_Lifetime/vivado/local_run/runs/20261017T125327Z_activity/sim_sha256/activity.saif}
catch {puts "SCOPES_TOP: [get_scopes /*]"}
catch {puts "SCOPES_TB: [get_scopes /tb_sha256/*]"}
set objs {}
if {[catch {current_scope /tb_sha256/dut; set objs [get_objects -r *]} e]} { puts "TRY1: $e" }
if {[llength $objs] == 0} { if {[catch {current_scope /; set objs [get_objects -r /tb_sha256/dut/*]} e]} { puts "TRY2: $e" } }
if {[llength $objs] == 0} { if {[catch {current_scope /; set objs [get_objects -r *]} e]} { puts "TRY3: $e" } }
catch {current_scope /}
puts "N_OBJECTS: [llength $objs]"
if {[llength $objs] > 0} { log_saif $objs }
run 200 us
close_saif
quit
