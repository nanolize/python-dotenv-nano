# python-dotenv-nano

[![nanolized by nanolize](https://img.shields.io/badge/nanolized_by-nanolize-76B900?style=flat&labelColor=050607)](https://nvlabs.github.io/nanolize/)
[![Upstream](https://img.shields.io/badge/upstream-theskumar%2Fpython--dotenv%404fbc6ff0-050607?style=flat&labelColor=16181B)](https://github.com/theskumar/python-dotenv/tree/4fbc6ff07215367ece731006855e732d1405992c)
[![Rewritten Tokens](https://img.shields.io/badge/rewritten_tokens-%E2%88%9248.2%25-76B900?style=flat&labelColor=050607)](#2-size--scope-breakdown)
[![Behavior Checks](https://img.shields.io/badge/behavior_checks-10%2F10_pass-76B900?style=flat&labelColor=050607)](#3-verification--benchmarks)
[![License](https://img.shields.io/badge/license-BSD--3--Clause-4C7614?style=flat&labelColor=050607)](LICENSE)
[![Verification Demo](https://img.shields.io/badge/demo-verification_report-76B900?style=flat&labelColor=050607)](https://nvlabs.github.io/nanolize/results/python-dotenv/)

A [*nanolize*](https://nvlabs.github.io/nanolize/) rewrite of [`theskumar/python-dotenv`](https://github.com/theskumar/python-dotenv/tree/4fbc6ff07215367ece731006855e732d1405992c) at commit `4fbc6ff0` — **48.2% fewer tokens** (`10,933 → 5,668`), keeping all **7 / 7 capabilities** and passing all **10 / 10 frozen behavior checks** (`291` test cases) and **4 / 4 installation checks**.

> The original upstream README is preserved in [`README.md`](README.md). To inspect the exact rewrite diff against the upstream snapshot, run `git diff 06768e8b 02092c16` (the upstream snapshot and the rewrite, the first two commits of this repository).

---

## 1. Nanolization Summary

| Field | Value |
|---|---|
| **Upstream Repository** | [`theskumar/python-dotenv`](https://github.com/theskumar/python-dotenv) |
| **Base Commit** | [`4fbc6ff07215367ece731006855e732d1405992c`](https://github.com/theskumar/python-dotenv/tree/4fbc6ff07215367ece731006855e732d1405992c) (`4fbc6ff0`) |
| **License** | BSD 3-Clause License ([`LICENSE`](LICENSE)) |
| **Domain / Language** | `.env` configuration loader & CLI · Python (`>=3.10`) |
| **Scope** | `all` — **7 / 7** capabilities retained & verified (`0` dropped) |
| **Rewritten Code Size** | `10,933 → 5,668` tokens (**−48.2%**, 51.84% retained; source `5,075`, config `593`) · `1,180 → 693` lines (**−41.3%**) · `7 → 7` rewritten files |
| **Kept Verbatim** | `0` carried files (`src/dotenv/version.py` unchanged) |
| **Behavior Checks** | **10 / 10 passed** (`291` test cases; verified directly against upstream's own test suite) |
| **Installation Checks** | **4 / 4 passed** (build, install, import, `dotenv` CLI entrypoint) |
| **Performance Criteria** | Not measured (`performance=off`) |
| **Run Status** | `succeeded` (no gaps; see [Section 4](#4-verification-scope--known-gaps)) |
| **Run Cost & Wall Time** | `$21.61` · `30min` |
| **Harness & Agent** | *nanolize* (`main@e79de5dd`, v0.8.0) · Claude Fable 5.2 (`effort=high`, `scope=all`, `unattended=on`, `pair=on`, `parallel=on`, `untested=rewrite`) · `2026-12-02` |
| **Interactive Demo** | [nvlabs.github.io/nanolize/results/python-dotenv/](https://nvlabs.github.io/nanolize/results/python-dotenv/) |

---

## 2. Size & Scope Breakdown

Measured across source and configuration files (excluding tests; tiktoken `cl100k_base`):

| Category | Files (Orig → Nano) | Lines (Orig → Nano) | Tokens (Orig → Nano) | Token Change |
|---|---:|---:|---:|---:|
| **Rewritten source & config** (nano: `5,075` source, `593` config) | 7 → 7 (code) | 1,180 → 693 | 10,933 → 5,668 | **−48.2%** |
| **Unchanged code file** (`src/dotenv/version.py`) | 1 → 1 | 1 → 1 | — | 0.0% |
| **Total (source & config, excl. tests)** | — | — | 10,933 → 5,668 | **−48.2%** |

---

## 3. Verification & Benchmarks

### 3.1 Run Verification Summary

| Verification Track | Result | Notes |
|---|---|---|
| **Frozen behavior checks** | **10 / 10 pass** | `291` test cases across upstream's test suite (`0` extra designed test files needed) |
| **Installation checks** | **4 / 4 pass** | Builds, installs, imports `dotenv`, and exposes the `dotenv` CLI |
| **Performance criteria** | Not measured | `performance=off` for the 2026-12-02 benchmark batch |
| **Run cost & wall time** | `$21.61` · `30min` | End-to-end *nanolize* rewrite run (queueing not counted) |

### 3.2 Project-Page Demo Reference

- The interactive project-page demo at [nvlabs.github.io/nanolize/results/python-dotenv/](https://nvlabs.github.io/nanolize/results/python-dotenv/) evaluates the code of this repository, the `2026-12-02` `main@e79de5dd` run (`10 / 10` checks, `−48.2%` tokens), against commit `4fbc6ff0`: `6 / 6` byte-identical outputs, and `2.20×`–`3.97×` the original's speed on three read and write benchmarks.

---

## 4. Verification Scope & Known Gaps

*nanolize* reports verification outcomes and boundaries explicitly rather than claiming complete equivalence:

- **Run status**: `succeeded` (`0` recorded gaps; all `7 / 7` capabilities verified).
- **Platform-specific baseline skips**: `1` Windows-only test case in upstream was skipped on Linux on both trees.
- **No performance checks**: Run executed with `performance=off`.
- **Advisory size target**: `51.84%` retained (`−48.2%`) — just above the advisory `50%` target.

---

## 5. Quick Start

### Installation

Requires Python 3.10+.

```bash
git clone https://github.com/nanolize/python-dotenv-nano.git
cd python-dotenv-nano

python -m pip install -e .
```

### Basic Usage

```python
from io import StringIO
from dotenv import dotenv_values

cfg = dotenv_values(stream=StringIO("HOST=localhost\nPORT=8080\nURL=http://${HOST}:${PORT}\n"))
print(cfg)
```

```bash
# CLI usage (requires click extra: pip install -e ".[cli]")
dotenv --help
```

### Running Tests

```bash
python -m pytest tests
```

---

## 6. Repository Layout & Differences from Upstream

### Layout

- `src/dotenv/` — Core library (`__init__.py`, `cli.py`, `ipython.py`, `main.py`, `parser.py`, `variables.py`, `version.py`, `__main__.py`)
- `docs/` — Minimal documentation config
- `tests/` — Upstream unit test suite
- `pyproject.toml` — Packaging configuration

### Key Differences from Upstream (`4fbc6ff0`)

- **Rewritten in place**: All `7` functional modules under `src/dotenv/` were rewritten cleanly (`1,180 → 693` lines, `−41.3%`; `10,933 → 5,668` tokens, `−48.2%`) with identical public API and CLI behavior.
- **Non-functional repo files trimmed**: `.github/`, `.pre-commit-config.yaml`, `CHANGELOG.md`, `CONTRIBUTING.md`, `Makefile`, `mkdocs.yml`, `ruff.toml`, `tox.ini`, and requirements files were removed during nanolization.
- **Preserved documentation**: Upstream [`README.md`](README.md) is kept at the repository root with a top notice linking here, and [`LICENSE`](LICENSE) is preserved verbatim.
- **Inspecting exact changes**: Commit 1 (`06768e8b`) is the unmodified upstream snapshot at `4fbc6ff0`; Commit 2 (`02092c16`) applies the nanolized rewrite and documentation. Later commits change this document only.

---

## 7. About *nanolize*, License & Citation

[*nanolize*](https://nvlabs.github.io/nanolize/) rewrites a repository from scratch into a nano one — cutting code tokens while preserving selected behaviors under frozen verification.

- **Project Page**: [nvlabs.github.io/nanolize/](https://nvlabs.github.io/nanolize/)
- **Documentation**: [ggeeyyi.github.io/nanolize-docs/](https://ggeeyyi.github.io/nanolize-docs/)
- **Organization**: [github.com/nanolize](https://github.com/nanolize)

### License & Attribution

This repository is a derivative work of [python-dotenv](https://github.com/theskumar/python-dotenv) and remains licensed under the **BSD 3-Clause License** (see [`LICENSE`](LICENSE)). All original copyrights belong to Saurabh Kumar and python-dotenv contributors.

### Citation

```bibtex
@misc{python_dotenv,
  title        = {python-dotenv: Reads key-value pairs from a .env file and sets them as environment variables},
  author       = {Saurabh Kumar and contributors},
  howpublished = {\url{https://github.com/theskumar/python-dotenv}},
  year         = {2014}
}

@techreport{nanolize2026,
  title  = {nanolize Code with Agents},
  author = {{nanolize Contributors}},
  year   = {2026}
}
```
