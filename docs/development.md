# Development

Setting up, commit and branch conventions, continuous integration.

Part of the [Granulaire](../README.md) documentation.

## Development

```bash
pip install -e ".[dev]"
pytest            # test suite
ruff check .      # lint
ruff format .     # format
```

### Commits and versions

- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/)
  (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `build:`, `chore:`).
- Versions follow [Semantic Versioning](https://semver.org/). The version
  lives in one place, `pyproject.toml`; `granulaire.__version__` reads it from
  the installed package metadata.
- Pre-releases use PEP 440 suffixes (`1.1.0b1` for a beta, tag `v1.1.0b1`).

### Branches (GitHub Flow)

The repository follows [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow):

1. `main` is the only long-lived branch and is always releasable. Nobody
   pushes to it directly.
2. Every change starts on a short-lived branch from `main`, named after its
   type: `feat/<name>`, `fix/<name>`, `docs/<name>`, `ci/<name>`, …
3. Push the branch and open a pull request into `main`; CI runs on it.
4. Merge when CI is green, then delete the branch.

Releases are made by the nightly release train, not by hand
([releases.md](https://github.com/drscaon/primvaria/blob/main/docs/releases.md) in the
primvaria repository). Every pull request adds its line under *Unreleased* in
`CHANGELOG.md`, under Added, Changed, Removed, Deprecated, Fixed, Security or
Documentation: the headings decide the next version. What breaks a promise of
[1.0](https://github.com/drscaon/primvaria/blob/main/docs/stability.md) goes under
*Changed values* (the drawn or measured values of an existing preset and seed) or
*Removed*, and waits for a new major version, which a person releases. Each night after a
working day (Monday to Friday), `nightly.yml` makes a new minor beta (Added, Changed or
Deprecated entries, at least 7 days after the last minor), raises the last number (only
fixes or documentation, at least 1 day after the last release), makes a beta stable after
7 quiet days, or publishes a development build on the rolling `nightly` GitHub release. It
does nothing when main has no new commit and no beta is due. A release runs the full
checks first, then opens a pull request "Release X.Y.Z" that GitHub merges once its checks
pass; `tag-release.yml` tags it and `release.yml` publishes it, then tells primvaria,
which tests itself with the new version before requiring it.

A versioned `pre-push` hook refuses direct pushes to `main`. Enable it once per
clone with `git config core.hooksPath .githooks` (emergency override:
`ALLOW_MAIN_PUSH=1 git push`).

On a private repository, GitHub enforces branch protection rules only with
GitHub Pro (or on a public repository). With either, add a rule on `main`:
require a pull request and the CI checks to pass, block force pushes and
deletion.

### Reproducibility references

`tests/test_golden.py` (shared, byte for byte, by the four generators of the
suite) runs each case of `tests/golden/cases.json` through the command line
and compares every pack table it writes (`instances.csv`: the drawn and the
measured values) with the reference stored in `tests/golden/<case>.json`. It
runs on every Python and platform of the CI, so the same version, preset,
seed and options must give the same values on Linux, macOS and Windows.
Numbers agree to a relative 1e-7; text exactly. The generator's version is
the only column left out.

Before a release, every asset the generator can make is also drawn twice and
compared with `tests/golden/every.json`, so that no release changes the values of
one unseen. A new asset goes in the list `every` of `cases.json`.

A failure means the values changed. When the change is wanted, regenerate the
references and say so in the changelog, under *Changed values*:

```bash
PRIMVARIA_GOLDEN_UPDATE=1 pytest tests/test_golden.py
```

### Continuous integration

CI runs at two levels. On every commit (push to `main`, pull request), the fast level: the tests not marked `slow` (`pytest -m "not slow"`), on Linux and Python 3.12 only, and the engine checks on two presets, the first one and one picked from the commit's hash (`.github/ci_presets.py`; the same pair each time a commit is run, all presets over successive commits). Before a release, and with **Run workflow** on the Actions page, the full level: every test on Python 3.11 to 3.14 (Linux) and 3.12 and 3.14 (Windows; macOS too before a new major version), the oldest supported version of every package it requires, and the engine checks on every preset. `release.yml` runs the full level first and releases nothing unless it passes. A test is marked `slow` when it takes 8 s or more; run them locally with plain `pytest`.

GitHub Actions runs these workflows (`.github/workflows/`):

| Workflow | When | What |
|---|---|---|
| `ci.yml` | every push to `main` and pull request (fast level); before a release and on **Run workflow** (full level) | `ruff check` and `ruff format --check`; `pytest` on Python 3.11 to 3.14 (Linux) and 3.12 and 3.14 (Windows; macOS too before a new major version) at the full level; a command-line smoke test; **the MuJoCo and Blender pile tests, the OpenUSD validators and the Primvaria contract check on every preset**; build the wheel and sdist, `twine check`, install the wheel in a clean environment. The packages are kept as a run artifact for 14 days. |
| `release.yml` | a pushed tag `v*` (pushed by `tag-release.yml`) | runs `ci.yml` at its full level, checks the tag matches the version in `pyproject.toml`, builds, then creates the GitHub release with the packages attached and the notes taken from `CHANGELOG.md`. Versions with `a`, `b` or `rc` are marked as pre-releases. If the release already exists (created on the web page), the packages are added to it. |
| `nightly.yml` | the evenings of Monday to Friday (22:13 in Paris) and on **Run workflow** | the release train's plan; then, for a release, `ci.yml` at its full level and the pull request "Release X.Y.Z"; or a development build on the rolling `nightly` release; nothing without a new commit |
| `tag-release.yml` | a merged release pull request (a push to `main` changing `pyproject.toml`) | tags `vX.Y.Z` with `RELEASE_TOKEN`, which starts `release.yml` |
| Dependabot | monthly | pull requests to update the GitHub Actions and the Python dependencies. |

Ruff is pinned in CI so that a new ruff release cannot fail the build on
unchanged code; update the pin and run `ruff format .` together.
