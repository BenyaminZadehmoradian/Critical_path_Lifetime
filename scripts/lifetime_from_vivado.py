"""Estimate time to zero slack for every path exported by vivado/export_timing_paths.tcl.

    python scripts/lifetime_from_vivado.py paths.csv --device artix7 --tj 70 --vccint 1.0 -o results/my_design.csv

Mapping from Vivado quantities to the model (an explicit assumption):
    d0     = DATAPATH_DELAY                 (the part that ages, per Coutet Eq. 105 / p.168)
    budget = DATAPATH_DELAY + SLACK         (everything else held fixed: clock skew,
                                             uncertainty, setup time — clock-network
                                             ageing is NOT modelled)
    failure when d(t) = budget  ->  nu_fail = -SLACK / budget

Two lifetimes are reported per path (see params/path_mapping_factors.yaml):
    years_ro_mean     K = 1  RO-mean mapping (Coutet's assumption: identical edges)
    years_worst_edge  K = --delay-factor (default 2, single-edge limit: STA uses the slower of rise/fall)
Paths are sorted by years_worst_edge. route_share_vivado is informational only: on
7 series Vivado books part of the LUT delay as net delay (UG906 v2022.2 p.236).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fpga_aging.cli import analyse, vivado_main as main  # noqa: E402,F401

if __name__ == "__main__":
    main()
