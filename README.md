# Canonical norms at torsion points on Jacobians

Mack Grenfell · 16 December 2026 · Unrefereed preprint

[Read the eight-page paper](paper/heights.pdf) · [LaTeX source](paper/heights.tex) · [Examples](checks/local.py) · [Lean proofs](lean/HeightTorsion.lean) · [Replay report](lean/verified.txt) · [Citation](#citation)

> **Review correction · 19 December 2026.** Mack Grenfell did not personally check the mathematical arguments in this or any earlier draft. The earlier README incorrectly reported human checks.

## Contributions and review

This preprint is primarily AI-generated. OpenAI Codex developed the arguments, wrote the text and prepared the checks. Gemini Neon assisted with literature searches and critique of an earlier torsion argument. The present revision, including the resultant formula, its normalization, the interpolation argument and the single-Jacobian constructions, has had AI review only.

## Results

Fix a number field K. At a torsion point the canonical height vanishes, but the local log norms of a vector in a theta fibre can give a nonzero class. The paper determines which homogeneous quadratic maps into the degree-zero Arakelov class group of K can arise this way.

| Result | Fixed data | What may vary |
| --- | --- | --- |
| Theorem 1 | K and a power of a cyclic group of order m ≥ 2 | For a prescribed map, the construction chooses one curve over the rationals and an embedding into its Jacobian over K. |
| Theorem 4 | K, any finite abelian group, a product of Jacobians and one embedding | The bundle is pulled back from the product theta bundle by a group automorphism over the rationals. |
| Corollary 5 | K, a direct summand of a fixed power of a cyclic group, one curve and its theta bundle | The embedding into the Jacobian may depend on the map. |

The direct-summand condition gives a retraction. A subgroup inclusion alone need not extend every quadratic map. Section 5 gives both a split example and a failure of extension. The order bound at a point of order m is m gcd(2,m), sharp over every field of positive unit rank.

[Proposition 2](paper/fibres.tex) computes the norm of an actual vector over the field of the factor. Equation (9) clears the simple diagonal pole before restriction. The comparison with de Jong uses the same absolute value on both sides. [Lemma 3](paper/realization.tex) prescribes the mixed and diagonal resultants by rational interpolation.

[Corollary 6](paper/kummer.tex) puts a prescribed finite subgroup of Kummer classes in the image of the connecting map on m-torsion for one isogeny. This is a statement over fields only. All references appear in the [bibliography](paper/references.tex).

## Reproduction

From the package root, verify the [manifest](SHA256SUMS) before rebuilding. It covers every other packaged file. The Python tests use only the standard library on Python 3.9 or newer. Leave assertions enabled.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B checks/local.py
```

The tests enumerate all 64 quadratic maps from C₂ × C₄ to C₈ and check the 96 coefficient choices for C₂ × C₆ to C₁₂ under the retraction from C₆². They also check a failure of extension, the genus-two example, six rational interpolations with a nonsplit factor, one interpolation over a quadratic field, and the parity and order formulas for m from 2 through 256.

The PDF was built with pdfTeX 1.40.29 from TeX Live 2026, using the article class, T1 encoding, Palatino via mathpazo, the AMS packages, geometry, microtype, fancyhdr, xcolor and hyperref. To rebuild separately from the supplied PDF, use a new output directory and all six LaTeX files.

```sh
(
  set -e
  mkdir rebuild
  cp paper/*.tex rebuild/
  cd rebuild
  export SOURCE_DATE_EPOCH=1797379200
  for pass in 1 2 3
  do
    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error heights.tex
  done
  cmp heights.pdf ../paper/heights.pdf
)
```

Two clean three-pass builds with the same TeX distribution produced byte-identical PDFs. Other versions of the tools or fonts may give different bytes.

## Lean scope and replay

The six results in [HeightTorsion](lean/HeightTorsion.lean) cover square and mixed periods, the order bound, the expansion on natural representatives and two integer identities used in the diagonal exponents. The geometry, descent, interpolation, simultaneous constructions and isogeny proof have no formal verification. The exact examples are tests of particular cases.

The [checker](lean/check.py) requires Git, Python 3, Lean 4.24.0 at `797c613eb9b6d4ec95db23e3e00af9ac6657f24b` and a clean checkout of [Mathlib at the pinned commit](https://github.com/leanprover-community/mathlib4/tree/f897ebcf72cd16f89ab4577d0c826cd14afaafc7) with the imported modules and dependencies built. Set `MATHLIB_ROOT` to that checkout. In an environment with the pinned Lean on `PATH` and the build and dependencies on `LEAN_PATH`, run `python3 -B lean/check.py "$MATHLIB_ROOT"`. Alternatively use Lake to set up the environment.

```sh
checker="$PWD/lean/check.py"
(
  cd "${MATHLIB_ROOT:?Set MATHLIB_ROOT to the pinned Mathlib checkout}"
  lake env python3 -B "$checker" "$PWD"
)
```

The recorded run compiled the local module in an empty output directory with warnings treated as errors. All six axiom reports used only standard Lean axioms. The toolchain and prebuilt dependency objects are trusted.

## Citation

[Mack Grenfell](https://orcid.org/0009-0009-6690-5121) (contributor). *Canonical norms at torsion points on Jacobians*. Preprint, 2026. [GitHub release v1](https://github.com/macklpgr/torsion-norms/releases/tag/v1).

The text is primarily AI-generated. The [citation file](CITATION.cff) lists names for contributor credit only.

[Source and checks at `f8622d704d02`](https://github.com/macklpgr/torsion-norms/tree/f8622d704d026b4f034ac50b197055060dc9be9d) · [Original release PDF](https://github.com/macklpgr/torsion-norms/releases/download/v1/torsion-norms.pdf)

SHA-256 of the release PDF

`e999bfa35bc7a6a292fbb63e07e17b4e6468f34f71991080a3ca710b19dee32f`
