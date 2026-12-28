# Offline builds. No install, network, global configuration or cleanup target.
SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c
.NOTPARALLEL:
BLOOD ?= blood
PYTHON ?= python3
export BLOOD_OFFLINE := 1
export BLOOD_TOOLCHAIN_AUTO := 0
export PYTHONDONTWRITEBYTECODE := 1
unexport BLOOD_DB
export SOURCE_DATE_EPOCH ?= 1798416000
UNAME_S := $(shell uname -s)
UNAME_M := $(shell uname -m)
LIBRARY := $(if $(filter Darwin,$(UNAME_S)),libhardlight.dylib,libhardlight.so)
SHA256SUM ?= $(if $(filter Darwin,$(UNAME_S)),shasum -a 256,sha256sum --strict)
SHARED := record intent scope context implementation objects plays rail review rehearse find critique
CORE := $(wildcard engine/*.blood)
APP := $(wildcard studio/blood/*.blood) $(addprefix engine/,$(addsuffix .blood,$(SHARED)))
.PHONY: all native compiler check test studio wheel private-index bench-tools studio-check
all: native

compiler:
	@$(BLOOD) --version | grep -E '^blood 0\.0\.25( |$$)' || { printf 'Use Blood 0.0.25. No toolchain downloaded.\n' >&2; exit 1; }
	@case "$$(uname -sm)" in 'Linux x86_64'|'Darwin arm64') ;; *) printf 'Unsupported target: %s\n' "$$(uname -sm)" >&2; exit 1;; esac

native: compiler bin/hardlight bin/$(LIBRARY)
bin/hardlight: $(CORE) | compiler
	@mkdir -p bin
	cd engine && $(BLOOD) build --release -o ../bin/hardlight
bin/$(LIBRARY): $(CORE) | compiler
	@mkdir -p bin bindings
	cd engine && $(BLOOD) build hardlight --release --emit cdylib -o ../bin/$(LIBRARY) --emit-header ../bindings/hardlight.h

check: compiler
	cd engine && $(BLOOD) check && $(BLOOD) lint && $(BLOOD) test --release
	cd validation/measure && $(BLOOD) check && $(BLOOD) lint && $(BLOOD) test --release

test: native check
	$(PYTHON) -m pytest -q -p no:cacheprovider --tb=short tests validation -m 'not native and not browser'

build/portable/.ready: $(APP) | compiler
	mkdir -p build/portable
	cp $(APP) build/portable/
	touch $@
build/hardlight.wasm: build/portable/.ready
	cd build/portable && $(BLOOD) build hardlight --release --target wasm32-unknown-unknown --emit cdylib -o ../hardlight.wasm
build/printer: $(wildcard studio/pack/*.blood) | compiler
	mkdir -p build
	cd studio/pack && $(BLOOD) build --release -o ../../build/printer
studio-check: build/portable/.ready
	cd studio/pack && $(BLOOD) check && $(BLOOD) lint && $(BLOOD) test --release
	cd build/portable && $(BLOOD) check && $(BLOOD) lint && $(BLOOD) test --release
studio: examples/studio.html
examples/studio.html: build/hardlight.wasm build/printer data/atlas.json data/evidence.json studio/studio.html.in studio/dom.js studio/studio.css studio/tokens.css LICENSE BLOOD-LICENSE
	cd studio && ../build/printer studio.html.in ../examples/studio.html ../build/hardlight.wasm ../data/atlas.json ../data/evidence.json

build/hardlight-pack: $(CORE) | compiler
	mkdir -p build
	cd engine && $(BLOOD) build hardlight.pack.main --release -o ../build/hardlight-pack

# OPEN_UI points to a separately authorized, local, pinned metadata checkout.
# Never stage local/ in an archive. Refuse to overwrite an existing projection.
private-index: build/hardlight-pack
	@test -n "$${OPEN_UI:-}" && test -d "$$OPEN_UI" && test ! -L local && test ! -e local/open-ui.hlx && test ! -L local/open-ui.hlx
	(cd "$$OPEN_UI" && $(SHA256SUM) -c "$(CURDIR)/validation/open-ui.sha256")
	@umask 077; mkdir -p local; part=$$(mktemp "local/field.XXXXXXXX"); \
	build/hardlight-pack "$$OPEN_UI" > "$$part"; \
	printf '%s  %s\n' 'cc8b5913eb235ac9fbcf0b3f2f3e3275beb30b6e50c0a0e10b7e5d1933344e48' "$$part" | $(SHA256SUM) -c -; \
	mv -n "$$part" local/open-ui.hlx; test ! -e "$$part"

bench-tools: native
	mkdir -p build
	cd validation/measure && $(BLOOD) build measure.main --release -o ../../build/measure
	cd validation/measure && $(BLOOD) build measure.design.main --release -o ../../build/score
	cd validation/measure && $(BLOOD) build measure.wire.main --release -o ../../build/wire

wheel: native
	mkdir -p dist
	$(PYTHON) -B bindings/pep517.py dist