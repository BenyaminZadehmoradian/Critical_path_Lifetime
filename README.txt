Build instructions
==================

Preferred:
  latexmk -pdf main.tex

Manual BibTeX sequence:
  pdflatex main.tex
  bibtex main
  pdflatex main.tex
  pdflatex main.tex

Required files:
  main.tex
  references.bib
  figures/naouss_example.png
  figures/coutet_slack.png
  figures/bti_hci_compare.png
