PY ?= python3

.PHONY: all test sim figures diagram paper sources clean

all: test sim figures diagram paper

test:
	$(PY) -m pytest -q

sim:
	$(PY) scripts/run_simulations.py

figures:
	$(PY) scripts/make_paper_figures.py
	$(PY) scripts/make_revision_figures.py
	$(PY) scripts/make_paper_v2_figures.py
	$(PY) scripts/make_vivado_figure.py

diagram:
	$(PY) scripts/make_flow_diagram.py

paper: figures sim
	cd paper && latexmk -pdf -interaction=nonstopmode main.tex

sources:
	bash scripts/fetch_sources.sh

clean:
	cd paper && latexmk -C
