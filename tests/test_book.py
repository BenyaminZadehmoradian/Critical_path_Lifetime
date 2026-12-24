"""The Persian book: structure, links, and the numbers of its result tables against the study CSV files."""
import csv
import re
import statistics as S
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK, ST = ROOT / "book", ROOT / "studies"
FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹٫", "0123456789.")
CH = sorted(BOOK.glob("[0-9][0-9]_*.md"))
P28, P16 = "xc7a35tcpg236-1", "xczu3eg-sbva484-1-i"


def rows(p):
    return list(csv.DictReader(open(ST / p, encoding="utf-8")))


def num(cell):
    return float(re.sub(r"[^0-9.]", "", cell.translate(FA)))


def test_chapters_are_numbered_and_listed():
    assert [int(f.name[:2]) for f in CH] == list(range(1, len(CH) + 1))
    index = (BOOK / "README.md").read_text(encoding="utf-8")
    for f in CH:
        assert f"({f.name})" in index
        first = f.read_text(encoding="utf-8").splitlines()[0].translate(FA)
        assert re.match(rf"# فصل {int(f.name[:2])}:", first), f.name


def test_section_numbers_belong_to_the_chapter():
    for f in CH:
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"#{2,3} ([0-9]+)-", line.translate(FA))
            if m:
                assert int(m.group(1)) == int(f.name[:2]), (f.name, line)


def test_links_and_figures_exist():
    for f in [*CH, BOOK / "README.md"]:
        for target in re.findall(r"\]\(([^)#\s]+)\)", f.read_text(encoding="utf-8")):
            if not target.startswith("http"):
                assert (BOOK / target).exists(), (f.name, target)


def test_every_study_is_in_the_catalogue():
    text = (BOOK / "36_study_catalogue.md").read_text(encoding="utf-8")
    ids = set(re.findall(r"[A-Z]+[0-9]+b?", text))
    for r in rows("INDEX.csv"):
        assert set(re.findall(r"[A-Z]+[0-9]+b?", r["id"])) <= ids, r["id"]


def test_design_table_of_chapter_25():
    text = (BOOK / "25_design_margins.md").read_text(encoding="utf-8")
    s41 = {(r["part"], r["design"], r["case"]): float(r["median_worst_edge_pct"]) for r in rows("S41_edge_resolved/per_design.csv")}
    s22 = {(r["part"], r["design"]): float(r["activity_pct_of_critical_delay"]) for r in rows("S22_per_design_margins/per_design.csv") if r["workload"] == "idle"}
    seen = 0
    for d in ("aes", "blake2s", "chacha", "picorv32", "serv", "sha256", "sha512", "xgmii_tx"):
        line = next(ln for ln in text.splitlines() if re.match(rf"\| {d} \| [۰-۹]", ln))
        v = [num(c) for c in line.strip("|").split("|")[1:]]
        for k, part in ((0, P28), (3, P16)):
            idle = s22[(part, d)] if (part, d) in s22 else s41[(part, d, "idle")]
            for a, b in zip(v[k:k + 3], (s41[(part, d, "bound")], s41[(part, d, "random")], idle), strict=True):
                assert abs(a - b) <= 0.0051, (d, part, a, b)
                seen += 1
    assert seen == 48


def test_worked_example_of_chapter_24():
    text = (BOOK / "24_element_model.md").read_text(encoding="utf-8")
    body = [ln.strip("|").split("|") for ln in text.splitlines() if re.match(r"\| (فلیپ|سیم [۰-۹]|LUT [۰-۹])", ln)]
    assert len(body) == 14
    aged = [num(c[5]) for c in body]
    assert abs(sum(num(c[1]) for c in body) - 5.5) < 1e-9 and abs(sum(aged) - 208.0) < 0.3
    m = next(r for r in rows("S35_nworst_ageing/margins.csv") if (r["part"], r["design"], r["impl"], r["case"]) == (P28, "serv", "Default", "activity"))
    assert abs(100 * 0.208 / 6.013 - float(m["margin_all_paths_pct"])) < 0.005


def test_band_of_chapter_30():
    r = [q for q in rows("S31_budget_v3/band_summary.csv") if q["amplitude_case"] != "lognormal_near_nominal_without_coutet_1V"]
    p95 = [float(q["median_p95_crit"]) for q in r if q["family"] == "7s" and q["workload"] == "random"]
    top = [float(q["max_p95_x_pop90_crit"]) for q in r if q["family"] == "7s" and q["workload"] == "random"]
    assert (round(min(p95), 1), round(max(p95) + 0.001, 1), round(min(top), 1), round(max(top), 1)) == (6.4, 8.2, 9.0, 11.4)
    idle = max(float(q["max_p95_x_pop90_crit"]) for q in r if q["family"] == "7s" and q["workload"] == "idle")
    assert round(idle, 1) == 12.5
    med = S.median(float(q["median_p95_crit"]) for q in r if q["family"] == "usp" and q["workload"] == "random")
    assert round(med, 1) == 2.2
