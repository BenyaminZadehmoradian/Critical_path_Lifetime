"""Regenerate the three figures used by paper/main.tex from the verified models.

    python scripts/make_paper_figures.py
"""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import _plotstyle as S  # noqa: E402
from fpga_aging import (  # noqa: E402
    HOURS_PER_YEAR,
    SECONDS_PER_HOUR,
    TimingPath,
    celsius_to_kelvin,
    load_device,
    load_naouss,
    solve_lifetime,
)

plt = S.plt
OUT = ROOT / "paper" / "figures"


def naouss_example():
    n = load_naouss()
    t = np.linspace(0.0, 3000.0, 3001)
    d = 5 * n.fall_ps(t, 0.5) + 5 * n.rise_ps(t, 0.5)
    tf = brentq(lambda T: 5 * n.fall_ps(T, 0.5) + 5 * n.rise_ps(T, 0.5) - 20, 500, 1e5)
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(t, d, color=S.BLUE, label="5 falling + 5 rising LUT transitions, α = 0.5")
    ax.axhline(20, color=S.INK2, ls="--", lw=1, label="20 ps initial slack")
    ax.axvline(tf, color=S.INK2, ls=":", lw=1)
    ax.annotate(f"{tf:.0f} h", (tf, 20), xytext=(-40, -28), textcoords="offset points", color=S.INK)
    ax.set_xlabel("Stress time (h)")
    ax.set_ylabel("Path delay increase (ps)")
    ax.set_title("Naouss per-LUT model, Cyclone III 65 nm accelerated conditions", loc="left")
    ax.set_ylim(-3, 24)
    ax.legend(loc="lower center")
    fig.tight_layout()
    fig.savefig(OUT / "naouss_example.png")
    plt.close(fig)


def coutet_slack():
    art = load_device("artix7")
    T, V = celsius_to_kelvin(70), 1.0
    path = TimingPath(10.0, 9.70)
    r = solve_lifetime(path, art.bti_models("exp"), T, V)
    yrs = np.concatenate([[0.0], np.geomspace(1e-4, 52, 2000)])
    from fpga_aging import bti_envelope_drift

    d = bti_envelope_drift(art.bti_models("exp"), yrs * HOURS_PER_YEAR, T, V)
    slack_ps = path.slack_at_ns(d) * 1000
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(yrs, slack_ps, color=S.BLUE, label="Residual slack, exact mapping (Eq. 105)")
    ax.axhline(0, color=S.INK2, ls="--", lw=1, label="Timing failure")
    ax.axvline(r.t_fail_years, color=S.INK2, ls=":", lw=1)
    ax.annotate(f"{r.t_fail_years:.1f} years", (r.t_fail_years, 0), xytext=(-75, 25),
                textcoords="offset points", color=S.INK)
    ax.set_xlabel("Operating time (years)")
    ax.set_ylabel("Residual slack (ps)")
    ax.set_title("Artix-7, 70 °C, 1.00 V, T_req = 10 ns, d0 = 9.70 ns (BTI DC0/DC1 envelope)", loc="left")
    ax.set_ylim(-20, 320)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(OUT / "coutet_slack.png")
    plt.close(fig)


def bti_hci_compare():
    art = load_device("artix7")
    T, V = celsius_to_kelvin(70), 1.0
    yrs = np.geomspace(1e-2, 50, 600)
    bti = -art.bti["DC0_exp"].drift_percent(yrs * HOURS_PER_YEAR, T, V)
    hci = -art.hci.drift_percent(yrs * HOURS_PER_YEAR * SECONDS_PER_HOUR, T, V, 1e8)
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.plot(yrs, bti, color=S.BLUE, label="BTI, Coutet Eq. (103), DC0")
    ax.plot(yrs, hci, color=S.ORANGE, label="HCI, Coutet Eq. (115), 100 MHz continuous toggling")
    ax.set_yscale("log")
    ax.set_xlabel("Operating time (years)")
    ax.set_ylabel("Frequency loss (%)")
    ax.set_title("Artix-7, 70 °C, 1.00 V (HCI model outside its fitted Tj < 60 °C range)", loc="left")
    ax.legend(loc="center right")
    fig.tight_layout()
    fig.savefig(OUT / "bti_hci_compare.png")
    plt.close(fig)


if __name__ == "__main__":
    S.apply()
    OUT.mkdir(parents=True, exist_ok=True)
    naouss_example()
    coutet_slack()
    bti_hci_compare()
    print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
