# A two-edge path can escape a strict single-edge local trap

In the sealed finite domain, two-edge-path exchanges improve final weight in **2 of 1,536 contexts** compared with one-edge exchanges, tie in1,534 and are worse in0. Both advantages occur at stretch2, ascending equal-weight edge order and all-unit edge weights. The result is narrow and tied to the stated strict-improvement rule; equal-cost plateau moves were not tested.

| Policy | Sum of final weights | Exact-optimum hits | Maximum weight/optimum | Accepted exchanges |
|---|---:|---:|---:|---:|
| Greedy |25,341|1,501|26/17|0|
| Exact deletion |25,341|1,501|26/17|0|
| One-edge exchange |25,144|1,534|5/4|34|
| Two-edge-path exchange |25,142|1,536|1|35|
| Exact optimum |25,142|1,536|1|0|

The larger neighborhood improves35contexts relative to greedy/exact deletion. The two advantages over one-edge exchange are post-hoc illustrative cases773(fan) and965(wheel), not a separately selected evaluation set.

Case773: the greedy five-edge cycle has mask31 and weight5. No strict one-edge addition/removal move improves it. Adding edges5and6 (two meeting diagonals, weight2) and removing edges1,2and4(weight3) yields mask105, weight4, with maximum stretch2 before and after. Case965: greedy weight6, one-edge final5, two-edge final4. Changing equal-weight order is part of the frozen domain; do not portray these examples as tie-independent failures.

All1,536contexts are authored:8explicit planar graphs×32weights×3stretchlimits×2orders. Graphs have3–6vertices and3–8edges. Exhaustive subset tables make exact optima and all permitted exchange decisions available. Repeated/equivalent contexts remain. These are exact domain counts, not natural frequencies or independent samples. There is no uncertainty estimate, measured network performance, scalable runtime or matched-compute claim.

The paper develops a theoretical bicriteria approximation. This study reimplements its elementary greedy rule and tests an original, bounded short-path exchange neighborhood while keeping exactly the same stretch threshold. It does not implement Algorithm1, multiset-charging DP, its asymptotic theorem, Section6's full hard family or the NP-hardness reduction. Hitting every tiny-graph optimum does not imply a general guarantee. Strict descent may prevent neutral sequences that could help one-edge exchange. Larger neighborhoods can also follow different trajectories, so monotone final improvement is not assumed generally.

Independent checks enumerate all simple paths and derive subset distances by path-edge containment, separately from the scorer's Floyd–Warshall code. They check170,496context-subset distance tables (including repeated contexts),7,749saved policy states,69accepted moves and251,310scalar/distance fields, plus all greedy decisions, feasible sets, optimum masks, stopping choices, aggregates and strata. Seven hand groups,13invalid contexts,eightplantedcorruptions and byte-identical clean replay pass. Two fresh local runs and independent checking agree exactly with preserved originals. No first scientific failure occurred; first logs are retained. Fresh Linux reproduction and hosted checks remain separate publication gates.

A useful next question is whether permitting equal-cost intermediate steps changes the single-edge trap. That extension has not been run and is not silently folded into this protocol.
