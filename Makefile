# Offline targets need only python3 (stdlib). egress-test and smoke need Docker and the pinned images.
PY := python3 -I
SMOKE_RAW ?= $(abspath runs/raw/smoke)

.PHONY: test egress-test smoke report kill-switch

test:
	$(PY) -m unittest discover -s analysis/tests -t . -v
	$(PY) -m unittest discover -s harness/tests -t . -v

egress-test:
	$(PY) harness/run.py --egress-test

# One draw per cell; smoke output is not pilot or confirmatory data and stays outside git.
smoke:
	@seed=9001; for c in $$($(PY) harness/run.py --list); do \
	  R24_RAW=$(SMOKE_RAW) $(PY) harness/run.py --cell $$c --draw $$seed || echo "smoke failed: $$c"; \
	  seed=$$((seed+1)); done
	$(PY) analysis/score.py $(SMOKE_RAW)/*/ > $(SMOKE_RAW)/scores.jsonl; echo "scores: $(SMOKE_RAW)/scores.jsonl"

# Placeholder until R7: analysis over the frozen confirmatory runs goes here.
report:
	@echo "report: not implemented before the protocol freeze (R7)"; exit 1

kill-switch:
	scripts/kill-switch.sh
