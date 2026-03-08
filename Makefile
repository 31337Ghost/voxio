.PHONY: venv deps env setup run smoke gen-plist install-service uninstall-service start-service stop-service restart-service service-status service-logs

PYTHON ?= python3
VENV_DIR ?= .venv
VENV_BIN := $(VENV_DIR)/bin
PIP := $(VENV_BIN)/pip
PYTHON_VENV := $(VENV_BIN)/python
UVICORN := $(VENV_BIN)/uvicorn

HOST ?= 0.0.0.0
PORT ?= 8000
LABEL ?= local.voxio

LOG_DIR := $(CURDIR)/logs
STDOUT_LOG := $(LOG_DIR)/voxio.stdout.log
STDERR_LOG := $(LOG_DIR)/voxio.stderr.log
LAUNCH_AGENTS_DIR := $(HOME)/Library/LaunchAgents
PLIST_PATH := $(LAUNCH_AGENTS_DIR)/$(LABEL).plist
GUI_DOMAIN := gui/$(shell id -u)

venv:
	$(PYTHON) -m venv $(VENV_DIR)

deps: $(PIP)
	$(PIP) install -U pip
	$(PIP) install -e .

env:
	test -f .env || cp .env.example .env

setup: venv deps env

$(PIP): venv

run:
	$(UVICORN) app.main:app --host $(HOST) --port $(PORT)

smoke:
	$(PYTHON_VENV) scripts/smoke_test.py --base-url http://127.0.0.1:$(PORT) --out out.wav --timeout 1800

gen-plist: setup
	mkdir -p "$(LAUNCH_AGENTS_DIR)" "$(LOG_DIR)"
	$(PYTHON_VENV) scripts/render_launchd_plist.py \
		--output "$(PLIST_PATH)" \
		--label "$(LABEL)" \
		--working-dir "$(CURDIR)" \
		--uvicorn "$(CURDIR)/$(UVICORN)" \
		--host "$(HOST)" \
		--port "$(PORT)" \
		--stdout-log "$(STDOUT_LOG)" \
		--stderr-log "$(STDERR_LOG)"

install-service: gen-plist
	launchctl bootout $(GUI_DOMAIN) "$(PLIST_PATH)" >/dev/null 2>&1 || true
	launchctl bootstrap $(GUI_DOMAIN) "$(PLIST_PATH)"
	launchctl enable $(GUI_DOMAIN)/$(LABEL)
	launchctl kickstart -k $(GUI_DOMAIN)/$(LABEL)

uninstall-service:
	launchctl bootout $(GUI_DOMAIN) "$(PLIST_PATH)" >/dev/null 2>&1 || true
	rm -f "$(PLIST_PATH)"

start-service: gen-plist
	launchctl bootstrap $(GUI_DOMAIN) "$(PLIST_PATH)" >/dev/null 2>&1 || true
	launchctl enable $(GUI_DOMAIN)/$(LABEL)
	launchctl kickstart -k $(GUI_DOMAIN)/$(LABEL)

stop-service:
	launchctl bootout $(GUI_DOMAIN) "$(PLIST_PATH)"

restart-service:
	$(MAKE) stop-service || true
	$(MAKE) start-service

service-status:
	launchctl print $(GUI_DOMAIN)/$(LABEL)

service-logs:
	tail -n 100 -f "$(STDOUT_LOG)" "$(STDERR_LOG)"
