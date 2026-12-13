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

# R7: score every confirmatory draw from the committed input bundle with the frozen scorers, then tables,
# Wilson intervals, sensitivity and figures. Offline, stdlib only; outputs in analysis/results/ with SHA256SUMS.
BUILD := build/confirm
OUT := analysis/results
report:
	rm -rf $(BUILD) && mkdir -p $(BUILD) $(OUT)
	tar -xzf runs/confirm-inputs.tar.gz -C $(BUILD)
	cd $(BUILD) && LC_ALL=C $(PY) $(CURDIR)/analysis/score.py $$(LC_ALL=C ls -d */) > $(CURDIR)/$(OUT)/scores.jsonl
	$(PY) analysis/summary.py $(OUT)/scores.jsonl runs/manifest.csv > $(OUT)/summary.json
	$(PY) analysis/report.py $(BUILD) $(OUT)/scores.jsonl runs/manifest.csv $(OUT)/summary.json $(OUT)
	cd $(OUT) && LC_ALL=C shasum -a 256 fig-concordance.svg fig-loss.svg metrics.csv results.md scores.jsonl sensitivity.json stats.json summary.json > SHA256SUMS
	cat $(OUT)/SHA256SUMS

kill-switch:
	scripts/kill-switch.sh
