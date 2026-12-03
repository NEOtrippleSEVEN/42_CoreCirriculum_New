.PHONY: install run debug lint lint-strict clean test package re

VENV       := .venv
PYTHON     := $(VENV)/bin/python
PIP        := $(VENV)/bin/pip
CONFIG     ?= config.txt

# Create (or update) the virtual environment and install every tool
# needed to run, lint, test and package the project.
install: $(VENV)/bin/activate

$(VENV)/bin/activate: requirements.txt
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	touch $(VENV)/bin/activate

## run: Execute the main script.
run: install
	$(PYTHON) a_maze_ing.py $(CONFIG)

## debug: Run the main script under Python's built-in debugger (pdb).
debug: install
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

## lint: Mandatory checks required by the subject.
lint: install
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

## lint-strict: Optional, stricter mypy pass.
lint-strict: install
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --strict

## test: Run the (ungraded, developer-only) unit test suite.
test: install
	$(PYTHON) -m pytest

## package: Build the reusable mazegen-*.whl/.tar.gz and copy them to the
## repository root, as required by chapter VI of the subject.
package: install
	rm -rf dist build
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .
	cp dist/mazegen-*.tar.gz .

## clean: Remove temporary files and caches.
clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache build dist
	find . -type d -name "__pycache__" -not -path "./$(VENV)/*" -exec rm -rf {} +
	find . -type f -name "*.pyc" -not -path "./$(VENV)/*" -delete

## re: Convenience target: clean caches, then reinstall from scratch.
re: clean
	rm -rf $(VENV)
	$(MAKE) install
