# Arithmetic for Sharp Dyads III

Run from the top of the extracted review package or repository with Python 3.10 or later and the standard library. These programs read the archived Lean file as data. They run offline, without compiling Lean.

```sh
python3 arithmetic/check.py proof/Solution.lean
python3 arithmetic/events.py proof/Solution.lean
python3 arithmetic/unpack.py proof/Solution.lean chunks
```

The last command writes a new directory with the 33 numbered text files cited in the paper. Choose an unused name for the directory. The decoder checks the source SHA-256, packet checksums and each expanded chunk against its length and checksum. It leaves the numbered table references in the text. The calculation scripts read the packed tables separately. Preserve the original LF line endings.

## What each calculation checks

`check.py` expands the change of coordinates, reads the integer factors and recomputes the scaled mixed moments. It checks the 24 × 24 Gram inverse by integer matrix multiplication. With integer matrices as named in the Lean source, the two projections are

```math
H_n = \mathrm{LN}\,Y_{:,1:n},\qquad
P_n = \frac{\operatorname{tr}(H_n^{\mathsf T}\mathrm{DN}\,H_n)}
                  {\mathrm{QD}\,\mathrm{QL}^2\,2^{66}},
\qquad n\in\{77,156\}.
```

Here the subscripts count **columns**, with 24 detectors throughout. The program checks the contribution from the extra 79 columns by a separate trace. It then reads the signed and error numerators `BP` and `EI` and forms

```math
t=2^{52}S,\qquad A=\frac{\mathrm{BP}}{2t\,\mathrm{QO}},\qquad
E=\frac{\mathrm{EI}}{2t\,2^{104}},\qquad K=P+A-E.
```

It verifies the published rational targets by exact inequalities, computes the change in each term before rounding, and derives the simple-zero consequence. Only the printed decimals use rounded arithmetic. Contributions to a net gain can exceed 100% when another term decreases.

`events.py` reconstructs the 16,471 coordinate pairs and 14,750 split events from the v8 data. It checks the signed and error totals against the Lean declarations and evaluates all eight subsets of the three changes of factor. The intermediate subsets are numerical comparisons. Only the full v8 certificate is the submitted Sharp Dyads III proof.

## Baseline audit

The default comparison uses the two pairs of prior integer totals in [baselines.json](baselines.json), with the shared scales and first 77 columns recovered from v8. To check those inputs independently, save the **raw** files linked below as `II.lean` and `NovaraX.lean` respectively, then run

```sh
python3 arithmetic/check.py proof/Solution.lean --prior II.lean NovaraX.lean
```

| Archived proof | Signed and error totals |
| --- | --- |
| [Sharp Dyads II, 21 December 2026](https://github.com/josusanmartin/riemann/blob/2f0d44dfa86b524c1c7b30878b376ffe21f9c0a2/submissions/sharp-dyads-ii-d24-distinct-v2/proof/Solution.lean#L1133-L1134) | Lines 1133–1134 |
| [R. Wiktorowicz, NovaraX, 25 December 2026](https://github.com/josusanmartin/riemann/blob/09722cba48c4d921f98c13afb161e4bfaaed4405/submissions/novarax-z4265-critical-line/proof/Solution.lean#L1108-L1109) | Lines 1108–1109 |
| [Sharp Dyads III, 26 December 2026](https://github.com/josusanmartin/riemann/blob/fdb2395398f39b507e15cd6219a7c490e01ae1f1/submissions/sharp-dyads-iii-d24-projected-distinct-v8/proof/Solution.lean) | Decoded chunk 32, lines 7–8 |

The extended check compares both earlier sources with their pinned SHA-256 digests, the stored totals, the target fractions, the common scales, both Gram matrices, the mixed-moment matrix and each entry of the original factor. The decoder supports these sources with `--label II` or `--label NovaraX`. Neither the arithmetic nor the unpacking verifies analytic premises, proves a counting theorem or repeats the two kernel checks.
