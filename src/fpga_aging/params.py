"""Load the source-annotated parameter files in params/."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

from .models import BTIDrift, HCIDrift, LognormalBTI, NaoussLUT, ValidityRange

def _params_dir() -> Path:
    """params/ of the repository (source of truth, hashed in the study records).

    Order: $FPGA_AGING_PARAMS; the repository checkout; the copy installed by `pip install .`
    (pyproject [tool.setuptools.data-files], <prefix>/share/fpga-aging/params). Review 2026-12-13 I1: the
    installed package used to look for site-packages/../params and failed with FileNotFoundError."""
    env = os.environ.get("FPGA_AGING_PARAMS")
    cands = [Path(env)] if env else []
    cands += [Path(__file__).resolve().parents[2] / "params",
              Path(sys.prefix) / "share" / "fpga-aging" / "params"]
    for c in cands:
        if (c / "coutet2020_artix7_28nm.yaml").is_file():
            return c
    raise FileNotFoundError("parameter files not found; looked in " + ", ".join(str(c) for c in cands)
                            + " (set FPGA_AGING_PARAMS to the repository's params/ folder)")


PARAMS_DIR = _params_dir()

DEVICE_FILES = {
    "artix7": "coutet2020_artix7_28nm.yaml",
    "zynq_usp": "sobas2023_zynqusp_16nm.yaml",
}


def load_yaml(name: str) -> dict:
    with open(PARAMS_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _range(d: dict | None, key: str):
    if not d or key not in d or d[key] is None:
        return None
    lo, hi = d[key]
    return (float(lo), float(hi))


def default_delay_factor(key: str) -> float:
    """Default K of the command-line tools (review 2026-12-13 M4).

    28 nm: 2, the single-edge limit, above the 1.56 read from Coutet's per-edge data. 16 nm: the largest edge
    factor at the 20-year horizon (3.93, params s14_mapping.kappa_at_horizon); the 2,000-4,000 h measurement
    is 2.41-3.25 and grows with time, so 2 would not be conservative."""
    if key == "zynq_usp":
        k = load_yaml(DEVICE_FILES[key])["s14_mapping"]["kappa_at_horizon"]["y20"]
        return float(max(k.values()))
    return 2.0


@dataclass(frozen=True)
class Device:
    key: str
    family: str
    vnom_V: float
    bti: dict[str, BTIDrift]
    hci: HCIDrift | None
    raw: dict

    def bti_models(self, form: str = "exp") -> list[BTIDrift]:
        return [m for m in self.bti.values() if m.form == form]


def load_device(key: str) -> Device:
    raw = load_yaml(DEVICE_FILES[key])
    vr = raw["bti_drift"].get("validity", {})
    validity = ValidityRange(Tj_C=_range(vr, "Tj_C"), V_V=_range(vr, "V_V"),
                             t_max_h=float(vr["t_max_h"]) if vr.get("t_max_h") is not None else None)
    bti = {}
    for name, p in raw["bti_drift"]["models"].items():
        bti[name] = BTIDrift(
            name=f"{raw['device']['family']} {name}",
            stress=p["stress"],
            form=p["form"],
            A=float(p["A"]),
            n=float(p["n"]),
            Ea_eV=float(p["Ea_eV"]),
            gamma_per_V=float(p["gamma_per_V"]) if "gamma_per_V" in p else None,
            alpha=float(p["alpha"]) if "alpha" in p else None,
            source=p.get("source", ""),
            validity=validity,
        )
    hci = None
    if "hci_drift" in raw:
        h = raw["hci_drift"]
        hv = h.get("validity", {})
        hci = HCIDrift(
            A=float(h["A"]),
            n=float(h["n"]),
            Ea_eV=float(h["Ea_eV"]),
            alpha_V=float(h["alpha_V"]),
            source=h.get("source", ""),
            validity=ValidityRange(Tj_C=_range(hv, "Tj_C"), V_V=_range(hv, "V_V")),
            usable_as_is=bool(hv.get("usable_as_is", False)),
        )
    return Device(
        key=key,
        family=raw["device"]["family"],
        vnom_V=float(raw["device"]["vnom_V"]),
        bti=bti,
        hci=hci,
        raw=raw,
    )


def load_bti_statistical() -> LognormalBTI:
    s = load_yaml(DEVICE_FILES["artix7"])["bti_statistical"]
    return LognormalBTI(
        mu0=float(s["mu0"]["value"]),
        sigma=float(s["sigma"]["value"]),
        Ea_eV=float(s["Ea_eV"]["value"]),
        gamma_per_V=float(s["gamma_per_V"]["value"]),
        criterion_percent=float(s["failure_criterion_percent"]),
    )


def load_naouss() -> NaoussLUT:
    p = load_yaml("naouss2016_cyclone3_65nm.yaml")["nbti_lut"]
    return NaoussLUT(**{k: float(p[k]) for k in ("m", "A", "B", "Kf", "C", "D", "Kr")})
