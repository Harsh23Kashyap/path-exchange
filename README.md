# Path Exchange

A saved small-graph inspector inspired by Hung Le and collaborators' planar-spanner work. Open an actual graph, compare exchange neighborhoods with an exact optimum, step through saved before/after states, inspect all pairwise distances and export evidence identifiers.

The two-edge-path neighborhood improves2of1,536authored contexts over one-edge exchange; the other1,534tie. Both advantages occur with unit edge weights, ascending tie order and stretch2. This is a narrow strict-descent result, not a general optimality theorem or an implementation of the paper's full dynamic program.

## Reproduce

Python3.12or later, standard library only. Original execution used Python3.14.7 on macOS. No external data, model, optimizer or upstream package needed.

```sh
python3 research/check.py
python3 research/controls.py --skip-replay
python3 research/fresh_check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

For a separate study run, use `python3 research/study.py --output /new/empty/path`; then `python3 research/check.py --results /path --report /path/check.json`. The scorer refuses to replace study.json. The frozen generator refuses to overwrite the input cohort; do not rerun it routinely.

The independent checker uses enumerated simple paths and exhaustive feasible neighborhoods without importing the scorer. Fresh checking runs two new studies in temporary directories, verifies same-environment bytes, independently checks fresh outputs, compares values/aggregates with originals and confirms original hashes remain unchanged. Cross-environment agreement and same-environment byte replay are distinct.

The browser displays saved graph states; its optional finite playback advances between those states and can be paused. It does not run a spanner optimizer. Hashes distinguish the original PDF, cohort, complete saved study and fetched shard; none is the exported file's own hash. Read FINDINGS.md, PROTOCOL.md, SOURCES.md, QA.md, DEVIATIONS.md, DESIGN.md and NOTICE.md for scope and limitations.
