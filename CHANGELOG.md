# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Release tags match the version committed in `pyproject.toml`; the fleet-facing
`v1` tag is a moving pointer advanced by the promote workflow after green CI,
not a release of its own.

## [Unreleased]

### Changed

- Check source archive headers before uploading release artifacts. New packages
  use a version of uv_build that writes pax-compatible headers.

### Fixed

- Pin Preen 0.17.1 in shared and local CI so a Furo theme setting alone
  no longer passes the shared Sphinx configuration check.

## [1.10.0] - 2027-01-02

### Changed

- Require Python 3.14 in py-canon and new packages. Shared CI tests 3.14
  and 3.15 by default. Callers can select just one supported version.
  Existing packages running strict Preen checks must also raise their
  minimum to 3.14 to pass lint.
- Run Preen 0.17.0 in shared CI and the generated package smoke test.
  Review tracked root inputs and restore missing Furo settings. A missing
  Lychee check, or a vulnerability with no fixed release, does not fail.
  Any exclusive upper bound on `uv_build` is accepted, so a uv minor release
  no longer fails Dependabot's update.
  Projects that deliberately build docs without publishing can set
  `require_pages = false` in `[tool.preen]`.
- The template and py-canon itself build with `uv_build>=0.12.5,<0.15`.

### Added

- Register Pratfall and Call by WAV and document the tracked-file policy for local pins,
  archives and versioned drafts. Check the template's Pages and Lychee
  triggers and the Furo stylesheet in a built site.

## [1.9.1] - 2026-12-18

### Fixed

