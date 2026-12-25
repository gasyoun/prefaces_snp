# BUGHUNT-FINDINGS — prefaces_snp — 25.12.2026

_Created: 25-12-2026 · Last updated: 25-12-2026_

_Dr. Mārcis Gasūns_

Nightly bug hunt (MG ruling 26-09-2026: nightly, one repo, auto-fix HIGH). Scope: all CODE in the repo — [prefaces/build_combined.py](https://github.com/gasyoun/prefaces_snp/blob/main/prefaces/build_combined.py), [.githooks/secret_gate.py](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/secret_gate.py), [.githooks/secret_rules.py](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/secret_rules.py), [.githooks/pre-push](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/pre-push), both GitHub workflows, hook wiring. Data `.md` corpus read only as build inputs. **Elapsed: wall ≈ 15 min (hunt → fix PR → report PR).** Every finding below carries live evidence actually executed this run; probes are reproduced verbatim in the evidence blocks.

---

## Ranked findings

### HIGH-1 — regeneration silently corrupts the published corpus (front matter never parsed)

- **Where:** [`split()` in prefaces/build_combined.py — pre-fix snapshot](https://github.com/gasyoun/prefaces_snp/blob/f84d6d3/prefaces/build_combined.py)
- The H4092 mechanical byline pass ([87a0c6d](https://github.com/gasyoun/prefaces_snp/commit/87a0c6d)) put a `_Created: …_` line **before** the `---` YAML fence in all 14 page files. `split()` only checked `L[0].strip()=='---'`, so on the README-documented rebuild (`DICT=snp python build_combined.py`) it never fired: all front-matter metadata was dropped (TOC anchors collapsed to `#page-NN-vol`, source links became empty `[]()`), and the YAML block + byline furniture leaked verbatim into the published body. The committed editions were no longer reproducible — the README's "reproducible generator" contract was broken, and any future regeneration would have shipped corrupted TOCs and leaked YAML to the public repo.
- **Evidence (live, this run):** rebuilt in a scratch copy; diff vs committed [snppref_all.en.md](https://github.com/gasyoun/prefaces_snp/blob/main/prefaces/snppref_all.en.md) showed every TOC entry degraded (`- [Page 01 —  (vol. ?)](#page-01-vol)` vs committed `- [Page 01 — Mādhavanidāna Title Page (vol. 1)](#page-01--mādhavanidāna-title-page-vol-1)`), empty `<sub>Source (scan): []()</sub>` links, and the raw YAML block (`source_scan: snp_001.jpg …`) printed inside the body of all 7 pages, both languages.
- **Fixed:** [PR #13](https://github.com/gasyoun/prefaces_snp/pull/13) — `split()` now locates the `---…---` fence pair anywhere in the preamble (guarding on a found closing fence) and strips trailing byline furniture. Fix attempt 1 of 3; verified green (see "What verified green").

### HIGH-2 — generator emitted dead TOC anchors (slug mismatch with GitHub's slugger)

- **Where:** [prefaces/build_combined.py, `slug()` (pre-fix snapshot)](https://github.com/gasyoun/prefaces_snp/blob/f84d6d3/prefaces/build_combined.py)
- Old `slug()` collapsed whitespace runs (`re.sub(r'\s+','-',…)`) to one hyphen, but GitHub's slugger maps **each** space to its own hyphen — the em dash in `Page 01 — Title` leaves two adjacent spaces, so GitHub renders `#page-01--title…` while the generator emitted `#page-01-title…`. Every TOC link produced by a regeneration would have been dead on github.com.
- **Evidence (live, this run):** `curl` of the rendered blob page returned exactly `id="user-content-page-01--mādhavanidāna-title-page-vol-1"` (double hyphen) for all TOC targets on [snppref_all.en.md](https://github.com/gasyoun/prefaces_snp/blob/main/prefaces/snppref_all.en.md), while the fixed-slug check before the patch produced the single-hyphen variant; after the patch the rebuilt file's anchor is byte-identical to GitHub's live anchor.
- **Fixed:** [PR #13](https://github.com/gasyoun/prefaces_snp/pull/13) — `slug()` mirrors github-slugger (punctuation dropped, one hyphen per space).

### MEDIUM-1 — managed secret-gate copy is 2 canon releases stale (v1.11.0 vs v1.13.0)

- **Where:** [.githooks/secret_gate.py, line 26](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/secret_gate.py#L26) — `GATE_VERSION = "1.11.0"`; canon at [Uprava tools/secret_gate/secret_gate.py](https://github.com/gasyoun/Uprava/blob/main/tools/secret_gate/secret_gate.py) is `GATE_VERSION = "1.13.0"` (verified by on-disk diff this run: version line is the only divergence, `secret_rules.py` identical).
- The installer contract ("do not hand-edit per repo — change the template there and re-run the installer", [secret-scan.yml](https://github.com/gasyoun/prefaces_snp/blob/main/.github/workflows/secret-scan.yml)) means this copy must track canon via the installer, not a hand edit. The gate still functions (all probes below ran clean), but two releases of measured pattern/gate fixes are not deployed here.
- **Residual:** routed to GTD (owner MG) — see Residuals below for the landing status of that row. Report-only per the MEDIUM rule; no hand edits made.

### LOW-1 — `scan_diff()` misreports line numbers on diffs that carry context lines

- **Where:** [scan_diff(), lines 137–172](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/secret_gate.py#L137-L172) — only `+` lines advance `cur_line` (line 171); context lines skip it, so each context line shifts subsequent reported numbers.
- **Evidence (live):** synthetic diff with 3 context lines before the added secret reported `line: 2` where the true new-file line is 5 (drift −3). Latent only: every wired path (`--staged`, `--pushed`, CI `--range`) passes `--unified=0`, so no context lines exist in production. No fix (report-only), recorded for future canon work.

### LOW-2 — assign-heuristic misses dict-subscript credential assignment

- **Where:** [ASSIGN_RE, secret_rules.py lines 29–31](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/secret_rules.py#L29-L31)
- **Evidence (live):** `scan_line('os.environ["STRIPE_API_KEY"] = "sk_live_9f8E…"')` → zero hits (the `"]` between key and `=` defeats the regex). Real token shapes are still caught by the gitleaks layer ([secret-scan.yml](https://github.com/gasyoun/prefaces_snp/blob/main/.github/workflows/secret-scan.yml)), so this is a heuristic gap, not an open leak path. Report-only; noise-budget clauses are measured upstream and must not be loosened casually.

### LOW-3 — stale README claims (repo-existence + file-name typo)

- **Where:** [prefaces/README.md](https://github.com/gasyoun/prefaces_snp/blob/main/prefaces/README.md) — the "⚠️ Home-repo decision needed" section states the output "has **not been committed or pushed anywhere**"; the repo has existed and been published since [ec982b6](https://github.com/gasyoun/prefaces_snp/commit/ec982b6) (12+ commits, CI, secret gate). Also the File-conventions table says `snprefNN.md` (one `p` missing) for files actually named `snpprefNN.md`. Misleads future sessions into treating the published repo as local scratch. Report-only (docs, not code).

### LOW-4 — unpinned third-party action vs the repo's own SHA-pinning policy

- **Where:** [dependabot-auto-merge.yml, line 24](https://github.com/gasyoun/prefaces_snp/blob/main/.github/workflows/dependabot-auto-merge.yml#L24) — `uses: dependabot/fetch-metadata@v3` floats on a mutable tag, while the same repo pins checkout/setup-python to full commit SHAs per its own written policy ([secret-scan.yml header](https://github.com/gasyoun/prefaces_snp/blob/main/.github/workflows/secret-scan.yml)). Official action, narrow job, no secrets beyond the stock `GITHUB_TOKEN` — LOW. Report-only.

---

## What verified green (live, this run)

- `python3 -m py_compile` on all three Python files — clean.
- [secret_gate.py](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/secret_gate.py) `--all-files` tree scan of the repo: **clean**, rc=0; the 7 JPEG scans correctly binary-skipped; no oversized/unreadable skips.
- Pre-push gate wired (`core.hooksPath = .githooks`) and the [pre-push wrapper](https://github.com/gasyoun/prefaces_snp/blob/main/.githooks/pre-push) is fail-closed (no python3 → exit 1; gate exit 2 → blocked).
- Front matter complete (`source_scan`/`source_page`/`volume`/`source_url`) in all 14 page files — metadata loss was purely a generator-side bug.
- Committed [snppref_all.en.md](https://github.com/gasyoun/prefaces_snp/blob/main/prefaces/snppref_all.en.md) / [snppref_all.ru.md](https://github.com/gasyoun/prefaces_snp/blob/main/prefaces/snppref_all.ru.md) anchors match GitHub's live rendered anchors exactly (curl probe) — the published editions were always correct; only future regenerations were at risk.
- CI range logic reviewed end-to-end: BASE-commit scanner materialization, new-branch/force-push fallbacks, deletion-event filter, cancel-in-progress false — no defects found; gitleaks lane pinned by SHA-256 hashes and judged on the same range.
- No committed secrets anywhere in the tree (gate scan + manual review).
- **Fix verification (PR #13):** rebuild output is byte-identical to both committed editions except the single dated byline line (now 25-12-2026); double-build idempotent; regenerated anchor equals GitHub's live anchor; `py_compile` clean. Fix attempts used: 1 of 3.

## Residuals

- GTD `@DO` (owner MG): re-run the canon secret-gate installer for this repo to lift v1.11.0 → v1.13.0 (MEDIUM-1). Landing status, recorded 25-12-2026: `gtd_mint_row.py` was attempted 3× and each landing bounded out tool-side (NOT LANDED at ~12 s of a 599 s budget; branch protection is not the cause — Uprava main has none on this plan and direct pushes land). The row is therefore NOT yet filed — the mint is idempotent, re-run it later; until then this line is the row's durable record.
- None other — HIGH items closed in [PR #13](https://github.com/gasyoun/prefaces_snp/pull/13); MEDIUM/LOW items are report-only by ruling.
