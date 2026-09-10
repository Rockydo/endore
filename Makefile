ifeq ($(OS),Windows_NT)
PYTHON ?= .venv/Scripts/python.exe
else
PYTHON ?= .venv/bin/python
endif

.PHONY: validate smoke full art-review

validate:
	$(PYTHON) tools/run_checks.py validate

smoke:
	$(PYTHON) tools/run_checks.py smoke

full:
	$(PYTHON) tools/run_checks.py full

art-review:
	$(PYTHON) tools/run_checks.py art-review
