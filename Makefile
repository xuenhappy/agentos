SHELL := /bin/bash
export LC_MESSAGES := C
.PHONY: all figures test check pdf clean excerpt epistemology parts release indexes fwlt
all: pdf
test:
	python3 tools/edition.py
	python3 -m unittest discover -s tests
	python3 -m unittest discover -s examples/fwlt49a
	python3 audits/run.py
	python3 tools/check.py
	python3 tools/editorial_check.py
figures:
	python3 tools/concordance.py
	python3 tools/diagrams.py
	python3 tools/plots.py
	python3 tools/lifeplot.py
	python3 tools/editorial_check.py --figures
pdf: test figures
	bash tools/typeset.sh main
	python3 tools/check.py --built
check: test
	python3 tools/check.py --built
	python3 tools/editorial_check.py --figures --print
excerpt: test figures
	bash tools/typeset.sh first
epistemology: test figures
	bash tools/typeset.sh epistemology
parts: test figures
	@for k in 2 3 4; do bash tools/typeset.sh part$$k || exit 1; done
fwlt:
	bash tools/typeset.sh fwlt
release: pdf excerpt epistemology parts fwlt
	$(MAKE) indexes
indexes:
	python3 tools/part_index.py
	python3 tools/appendix_index.py
	python3 tools/pages.py
	python3 tools/long_index.py
	python3 tools/report.py
	@if test -f ../main.tex; then python3 tools/evidence.py; fi
	python3 tools/editorial_check.py --figures --print
clean:
	rm -rf build
