PYTHON := python3
VENV := .venv
PIP := $(VENV)/bin/pip
PY := $(VENV)/bin/python

.PHONY: venv install cli test-cli docker-build docker-cli test-docker gui docker-gui

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt

# Generic CLI: pass your own args, e.g.:
# make cli ARGS="mydata.csv -s 42 -m"
cli: install
	$(PY) main.py $(ARGS)

# Convenience test target using sample data
test-cli: install
	$(PY) main.py test_data/test_data.csv -s 42 -m

docker-build:
	docker build -t scrambler .

# Generic Docker CLI: e.g.
# make docker-cli ARGS="mydata.csv -s 42 -m"
docker-cli: docker-build
	docker run --rm -v "$$PWD":/app scrambler $(ARGS)

# Convenience Docker test using sample data
test-docker: docker-build
	docker run --rm -v "$$PWD":/app scrambler test_data/test_data.csv -i

gui: install
	$(PY) -m streamlit run gui.py

docker-gui: docker-build
	docker run --rm -p 8501:8501 -v "$$PWD":/app scrambler