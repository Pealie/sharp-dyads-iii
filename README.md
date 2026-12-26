# Sharp Dyads III

## A 24-detector bound for distinct and simple zeros of the Riemann zeta-function

**Neil Thomson** · Prime-Pair Research Programme · Preprint v1.0 · 26 December 2026

[Publication page](https://pealie.github.io/sharp-dyads-iii/) · [Paper (PDF, 8 pages)](Sharp_Dyads_III.pdf) · [Review package (ZIP)](https://github.com/Pealie/sharp-dyads-iii/releases/download/v1.0/Sharp_Dyads_III.zip) · [Release v1.0](https://github.com/Pealie/sharp-dyads-iii/releases/tag/v1.0)

The paper keeps Yi Liu’s 24 derivative detectors and changes the positive forms used for three multiplicity classes. It documents the mathematical calculation, the engineering of a proof checked by Lean and nanoda, and the subsequent use of the *Sharp Dyads II* estimate by Bei Yi and Rafał Wiktorowicz.

### Main result

Under the Riemann hypothesis, the following lower limiting proportions hold on both $(T,2T]$ and $(0,T]$. The denominator counts all non-trivial zeros with multiplicity. The result gives no effective starting height.

| Quantity | Lower bound | Evidence in this release |
| --- | ---: | --- |
| Distinct zeros on the critical line | **85.75618031075%** | [Distinct v8](https://www.riemannzeta.fun/submissions/sharp-dyads-iii-d24-projected-distinct-v8), verified 26 December 2026 at 12:46:40.504 UTC |
| Simple zeros | **71.5123606215%** | Corollary of $S \ge 2D-N$ on each interval, Section 3 |

The [attestation](verification/attestation.json) identifies **N Thomson (@Pealie)** and covers the distinct-zero inequalities and strict improvement over the previous record. The service included its pinned RH proof in the final replay. This release makes no separate claim of ranked acceptance for the simple-zero corollary. The [ledger at acceptance](https://github.com/josusanmartin/riemann/blob/161f78ba9346c2033073a496a8a46572843cfb17/data/records.json) fixes the historical comparison.

### Where the improvement comes from

The simple-class factor grows from 77 to 156 columns. Two further corrections act on the double and higher-multiplicity classes. In the exact decomposition $K=P+A-E$, the smaller residual charge $E$ explains 90.38% of the unrounded gain over Wiktorowicz’s Z-4265.

Section 5 tests all eight subsets of the three fixed updates. Every non-empty proper subset lowers the value relative to the original 24-detector certificate. Applying all three together increases it. A concavity argument describes a simultaneous path between the two endpoint Gram matrices. The six intermediate comparisons are arithmetic experiments.

The comparison is with the [24-detector companion note](https://pealie.github.io/sharp-dyads-ii/companion/). The [larger constructions in Sharp Dyads II](https://pealie.github.io/sharp-dyads-ii/) have a different verification history and include higher conditional values.

### Reproduce the finite calculation

From the repository root or extracted review package, with Python 3.10 or later and its standard library, run

```sh
python3 arithmetic/check.py proof/Solution.lean
python3 arithmetic/events.py proof/Solution.lean
python3 arithmetic/unpack.py proof/Solution.lean chunks
```

The first two commands reproduce the comparisons and all 28 pairs of suffix totals. The last creates a new directory of readable proof chunks. [Arithmetic notes](arithmetic/README.md) describe optional checks against the two earlier source files. [Verification guide](Verification.md) covers the formal proof, adoption evidence, timing data and checksums. The Python tests operate on data and do not run the Lean code.

### Citation

N. Thomson, *Sharp Dyads III. A 24-detector bound for distinct and simple zeros of the Riemann zeta-function*, Prime-Pair Research Programme, preprint v1.0, 26 December 2026. https://pealie.github.io/sharp-dyads-iii/

[BibTeX](citation.bib) · [Citation File Format](CITATION.cff) · [LaTeX source](Sharp_Dyads_III.tex) · [Release checksums](SHA256SUMS) · [Source notices](NOTICE.md)

OpenAI ChatGPT and Codex assisted with the mathematics, implementation, verification work and writing. The manuscript is available for independent specialist review.
