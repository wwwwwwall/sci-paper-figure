# Contributing to `sci-paper-figure`

Thank you for helping make publication-grade scientific figure design open, reproducible, and free of AI slop!

## High-Impact Contributions
1. **Canonical Architecture Modules (`scripts/canonical_modules.py`)**:
   - Follow the `mod_<name>(theme: str = "steel", framed: bool = False) -> tuple[float, float, str]` signature.
   - Use colors exclusively from `_t(theme)` so any module adapts to any journal palette in one parameter.
   - Keep internal labels legible and prefer frameless geometry (`framed=False` by default) so modules blend cleanly onto open white canvases.
2. **3D Procedural Devices & Architectures (`scripts/hybrid_3d_renderer.py`)**:
   - Build on `Iso3DScene` using back-to-front painter ordering so output PNGs are 100% free of occlusion glitches.
3. **Venue Specs & Quantitative Plot Patterns (`scripts/pub_style.py`, `references/venue-specs.md`)**:
   - Ground new venue widths, typography, and palettes in published journal author guidelines.

## Pull Request Checklist
- [ ] Zero copyrighted third-party figures added anywhere in the PR.
- [ ] Zero hardcoded local file paths (`/Users/...`, `/opt/homebrew/...`, `C:/Users/...`).
- [ ] All tests pass cleanly: `pytest -v`.
- [ ] Any newly added visual example passes `python scripts/figure_linter.py <output.png> --venue <venue> --role fig1` with `PASS` (`>= 90/100`) and passes Gate 11 (`svg_large_typography`).
