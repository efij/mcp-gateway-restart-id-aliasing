# Offline targets need only python3 (stdlib). egress-test and smoke need Docker and the pinned images.
PY := python3 -I
SMOKE_RAW ?= $(abspath runs/raw/smoke)
# Raw run data lives outside git; set RAW to the main checkout's runs/raw when running from a worktree.
RAW ?= $(abspath runs/raw)

.PHONY: test egress-test smoke pilot confirm manifest report kill-switch

test:
	$(PY) -m unittest discover -s analysis/tests -t . -v
	$(PY) -m unittest discover -s harness/tests -t . -v

egress-test:
	$(PY) harness/run.py --egress-test

# One draw per cell; smoke output is not pilot or confirmatory data and stays outside git.
smoke:
	@for c in $$($(PY) harness/run.py --list); do \
	  R24_RAW=$(SMOKE_RAW) $(PY) harness/run.py --cell $$c --draw 0 --phase smoke || echo "smoke failed: $$c"; \
	  done
	$(PY) analysis/score.py $(SMOKE_RAW)/*/ > $(SMOKE_RAW)/scores.jsonl; echo "scores: $(SMOKE_RAW)/scores.jsonl"

# Pilot: 3 draws per cell on pilot seeds (protocol section 11); never reused in confirmatory results.
pilot: egress-test
	$(PY) harness/batch.py --phase pilot --n 3 --raw $(RAW)/pilot

# Confirmatory: the frozen matrix (n from harness/cells.json), confirm seeds; refuses unless FROZEN and clean.
confirm: egress-test
	$(PY) harness/batch.py --phase confirm --raw $(RAW)/confirm

manifest:
	$(PY) harness/batch.py --manifest $(RAW)/confirm > runs/manifest.csv

# Placeholder until R7: analysis over the frozen confirmatory runs goes here.
report:
	@echo "report: not implemented before the protocol freeze (R7)"; exit 1

kill-switch:
	scripts/kill-switch.sh