- A docs build whose home page has no Sphinx metadata entry (naamkaran's and
  fewlab's `index.rst`, for example) crashed in the home-page description
  handler: Sphinx passes `meta=None`, which `setdefault` kept. The handler now
  replaces a missing or `None` meta table.

## [1.9.0] - 2026-12-18

### Added

- A README can name its docs site's title. Wrap one line, usually the H1, in
  `<!-- py-canon:title:start -->` and `<!-- py-canon:title:end -->`, the
  marker style gojiplus/adjacent uses; the docs home page's `<title>` is that
  line in plain text. Without the markers the title stays `name: summary`,
  which runs past the ~60 characters a search result shows when the summary
  is long. A missing, repeated or reversed marker, or a marked section that
  is not one non-blank line, fails the docs build.

## [1.8.0] - 2026-12-18

### Added

- Fleet docs sites can be found by search engines. Each page gets a meta
  description and Open Graph tags (`sphinxext-opengraph`); the home page is
  described by pyproject's `description` rather than its README badges' alt
  text. A repo whose `[project.urls]` names a Documentation URL also gets a
  `sitemap.xml` (`sphinx-sitemap`) and canonical page addresses.
- The home page's title is `name: description`, not the bare package name.
- New packages start with Issues and Changelog links, a Development Status
  classifier, keywords and a Topic classifier, so PyPI shows the links and
  search has terms to rank on. The template asks for at least 3 keywords
  (required, no default) and a `Topic ::` classifier (default
  `Topic :: Scientific/Engineering`), so a generated repo passes
  `discoverability` from its first commit.

### Changed

- Fleet CI runs preen 0.14.0, which adds `discoverability`: `ci / lint`
  fails a package with no description, fewer than 3 keywords, no Topic
  classifier, no Issues link, or no Documentation link while it has a `docs/`
  directory. On main, 67 of 68 FLEET repos pass it; recite/anekanta has
  no Issues link.
- Fleet CI runs preen 0.13.0. `python-floor` now fails `ci / lint` for any
  repo below `>=3.13` (it was opt-in, and no repo had opted in), and
  `workflows` fails a `ci.yml` caller without a `workflow_dispatch` trigger,
  which the auto-merge sweep needs to run CI after it merges.
- The reusable CI's lint job fails when a public caller is not listed in
  `FLEET`. Ten repos (queue-shift, batchlane, sortition, anekanta and others)
  ran canon CI unlisted, outside fleet health and propagation, and several
  kept Python floors below the standard unnoticed. They are now listed.
- Fleet CI runs preen 0.12.0 (was 0.11.0). Links answering HTTP 502, 503 or
  504 are reported as informational instead of failing `--strict`; transient
  GitHub 503s had been failing `ci / lint` on unrelated PRs. preen's
  `codespell` and `pydoclint` now run the copies installed with it.
- Dependabot (template and py-canon's own): `versioning-strategy:
  increase-if-necessary`, so weekly updates move `uv.lock` and leave declared
  floors alone unless a new release falls outside them. The default had
  raised runtime floors to the newest release (finite-sample/simcheck#42,
  gojiplus/sortition#35), breaking the lower-bounds job downstream.

## [1.7.0] - 2026-11-26

### Changed

- The reusable CI runs the lower-bounds job by default. Callers can opt out
  with `run-lower-bounds: false`. A failing test at the declared runtime
  minimums fails the CI gate.

### Fixed

- The fleet sweep preserves references from one extra to other extras of the
  same project. It previously added a registry version to some of those
  references, which conflicted with installing the checkout.
- Activate the minimum-version environment before pytest so tests that call an
  installed command find the same tools as tests that import a Python module.

## [1.6.1] - 2026-11-25

### Fixed

- The lower-bounds job builds a fresh environment instead of reinstalling
  minimums into the lock: runtime dependencies at their minimums, dev and test
  groups unpinned so the resolver picks compatible tool versions, the package
  with every extra, then `uv pip check` and the tests. On the first fleet run,
  mixing minimums into the lock failed 28 of 44 PRs, some for a test tool's
  needs (copier wanted platformdirs>=4.3.6) rather than the package's.
  `py-canon-minimums --environment` writes the file.
- Dependency groups now use the resolver shipped in packaging 26.1, including
  normalized group names and nested includes. Conditional pytest requirements
  still install a test runner. uv reads each active group's source overrides
  from the project, including Git and local dependencies.
- `tools/fleet_dependency_floors.py` keeps requirements for other targets
  intact and resolves the runtime set at its lowest
  (`uv pip compile --resolution lowest-direct`, Linux wheels only) and raises
  any minimum another dependency needs higher; rerunning replaces an open PR's
  branch instead of failing on it.

## [1.6.0] - 2026-11-25

### Added

- A `lower-bounds` job in the reusable CI, opt-in with
  `run-lower-bounds: true`: the locked environment, then every runtime
  dependency and extra reinstalled at its declared minimum, then the suite.
  Test tooling stays at its locked versions, since a dev group's minimums are
  not a promise to users. Declared floors that cannot even install (stable-cart's
  `numpy>=1.23.0`, fewlab's `pandas>=1.5` on Python 3.13) then fail CI instead
  of users; 35 of 44 fleet packages had one. It becomes the default once the
  fleet's floors are true. projpred 3.0.0 added the same check for its R floor.
- `py_canon.lower_bounds` (CLI `py-canon-minimums`): the exact pins the
  lower-bounds job installs. One pin per distribution at the highest lower
  bound across base and extras, extras kept, markers evaluated per extra, and
  skipped where no exact minimum can be read (`>`, `==4.*`, URLs, a minimum
  its own specifier excludes). The job runs `uv pip check` afterwards, so a
  minimum below what another installed package needs fails instead of passing.
  py-canon now depends on `packaging`.
- `tools/fleet_dependency_floors.py`: raises each runtime minimum to the oldest
  release with a wheel for the package's floor Python, and opens a PR per repo
  that switches the lower-bounds job on, so CI tests the new minimums.
- ruff's `NPY` rules in the template: no legacy global NumPy random state, in
  tests too.

### Changed

- py-canon itself requires Python 3.13, now that every fleet repo does.
- `tools/fleet_python_floor.py` also moves `uv python install X` and YAML flow
  lists of versions, and drops every matrix version below the new floor, not
  only the old floor: the patterns that left uijudge-bench, rmcp, devclean and
  softverse red in the 3.13 sweep.

## [1.5.0] - 2026-11-21

### Changed

- The Python floor is 3.13: STANDARD.md, the template's `requires-python`
  and ruff `target-version`, and the reusable CI's default matrix (now 3.13
  and 3.14). preen runs under 3.13 in the lint job. Every fleet package
  already passed on 3.14. py-canon's own floor stays at 3.12 until the fleet
  has moved, so repos still at 3.12 keep resolving it.
- `tools/fleet_python_floor.py` moves 3.12 to 3.13, and maps the old floor to
  the new one in an explicit CI matrix instead of dropping it, so the matrix
  keeps testing the floor.

## [1.4.0] - 2026-11-21

### Added

- Two test-integrity rules in the standard: a deleted test is named in a
  `Removed-test:` commit trailer, and a skip never sits in a broad `except`.
  preen 0.11.0, now pinned, enforces them with its `removed-tests` and
  `skip-on-error` checks. The lint job now checks out
  full history (`fetch-depth: 0`), which `removed-tests` needs to find the
  merge base and the branch's trailers.

- Link checking in two halves, both lychee. The template's pre-commit config
  gains lychee's hook, offline, for links within the repo, and
  `reusable-ci.yml`'s lint job runs that same hook; a repo whose config lacks
  it gets a notice, not a failure. A new `link-check.yml` checks web links
  weekly through the shared workflow in gojiplus/.github. A repo's exclusions
  go in `lychee.toml`, which lychee reads by itself. zizmor allows
  `gojiplus/.github` at a moving tag, as it does py-canon.
  The hook is pinned to the upstream commit that makes it work from a linked
  git worktree (lycheeverse/lychee#2292) until a lychee release carries it.

### Changed

- `reusable-ci.yml` pins preen 0.10.0, whose `links` check reads exclusions
  from `lychee.toml` and fails a repo that still sets `[tool.preen]
  link_ignore`. Every fleet repo that set it has moved.

- py-canon's own link exclusions moved from `[tool.preen] link_ignore` to
  `lychee.toml`.

- The Dependabot sweep finds PRs whose only failures predate a green default
  branch: every failing check finished before the base's head commit existed,
  and that commit's CI passed. Dependabot rebases only on conflict, so these
  sat red indefinitely: on 2026-11-14, 16 of 34 open fleet PRs failed nothing
  but a vulnerability audit their bases had already fixed. The sweep labels
  them `needs-rebase` and warns. Dependabot refuses commands from
  github-actions[bot], so it posts `@dependabot rebase` only when the caller
  passes a `DEPENDABOT_REBASE_TOKEN` belonging to a user with push access.
- The sweep dispatches `ci.yml` whenever the default branch's head has no CI
  run, not only after merges it made itself. Auto-merges GitHub performs for
  the classify job run as github-actions[bot] and trigger nothing; untested
  heads also left the stale-failure check above without evidence. The branch
  now comes from the API rather than the event payload.
- US English is a critical requirement: a misspelling in any checked file
  fails `preen check --strict` and blocks `preen release`. `reusable-ci.yml`
  pins preen 0.9.0, which enforces it; 0.8.0 let misspellings in TOML, YAML,
  config and shell files through, and passed misspelled file names.

### Removed

- `reusable-release`'s `publish` job and its `publish-pypi` / `testpypi`
  inputs. PyPI trusted publishing cannot work from a reusable workflow, so no
  caller used it (checked across all 56 fleet `release.yml` files), but its
  `id-token: write` forced every caller to grant that permission to the
  reusable workflow. The template's `release` job no longer grants it; the
  caller's own `publish` job keeps it.

### Changed

- Reusable CI runs preen 0.8.0. Its `duplicate-code` check runs jscpd instead
  of pylint's similarity checker, so it also catches copies within one module
  and copies with consistently renamed names; mark a deliberate copy with
  `# jscpd:ignore-start`/`# jscpd:ignore-end`, since
  `# pylint: disable=duplicate-code` no longer applies. Its `audit` check also
  scans optional-dependency extras. Through 0.7.2, `deptree` no longer counts
  imports inside functions or under `if TYPE_CHECKING:` as circular-import
  edges.
- Jobs outside the test matrix (lint, wheel, docs build, release test and
  build) request the lowest minor version `requires-python` allows, intersected
  with dependency groups' own `requires-python` (for example
  `==3.13.*,>=3.13`). They used the runner's Python (3.12) when it qualified and
  otherwise the newest release uv could download: in-rolls/indicate (`>=3.13`)
  got Python 3.15, for which torch has no wheels, and every one of those jobs
  failed. A repo's `.python-version` or a caller's `UV_PYTHON` takes precedence.
- Reusable CI runs Preen 0.7.0, which adds two gates: `duplicate-code`
  (pylint's similarity checker, failing on 12+ lines copied between package
  modules) and US English in `codespell`. STANDARD.md describes both and no
  longer calls ruff the only linter. Before the bump, all 47 FLEET repositories
  were checked under 0.6.2 and 0.7.0: the only one that newly fails is
  themains/piedomains, on duplicate code.
- Docs carry content, not just configuration. The template's home page
  includes the README (after a `<!-- SPHINX-START -->` marker), the API page is
  an autosummary reference with one page per public object from `__all__`, and
  a changelog page includes `CHANGELOG.md`. `configure()` ships short-title
  autosummary templates. STANDARD.md now says what a docs site must contain,
  including a tested user guide for packages with more than one workflow.

### Fixed

- On a push, the lint job gives preen the pre-push SHA as the base, so
  `removed-tests` compares the push with what it replaced rather than with
  itself.
- The lock-regression job skips its comparison when the repo has no
  `uv.lock`, instead of failing on the missing base file.
- Added opt-in coverage before pytest plugin loading, with regression tests for
  import-time measurement, untouched modules, and test/coverage failures.

- Pinned Preen in reusable CI (0.6.2 at first; 0.7.0 under Changed) so a
  newly published conformance rule
  cannot change every caller's required checks without a reviewed py-canon
  update, and authenticated its GitHub link checks to avoid anonymous
  throttling failures.
- Dependabot recovery reports failed and missing checks and merge conflicts
  even when auto-merge is already enabled. Each sweep writes a linked summary;
  authentication and unexpected API failures fail the job.
- Retired the separate Dependabot backfill script; dispatch the shared recovery
  workflow to process existing PRs using the same policy as scheduled runs.
- Major-tag promotion now requires a successful default-branch CI run for the
  target commit; missing, pending, failed, or unavailable evidence blocks it.
- Reconcile changelog and template-propagation rules with the shipped template
  and preen behavior. Define authority, assessment scope, revision provenance,
  and coordinated requirement changes.

### Added

- A `lock-regression` job in the reusable CI fails a pull request whose
  `uv.lock` pins any package below the version on the base branch, naming each
  one. A feature branch merged with a stale lock silently downgrades everything
  Dependabot bumped since the branch was cut, and Dependabot then re-raises
  every one of those bumps: appeler/pranaam#48 took twelve packages back two
  weeks and produced seven duplicate PRs. Label a PR `lock-downgrade-ok` when
  the downgrade is deliberate. The job is part of `gate`, so no ruleset change
  is needed.
- The Dependabot template tracks transitive dependencies too
  (`allow: dependency-type: all`). The default only follows what
  pyproject.toml names, so lock-only pins sat untouched until something
  upstream complained: gojiplus/reporoulette carried grpcio 1.76 for eleven
  months until google-auth 2.57 began warning at import that 1.83 is the
  floor, which with warnings-as-errors failed every test module at
  collection. `tools/fleet_dependabot_allow.py` inserts the block into each
  fleet repo's existing config without overwriting per-repo groups.
- `tools/fleet_align_rulesets.py` brings every fleet repo's default-branch
  ruleset and merge settings to the shape STANDARD.md describes: admin bypass
  on the ruleset, auto-merge and delete-branch-on-merge on, and the standard
  ruleset created where a canon-CI repo had none. A survey on 2026-09-08 found
  21 of 47 repos drifted, mostly the August finite-sample adoptions, which is
  why the Dependabot sweep had to merge outright there instead of arming, and
  why a fleet file push was refused on 17 of them. Required checks are left to
  `set-required-checks.sh`.
- `tools/fleet_python_floor.py` raises a fleet repo's `requires-python` to
  the 3.12 floor STANDARD.md declares, editing every place the old floor is
  pinned (ruff target, classifier, pyright, CI matrix), relocking, and opening
  an auto-merging PR so CI decides. 24 of 47 repos still said `>=3.11` on
  2026-09-08; gojiplus/gringotts's lower-bounds job could not resolve
  py-canon 1.3.0 (itself `>=3.12`) under that floor.
- Reusable CI callers can set `test-timeout-minutes` and
  `wheel-timeout-minutes` when a complete test suite legitimately exceeds the
  default 30- and 20-minute job budgets. The defaults remain unchanged.

## [1.3.0] - 2026-08-26

### Fixed

- The pydoclint step reads `[tool.uv.build-backend] module-name` before
  guessing the package directory from the distribution name.
  finite-sample/optimal-classification-cutoffs ships `optimal_cutoffs/`, so the
  guess looked for `optimal_classification_cutoffs/`, found nothing, and
  hard-errored — the adoption had to pass `run-pydoclint: false` on a package
  that is clean under pydoclint 0.9.1, so a conforming repo silently lost the
  check. `module-root` is honored too.

### Fixed

- pre-commit runs the project's own ruff instead of a separately pinned rev.
  The dev group's ruff floats and CI resolves it from `uv.lock`, so an exact
  `rev:` was a second version drifting against it — and not harmlessly: ruff
  0.16 formats Python inside Markdown and 0.15 does not, so
  `pre-commit run --all-files` passed while `ruff format --check` failed in CI
  on the same README, across five repos. The hooks are `local` now, running
  `uv run ruff`, so there is one version to reason about. The format hook also
  covers Markdown, which is where the two disagreed.

- The auto-merge sweep dispatches CI on the branch it merged into. A push made
  with `GITHUB_TOKEN` does not trigger workflows, so an auto-merged Dependabot
  PR left the default branch at a commit no CI run ever covered — on
  gojiplus/rowvoi, HEAD had zero runs for its SHA while the passing run
  belonged to a since-deleted PR branch. `fleet_triage` reads default-branch
  runs, so it reported on an older commit than HEAD and could clear or flag the
  wrong thing. The CI shim gains a `workflow_dispatch` trigger to receive it;
  a repo that has not picked that up yet gets a warning rather than a failed
  sweep.

- `fleet_triage` quotes a step's output rather than its script. GitHub echoes a
  `run:` block before executing it, so the echoed `echo "::error::pydoclint
  found no package to check"` in `reusable-ci.yml` matched the error patterns
  and became the excerpt — filed against finite-sample/onlinerake and
  gojiplus/statqa when pydoclint had **passed** on both. Their real failures
  were a 404 README badge and three conformance findings. preen's own
  `[warning] check: ...` lines now reach the excerpt too; without them a failed
  conformance step quoted the exit status and nothing else.

- `check-yield-types = false` joins `check-return-types = false` in the
  pydoclint config. The standard's position is that the signature carries the
  type and the docstring should not repeat it — which it applied to `Returns:`
  and not to `Yields:`, so a generator annotated `Iterator[str]` was still
  required to say `str:` again in its prose. Same principle, and now the same
  answer.

### Added

- The template and py-canon's own `pyproject.toml` configure pytest strictly
  (sp-repo-review PP301-PP309): `minversion`, `log_level`, `xfail_strict`,
  `filterwarnings = ["error"]`, and `-ra`, `--strict-config`,
  `--strict-markers` in `addopts`, alongside the `testpaths` that was already
  there. Each of these decides whether a run *fails* rather than how it reads —
  without `filterwarnings` a dependency's DeprecationWarning stays invisible
  until the release that removes the API, and without `--strict-markers` a typo
  in a marker name silently selects nothing. `preen fix pytest-config` writes
  them into an existing repo.

- `CITATION.cff` carries a `version`, in the template and in py-canon's own
  file. Without it a citation names the software but not the release, and
  nothing could go stale — but nothing could be checked either. `preen release`
  offers the bump alongside the changelog rename, and preen's `citation` check
  reports drift against `project.version`.

### Fixed

- `scientific-python.org` joins `[tool.preen] link_ignore`. The three URLs
  `docs/gap-analysis.md` cites all answer 200 from a workstation, but from
  GitHub Actions egress the request hangs until lychee gives up — and which of
  them fails varies run to run, so every pull request in the repo was blocked
  by a link that is not broken.

- The wheel job tolerates a repo with no `test` dependency group. Its
  `uv pip install dist/*.whl --group test` was the one place left that assumed
  the group exists — the two `uv sync` steps have guarded it since 1.1.0 — so
  `error: The dependency group 'test' was not found` turned an unrelated
  packaging job red on every repo that had not split one out. Where there is no
  group but there is a `tests/` directory, pytest is installed directly, since
  the step goes on to run it inside that clean environment.

## [1.2.0] - 2026-08-19

### Changed

- The Python floor moves to **3.12**: `requires-python = ">=3.12"` in the
  standard and the template, ruff `target-version = "py312"`, and
  `reusable-ci.yml`'s default matrix becomes `["3.12", "3.14"]`. Twenty-five
  fleet repos already declared 3.12 or higher and had to override
  `python-versions` by hand because the default's 3.11 leg could not resolve
  against their floor; that workaround is no longer needed.

## [1.1.1] - 2026-08-19

### Fixed

- The lint job runs `preen check --strict --skip tests`. Preen's `tests` check
  re-ran the whole pytest suite inside a job budgeted for linting, duplicating
  work the test matrix already does with coverage — and canceling the lint job
  at its 15-minute timeout on repos with slow suites.

## [1.1.0] - 2026-08-19

### Changed

- `reusable-ci.yml` runs `preen check --strict` in the lint job by default
  (`run-preen` now defaults to true), and the template's ci.yml shim sets it
  explicitly. The Conformance section of STANDARD.md is now true by
  construction: every fleet repo passed the check before the flip.
- `FLEET` extended from 26 to 47 entries — every published PyPI package across
  the six orgs, ownership-verified by project URL or author email rather than
  name existence.
- Added the Naming standard (domain-meaningful names, one term per concept,
  boolean predicates) and the schema-versioned JSON rule for small ordered
  model metadata.

### Fixed

- Repository-bound projects still build their wheel and validate its metadata;
  `run-wheel: false` now skips only clean-environment installation and tests.

## [1.0.1] - 2026-08-17

### Added

- Fleet inventory (`docs/fleet-inventory.md`) and a comparison of this standard
  against sp-repo-review, SPEC 0 and OpenSSF Scorecard (`docs/gap-analysis.md`),
  both written before migrating repos rather than after.
- `fleet-health.yml`, a daily scan of every repo in `FLEET` that maintains a
  single issue listing repos with failing default-branch CI.
- Reusable Dependabot auto-merge, distributed by reference rather than copied
  into each repo.
- Operator tooling under `tools/`: fleet-wide file push, required-check
  repair, docs-concurrency repair, Dependabot backfill.
- A `gate` job in `reusable-ci.yml` giving rulesets one stable required
  context, so the test matrix can change without orphaning a required check.

### Changed

- Raised the `uv_build` floor to 0.12.5 and its compatibility ceiling to the
  next minor release in both py-canon and generated projects.
- Replaced Hatchling and tag-derived versions with native `uv_build` and
  versions managed by `uv version`; release builds now reject mismatched tags.
- Standardized on `release.yml` for PyPI trusted publishing instead of keeping
  legacy workflow filenames.
- `v1` is advanced only by the promote workflow after CI passes, never by hand.
- The release workflow publishes from the caller's `release.yml`, because PyPI
  trusted publishing cannot bind its OIDC claims to a reusable workflow.
- Expanded the ruff rule set and dropped the rules that conflict with
  `ruff format`.
- Auto-merge asks GitHub to merge rather than trusting `mergeStateStatus`, and
  never arms a PR where no check is required.
- License metadata moved to the PEP 639 form (`license = "MIT"` plus
  `license-files`), in this repo and in the template.

### Fixed

- A release no longer fails when the same version is published twice.
- Wheel tests keep the built wheel installed, install only the declared test
  dependencies, verify its import outside the checkout, and keep checkout
  source paths behind the installed artifact while running tests.
- CI and release tests install `dev` plus `test` when declared, ignore configured
  default groups, and avoid mutually exclusive operational environments.
- Repository-bound projects can explicitly disable wheel validation without
  weakening the default for distributable packages.
- Windows runners work: the test job pins bash.
- zizmor policy covers reusable-workflow subpath refs.

## [1.0.0] - 2026-07-22

### Added

- Initial release: the standard (`STANDARD.md`), reusable CI, docs and release
  workflows, the copier template, and shared Sphinx configuration
  (`py_canon.sphinx`).

[Unreleased]: https://github.com/gojiplus/py-canon/commits/main/
[1.10.0]: https://github.com/gojiplus/py-canon/pull/174
[1.0.1]: https://github.com/gojiplus/py-canon/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/gojiplus/py-canon/releases/tag/v1.0.0
