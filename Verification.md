# Verification guide for Sharp Dyads III

**Neil Thomson · 26 December 2026 · v1.0**

## Scope of the formal result

The [public Distinct v8 record](https://www.riemannzeta.fun/submissions/sharp-dyads-iii-d24-projected-distinct-v8) is for an exact fraction of 17151236062150/20000000000000. This is 85.75618031075%. The leaderboard display shortens this value. The theorem is asymptotic and applies separately to the dyadic and cumulative counts. The simple-zero corollary follows in Section 3 of the paper.

The [archived evidence at fdb2395](https://github.com/josusanmartin/riemann/tree/fdb2395398f39b507e15cd6219a7c490e01ae1f1/submissions/sharp-dyads-iii-d24-projected-distinct-v8) contains exactly the four files listed below. They have the same relative paths here.

| File | What to check |
| --- | --- |
| [submission.json](submission.json) | Author, score, method, proof target names, AI attribution and licence |
| [proof/Solution.lean](proof/Solution.lean) | Source notices on lines 1–48 and the three submitted theorems at the end |
| [verification/verifier.log](verification/verifier.log) | Original admission, automatic 28 GiB retry, statement matching, final axiom check, both replays and the two export hashes |
| [verification/attestation.json](verification/attestation.json) | Predecessor, exact score, verified time, kernel results, RH revision and proof export digests |

The verdict was recorded at **2026-12-26 12:46:40.504 UTC**. The previous record was Z-4265 Distinct. The [ledger commit](https://github.com/josusanmartin/riemann/commit/161f78ba9346c2033073a496a8a46572843cfb17) records its replacement. The receipt is for the two distinct-zero intervals and the strict comparison. It does not attest the simple-zero corollary separately or cover the paper’s experimental comparisons.

## Three different checks

1. **File integrity.** The raw 1,901,379-byte Lean file has SHA-256 `8a2b9ebf44b4491e40a243f2f33a292bb332a29c4a5dec97f2c32c0c2a6285da`. The attestation identifies the sealed reference and solution exports separately. Comparing the raw file to an export hash would be an error.
2. **Exact arithmetic.** See the [arithmetic instructions](arithmetic/README.md). The [projection and comparison output](verification/arithmetic.txt) and [event reconstruction output](verification/events.txt) were generated with the supplied Python scripts. The programs compare integers before displaying decimal approximations. In the event table, labels 1, 2 and 3 refer respectively to the updates U, X₁ and X₂ in the paper. The two earlier totals can be checked against the original proof sources using the optional `--prior` argument.
3. **Kernel replay.** The archived log records the service’s replay. The submitted file depends on generated challenge declarations and the pinned imports. It is not a self-contained Lake project. To repeat the full check, follow the [verifier’s reproduction instructions](https://www.riemannzeta.fun/methodology) in an isolated Linux environment using the [repository as at acceptance](https://github.com/josusanmartin/riemann/tree/161f78ba9346c2033073a496a8a46572843cfb17), the submission ID from the manifest and the incumbent reconstructed at admission. Use the recorded 28 GiB allowance for the larger-worker run. Compare the matched target names, dependencies and verdict with the receipt. The new Python tests do not repeat kernel replay.

### Guide to the expanded proof

Running `python3 arithmetic/unpack.py proof/Solution.lean chunks` in a clean extraction gives 33 text chunks. The zero-based references below are for these files. Numeric tables are packed separately. Expanding the source leaves those table references in place.

| Location | Role in the argument |
| --- | --- |
| 00, lines 667–697 and 1282 onwards | Construction of the three changes of factor and the integer trace |
| 06, lines 996–1013 | Assignment of 18 block outputs to the three multiplicity classes |
| 11, lines 340–357 | The five-pass checkpoint and the remaining fifteen merge passes |
| 20, lines 5937–5952 | Weighted excess multiplicity and the class indicators |
| 24, lines 3901 onwards and 7456 onwards | Passage to both counting intervals and the analytic inputs under RH |
| 28, lines 4254–4344 | Sparse representation and dot-product equivalence |
| 32, lines 7–19, 57–310 | Scaled inequality, event definitions, paired recursion and suffix checks |
| 32, lines 325–347, 657–722, 729–749 | Shared residual, verification lemma, centres and radii |
| 32, lines 1033–1115 | Identification of totals, final comparison and `PrimePair24.bound` |
| Outer file, lines 462–484 | Strict improvement and the two final distinct-zero theorems |

The pre-link statements depend on the named RH placeholder. After linking, the comparator matched the RH declaration and the three targets, allowing only `propext`, `Classical.choice` and `Quot.sound`. The log records warnings about the reference template, deprecated syntax and high exponents. The final replay succeeded with nanoda 0.4.32 and Lean. The site records expert review separately.

## Verification engineering

The [v7 timeout receipt](https://github.com/josusanmartin/riemann/blob/6375f0da03f575738de76badedbdbe6c7ee89e4c/runtime/submission-queue.json#L6-L27) records the earlier timeout. It supplies no mathematical verdict. The v8 log records an automatic memory retry using the same archived proof. The interval between initial admission and final acceptance includes time outside proof checking.

[Midpoint measurements](verification/midpoint.csv) transcribe the programme’s local 25 December 2026 timing record. Each variant was measured once, some jobs overlapped and imports were prepared separately. Both replays means the sum of the nanoda and Lean replay times. No hosted runtime estimate follows from this component comparison. Raw private working archives and account logs are excluded.

## Documentary history

Times are from the respective attestations, in UTC in December 2026. Source notices record attribution and changes. Each manifest describes its own submission.

| Submission | Verified UTC | Pinned evidence |
| --- | --- | --- |
| [Thomson · II Simple](https://www.riemannzeta.fun/submissions/sharp-dyads-ii-d24-simple) | 21 Dec 01:23:23.661 | [Source](https://github.com/josusanmartin/riemann/blob/61a2941de2131abe414107c98bf5b02b2fda7990/submissions/sharp-dyads-ii-d24-simple/proof/Solution.lean) · [Manifest](https://github.com/josusanmartin/riemann/blob/61a2941de2131abe414107c98bf5b02b2fda7990/submissions/sharp-dyads-ii-d24-simple/submission.json) · [Receipt](https://github.com/josusanmartin/riemann/blob/61a2941de2131abe414107c98bf5b02b2fda7990/submissions/sharp-dyads-ii-d24-simple/verification/attestation.json) |
| [Thomson · II Distinct](https://www.riemannzeta.fun/submissions/sharp-dyads-ii-d24-distinct-v2) | 21 Dec 21:25:44.584 | [Source](https://github.com/josusanmartin/riemann/blob/2f0d44dfa86b524c1c7b30878b376ffe21f9c0a2/submissions/sharp-dyads-ii-d24-distinct-v2/proof/Solution.lean) · [Manifest](https://github.com/josusanmartin/riemann/blob/2f0d44dfa86b524c1c7b30878b376ffe21f9c0a2/submissions/sharp-dyads-ii-d24-distinct-v2/submission.json) · [Receipt](https://github.com/josusanmartin/riemann/blob/2f0d44dfa86b524c1c7b30878b376ffe21f9c0a2/submissions/sharp-dyads-ii-d24-distinct-v2/verification/attestation.json) |
| [Bei Yi · T069](https://www.riemannzeta.fun/submissions/beiyi-k24-shared-midpoint-t069-fast) | 22 Dec 09:28:11.570 | [Source](https://github.com/josusanmartin/riemann/blob/a4819ffc3b0de3001cc3b5a9baa02ea72d55c66e/submissions/beiyi-k24-shared-midpoint-t069-fast/proof/Solution.lean) · [Manifest](https://github.com/josusanmartin/riemann/blob/a4819ffc3b0de3001cc3b5a9baa02ea72d55c66e/submissions/beiyi-k24-shared-midpoint-t069-fast/submission.json) · [Receipt](https://github.com/josusanmartin/riemann/blob/a4819ffc3b0de3001cc3b5a9baa02ea72d55c66e/submissions/beiyi-k24-shared-midpoint-t069-fast/verification/attestation.json) |
| [Wiktorowicz · Z-4265 Distinct](https://www.riemannzeta.fun/submissions/novarax-z4265-critical-line) | 25 Dec 03:24:17.636 | [Source](https://github.com/josusanmartin/riemann/blob/09722cba48c4d921f98c13afb161e4bfaaed4405/submissions/novarax-z4265-critical-line/proof/Solution.lean) · [Manifest](https://github.com/josusanmartin/riemann/blob/09722cba48c4d921f98c13afb161e4bfaaed4405/submissions/novarax-z4265-critical-line/submission.json) · [Receipt](https://github.com/josusanmartin/riemann/blob/09722cba48c4d921f98c13afb161e4bfaaed4405/submissions/novarax-z4265-critical-line/verification/attestation.json) |
| [Wiktorowicz · Z-4265 Simple](https://www.riemannzeta.fun/submissions/novarax-z4265-simple-zeros-v2) | 25 Dec 11:31:57.420 | [Source](https://github.com/josusanmartin/riemann/blob/8d5eb5d776e352d016598d1630fdf4b3bedb53fd/submissions/novarax-z4265-simple-zeros-v2/proof/Solution.lean) · [Manifest](https://github.com/josusanmartin/riemann/blob/8d5eb5d776e352d016598d1630fdf4b3bedb53fd/submissions/novarax-z4265-simple-zeros-v2/submission.json) · [Receipt](https://github.com/josusanmartin/riemann/blob/8d5eb5d776e352d016598d1630fdf4b3bedb53fd/submissions/novarax-z4265-simple-zeros-v2/verification/attestation.json) |
| [Thomson · III Distinct](https://www.riemannzeta.fun/submissions/sharp-dyads-iii-d24-projected-distinct-v8) | 26 Dec 12:46:40.504 | [Source](https://github.com/josusanmartin/riemann/blob/fdb2395398f39b507e15cd6219a7c490e01ae1f1/submissions/sharp-dyads-iii-d24-projected-distinct-v8/proof/Solution.lean) · [Manifest](https://github.com/josusanmartin/riemann/blob/fdb2395398f39b507e15cd6219a7c490e01ae1f1/submissions/sharp-dyads-iii-d24-projected-distinct-v8/submission.json) · [Receipt](https://github.com/josusanmartin/riemann/blob/fdb2395398f39b507e15cd6219a7c490e01ae1f1/submissions/sharp-dyads-iii-d24-projected-distinct-v8/verification/attestation.json) |

Bei Yi’s T069 source, lines 1–6, identifies Thomson’s midpoint calculation and [de la Cerda’s 146-column update](https://github.com/josusanmartin/riemann/tree/894a360737011dfd2da0af62607e9d673dc302b7/submissions/distinct-shared-gram-k24-r146-v2). The two Z-4265 files record their dependence on T069. Its Simple file also names the earlier Thomson Simple proof for the ranked targets. In turn, v8 lines 14–32 acknowledge the proof-engineering techniques taken from T069. This evidence is specific to those files. The preprint has not undergone independent peer review.

## Rebuild the paper and verify downloads

Compile the LaTeX source twice with pdfLaTeX, or run `latexmk -pdf Sharp_Dyads_III.tex`. A fresh typesetting run can change metadata and hence the PDF hash.

For release downloads, place the PDF, ZIP and `SHA256SUMS` together and run `sha256sum -c SHA256SUMS`. For the repository or the extracted ZIP, run `sha256sum -c MANIFEST.sha256` from its root before rebuilding. The internal manifest covers the paper, checks, evidence, citation files and documentation. It excludes itself, the download checksums and the web presentation.
