PY ?= python3

.PHONY: all test sim figures book-figures diagram paper sources lint install clean

all: test sim figures diagram paper

test:
	$(PY) -m pytest -q

sim:
	$(PY) scripts/run_simulations.py

# paper figures (paper/main.tex uses fig_evidence, fig_duty, fig_margins, fig_budget) and the figures the
# book takes from paper/figures (review 2026-12-13 I2: make_paper_v3_figures.py was missing)
figures:
	$(PY) scripts/make_paper_v3_figures.py
	$(PY) scripts/make_paper_figures.py
	$(PY) scripts/make_revision_figures.py
	$(PY) scripts/make_vivado_figure.py

book-figures:
	$(PY) scripts/make_book_figures.py

diagram:
	$(PY) scripts/make_flow_diagram.py

paper: figures sim
	cd paper && latexmk -pdf -interaction=nonstopmode main.tex

sources:
	bash scripts/fetch_sources.sh

lint:
	$(PY) -m ruff check src scripts tests

install:
	$(PY) -m pip install -e .[dev]

# -c, not -C: keep paper/main.pdf, which is committed (review 2026-12-13 I3)
clean:
	cd paper && latexmk -c
