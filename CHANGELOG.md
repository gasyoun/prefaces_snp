# Changelog

_Created: 25-12-2026 · Last updated: 25-12-2026_

_Dr. Mārcis Gasūns_

All notable changes to this repo. Format loosely follows keep-a-changelog; dates are DD-MM-YYYY.

## [Unreleased]

### Fixed

- 25-12-2026 — nightly bughunt: `prefaces/build_combined.py` silently corrupted regeneration since the H4092 byline pass — `split()` missed front matter preceded by the `_Created:` byline line (metadata lost, YAML block leaked into the body) and `slug()` emitted dead TOC anchors (GitHub maps each space to its own hyphen). Fixed, artifacts regenerated, verified byte-identical to the committed editions except the dated byline ([#13](https://github.com/gasyoun/prefaces_snp/pull/13)). Full findings: [BUGHUNT-FINDINGS-prefaces_snp-25.12.2026.md](https://github.com/gasyoun/prefaces_snp/blob/main/BUGHUNT-FINDINGS-prefaces_snp-25.12.2026.md).
