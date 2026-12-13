# Post-restart id aliasing in MCP gateway audit logs

Status: private draft. Not for publication.

## Reproduce the results offline

Needs `python3` (3.11 or later, standard library only), `make`, `tar` and `shasum`. No network, no Docker.

```sh
make test      # unit tests for the scorers, report and harness
make report    # scores the 190 confirmatory draws in runs/confirm-inputs.tar.gz and writes analysis/results/
git diff --exit-code analysis/results && echo "byte-identical to the committed results"
```

`make report` rewrites every file in `analysis/results/` and prints their sha256 (`analysis/results/SHA256SUMS`). An empty `git diff` means the regenerated files match the committed ones byte for byte.
