# Distinct multiples in three blocks

[Read the research draft](erdos709-v2.pdf) · [TeX source](erdos709-v2.tex) · [Problem 709](https://erdosproblemaday.com/problem/709)

This is a proposed partial result under review. The claim is that every block of 3M consecutive integers admits a different multiple for each of n distinct integers at least two with maximum M, for n up to 14. This is uniform in M and the starting point. The proof covers independently translated real progressions of distinct positive steps at most M.

For Problem 709 the resulting exact values are 1 for n = 1, 2 for 2–5, and 3 for 6–14. The asymptotic question remains open. See [van Doorn, Li and Tang, Theorems 2.1 and 3.1 and Remark 3.3](https://arxiv.org/pdf/2603.28636) for the antecedents through five and the obstruction below three. The part to assess here is the upper bound at exactly 3M. No priority claim is made.

## How to verify

Run the following from the directory containing this README. Use Python 3.10 or later. No pip packages are needed. On Windows, replace python3 with py -3 if appropriate.

```sh
python3 checks/reproduce.py
```

This runs the Python proof from scratch, compares all rows with both archived results, then runs the controls. To also build and rerun the second implementation with a C++17 compiler, use the following command instead. The default compiler is g++ and can be changed via CXX.

```sh
python3 checks/reproduce.py --cpp
```

Allow several minutes for both programs, depending on hardware. They work in a temporary directory. Look for a zero exit status and a final PASS. A quick check of just the stored tables and controls is available with `python3 checks/audit.py`. That quick check skips the large enumeration.

## What is checked

Sections 3 and 4 prove the result through twelve without code. A smallest family violating Hall's condition would consist of k progressions with exactly k−1 distinct points in their union. Recording the last point in block one, all points in block two and the first point in block three turns every such obstruction into one of finitely many ordered patterns. The proof of coverage is in Section 5.

Each program enumerates compatible families of fragments and tests their arithmetic-progression equations. It must show that two ordered points coincide or that two different progressions have the same step. It stops with an error on any unresolved family. The calculation never bounds the moduli or tests a finite set of starting positions.

| k | Block size triples up to reversal | Equal points | Equal steps after point test | Total families |
|---|---:|---:|---:|---:|
| 10 | 1 | 0 | 0 | 0 |
| 11 | 2 | 0 | 0 | 0 |
| 12 | 5 | 10 | 0 | 10 |
| 13 | 5 | 562 | 7 | 569 |
| 14 | 9 | 285679 | 647 | 286326 |

The rows through twelve overlap the hand proof. The totals count cliques before the linear tests. They do not count actual realizations.

- [Python](checks/verify.py) uses a greedy coloring bound and integer row reduction. The complete program also appears in the paper. [Recorded run](results/python.txt).
- [C++](checks/crosscheck.cpp) uses uncolored recursion, explicit middle subsets, and substitution in a different pivot order. It runs controls before enumeration. Its integer size guard aborts on excessive growth. [Recorded run](results/cpp.txt).
- [Audit](checks/audit.py) checks coverage, both tables, the inequalities in the hand proof, five concrete examples for the lower bound and a small brute-force enumeration. The controls include two forced equalities and a realizable example from the paper which must survive. [Recorded audit](results/audit.txt).
- Both implementations use the same mathematical reduction. Agreement tests implementation errors. It cannot certify the reduction itself or replace mathematical review.

## Manual reproduction

Tested with Python 3.12.16 and GCC 14.2.0. The optional sanitizer flags below were used in the recorded C++ check.

```sh
python3 checks/verify.py > fresh-python.txt
g++ -std=c++17 -O3 -Wall -Wextra -fsanitize=signed-integer-overflow -fno-sanitize-recover=all checks/crosscheck.cpp -o check709
./check709 > fresh-cpp.txt
python3 checks/audit.py fresh-python.txt fresh-cpp.txt
```

To compile the manuscript from this directory, run `pdflatex -halt-on-error erdos709-v2.tex` twice with a standard TeX Live installation. The appendix reads its program directly from checks/verify.py.

## Provenance

Iván Fuentes coordinated the AI cross-review. Claude Opus 5.5 did earlier computational work on the problem and an adversarial review of this version. GPT-6.3 Astra developed the three-block argument and the extension to fourteen, drafted this revision, and wrote and ran its checks. Fuentes reports no personal mathematical verification. This draft has no claim of human peer review or formal verification.

This repository is self-contained and needs no external solvers. A solver result of unknown must never be treated as a proof of infeasibility.
