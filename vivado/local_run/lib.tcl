# Shared Tcl helpers for run_vivado.tcl and run_sweep.tcl. Requires: $part, $out_dir,
# $BASES (set by the driver after pick_bases), and a `log` proc.

set LUT_BELS {A6LUT B6LUT C6LUT D6LUT}

# ---------------------------------------------------------------- helpers
proc fresh {} {
    global part
    catch {close_design}
    catch {close_project}
    create_project -in_memory -part $part
}

proc implement {} {
    opt_design
    place_design
    route_design
}

proc write_text {name text} {
    global out_dir
    set fh [open [file join $out_dir reports $name] w]
    puts $fh $text
    close $fh
}

# Slice columns of the device: dict X -> sorted list of Y.
proc slice_columns {} {
    set cols [dict create]
    foreach s [get_sites -filter {SITE_TYPE == SLICEL || SITE_TYPE == SLICEM}] {
        if {[regexp {^SLICE_X(\d+)Y(\d+)$} $s -> x y]} { dict lappend cols $x $y }
    }
    dict for {x ys} $cols { dict set cols $x [lsort -integer $ys] }
    return $cols
}

# First Y of a run of `need` consecutive slices in column x, closest to y_target; -1 if none.
proc find_run {cols x need y_target} {
    if {![dict exists $cols $x]} { return -1 }
    set ys [dict get $cols $x]
    set best -1
    set best_d 1e9
    set run_start [lindex $ys 0]
    set prev [expr {$run_start - 1}]
    foreach y [concat $ys [list -10]] {
        if {$y != $prev + 1} {
            # run [run_start, prev]
            for {set s $run_start} {$s + $need - 1 <= $prev} {incr s} {
                set d [expr {abs($s - $y_target)}]
                if {$d < $best_d} { set best $s; set best_d $d }
            }
            set run_start $y
        }
        set prev $y
    }
    return $best
}

# Choose a near base (column at ~1/3 of the X range) and a far base (~2/3, other half of Y).
proc pick_bases {need} {
    set cols [slice_columns]
    set xs [lsort -integer [dict keys $cols]]
    set ymax 0
    dict for {x ys} $cols { if {[lindex $ys end] > $ymax} { set ymax [lindex $ys end] } }
    set result {}
    foreach {frac yfrac} {0.33 0.33 0.67 0.75} {
        set xt [lindex $xs [expr {int([llength $xs] * $frac)}]]
        # nearest column to the target that has a long enough run
        set found {}
        foreach x [lsort -command [list _by_dist $xt] $xs] {
            set y [find_run $cols $x $need [expr {int($ymax * $yfrac)}]]
            if {$y >= 0} { set found [list $x $y]; break }
        }
        if {$found eq {}} { error "no column with $need consecutive slices" }
        lappend result $found
    }
    return $result
}
proc _by_dist {t a b} { return [expr {abs($a - $t) - abs($b - $t)}] }

# Site and BEL for stage i under a placement mode ({} for free).
proc stage_site {mode i} {
    global BASES LUT_BELS
    lassign [lindex $BASES 0] x0 y0
    lassign [lindex $BASES 1] x1 y1
    switch -- $mode {
        free          { return {} }
        column        { return [list "SLICE_X${x0}Y[expr {$y0 + $i / 4}]" [lindex $LUT_BELS [expr {$i % 4}]]] }
        one_per_slice { return [list "SLICE_X${x0}Y[expr {$y0 + $i}]" A6LUT] }
        spread {
            if {$i % 2 == 0} { return [list "SLICE_X${x0}Y[expr {$y0 + $i / 2}]" A6LUT] }
            return [list "SLICE_X${x1}Y[expr {$y1 + $i / 2}]" A6LUT]
        }
        default { error "unknown mode $mode" }
    }
}

proc chain_luts {} {
    set tagged {}
    foreach c [get_cells -hierarchical -filter {REF_NAME =~ LUT* && NAME =~ *g_stage*}] {
        if {[regexp {g_stage\[(\d+)\]} $c -> idx]} { lappend tagged [list $idx $c] }
    }
    set out {}
    foreach t [lsort -integer -index 0 $tagged] { lappend out [lindex $t 1] }
    return $out
}

# Returns the number of stages whose fixed placement was applied.
proc fix_placement {mode} {
    set applied 0
    set i 0
    foreach c [chain_luts] {
        set sb [stage_site $mode $i]
        if {[llength $sb] == 2} {
            lassign $sb site bel
            if {[llength [get_sites -quiet $site]] == 0} {
                log "  ERROR missing site $site (stage $i, $mode)"
            } elseif {[catch {
                set_property BEL $bel $c
                set_property LOC $site $c
            } err]} {
                log "  ERROR BEL/LOC $site/$bel on $c: $err"
            } else {
                incr applied
            }
        }
        incr i
    }
    return $applied
}

proc chain_sites {} {
    set s {}
    foreach c [chain_luts] { lappend s "[get_property LOC $c]/[get_property BEL $c]" }
    return $s
}


# Number of slices used by the current (placed) design.
proc used_slices {} {
    return [llength [get_sites -filter {IS_USED && SITE_TYPE =~ SLICE*}]]
}

# Constrain all cells into a rectangle of about need/util slices, starting at the lowest
# slice column/row of the device. Returns the pblock range string.
proc constrain_density_from {need util} {
    set target [expr {int(ceil(double($need) / $util))}]
    set cols [slice_columns]
    set xs [lsort -integer [dict keys $cols]]
    set w [expr {int(ceil(sqrt(double($target))))}]
    if {$w > [llength $xs]} { set w [llength $xs] }
    set h [expr {int(ceil(double($target) / $w))}]
    set x0 [lindex $xs 0]
    set x1 [lindex $xs [expr {$w - 1}]]
    set y0 [lindex [dict get $cols $x0] 0]
    set y1 [expr {$y0 + $h - 1}]
    set range "SLICE_X${x0}Y${y0}:SLICE_X${x1}Y${y1}"
    create_pblock pb_density
    add_cells_to_pblock [get_pblocks pb_density] [get_cells -hierarchical -filter {IS_PRIMITIVE && PRIMITIVE_GROUP != CLOCK}]
    resize_pblock [get_pblocks pb_density] -add $range
    return "$range (used $need, target $target)"
}

# Report only the given corner (Slow or Fast) for max-delay analysis; "" restores both.
proc select_corner {corner} {
    if {$corner eq ""} {
        config_timing_corners -corner Slow -delay_type max
        config_timing_corners -corner Fast -delay_type max
    } else {
        foreach c {Slow Fast} {
            config_timing_corners -corner $c -delay_type [expr {$c eq $corner ? "max" : "none"}]
        }
    }
}
