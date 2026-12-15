PYTHON ?= python3
ENV = .venv/bin/python
OUT ?= result.toml

.PHONY: build test run

build:
	$(PYTHON) -m venv .venv
	$(ENV) -m pip install -r requirements.txt

test:
	$(ENV) -m unittest discover -s tests -v

run:
	$(ENV) -m src --output "$(OUT)"
