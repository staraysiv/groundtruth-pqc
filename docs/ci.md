# Using groundtruth-pqc in CI/CD

The gate scores a scanner's output against the answer key and fails the build when the scanner isn't good enough,
or has got worse. Use it to:

- **pick or accept a scanner**: it must reach a recall, precision or F1 you set, per language and per category;
- **upgrade a scanner safely**: compare a new version, new rules or a new configuration with the last accepted run;
- **build a scanner**: run the gate on every pull request so a change can't lose crypto it used to find.

It reads CycloneDX CBOM, SARIF or groundtruth's own result JSON, needs only Python 3.9+ (no packages), and runs
offline. Pass several files to merge them (say, one scan per language).

## The command

```bash
python3 -m scoring.gate scan.cdx.json --min-recall 40% --max-false-alarms 5
```

| Option | Fails the build when |
|---|---|
| `--min-precision PCT`, `--min-recall PCT`, `--min-f1 PCT` | any language is below it |
| `--min-recall-for CATEGORY=PCT` (repeatable) | recall for `direct`, `alias`, `wrapper` or `runtime-config` is below it |
| `--max-false-alarms N` | any language has more false alarms |
| `--require-valid-cbom` | a CBOM breaks the CycloneDX 1.6 schema (needs jsonschema: `pip install --require-hashes -r ci/requirements-cbom.txt`) |
| `--baseline FILE` | the scanner misses an asset it found before, reports a new false alarm, or loses more than `--max-drop` (default 0%) of precision, recall or F1. `--allow-new-misses` and `--allow-new-false-alarms` turn off the first two. |

`--write-baseline FILE` saves the run as the next baseline. Commit it: the diff in a pull request then shows what a
scanner change gained or lost. A baseline records the answer key's fingerprint; if the corpus or labels changed since,
the gate warns and compares only the assets in both.

Reports: `--junit FILE` (one test per check, for the CI's test view), `--json FILE` (everything, with the lists of
assets found, missed, lost and newly found), and `--summary FILE` (Markdown; written to `$GITHUB_STEP_SUMMARY`
automatically on GitHub).

Exit status: **0** passed, **1** a check failed, **2** the input or the options are unusable (a broken file,
no findings inside the corpus, a bad threshold). A run with no options only scores.

The scanner must scan `corpus/` (or `corpus/<lang>/`) so the paths it reports name the case folders. Absolute,
relative, `file://` and Windows paths all work.

## A history of your scanner's runs

`--history FILE` adds each run to a file, one JSON line per run: the time, the commit under test, the branch, a link
to the CI run, the scanner's name (`--name`) and version (`--scanner-version`), and per language the score and every
asset found, missed and falsely reported. The commit, branch and link come from the CI's own variables (GitHub
Actions, GitLab, Azure DevOps, Jenkins, Buildkite, CircleCI), or from `git` when run by hand.

```bash
python3 -m scoring.gate scan.cdx.json --history ci/gate-history.jsonl --name "Acme scanner" --scanner-version "$(acme --version)"
python3 -m app --gate-history ci/gate-history.jsonl
```

The app's *Score history* then lists your scanner above the benchmark's, with its F1 at every run and why each move
happened: a new scanner version, a new answer key, your commit, or a re-run of the same commit. Each lists the assets
it stopped or started finding, linked to the case, and each commit links to its CI run. `--gate-history` can be given
more than once (one file per scanner or per branch), and the app reads the files again on every visit, so a newer
copy shows without a restart.

The file only grows, so it must outlive the CI job. Commit it from builds of the main branch, or keep it in your
artifact store and restore it before the gate runs. In the action, set `history`, `name` and `scanner-version`.

## Your own cases (overlay)

The public cases show how a scanner does on code anyone can read. To also hold it to your organisation's own code
patterns (an in-house crypto wrapper, a config format, a framework), keep those cases in an overlay: a folder,
typically a private repository, laid out like this repository:

```
my-cases/
  corpus/python/w90_internal_signing/signing.py   # code the scanner sees
  corpus/python/w90_internal_signing/main.py
  corpus/python/n90_signing_docs/main.py          # a negative case: crypto words, no crypto
  labels/python.json                              # the answer key for them, never inside corpus/
```

`labels/<lang>.json` uses the public format (see `labels/python.json`): each case has an `id`, a `category` and its
`assets`, each with a `file`, an `anchor` (text on exactly one line) and a canonical `family`. A working example is in
[`examples/overlay`](../examples/overlay). Then scan both corpora and pass the overlay:

```bash
my-scanner groundtruth-pqc/corpus my-cases/corpus -o scan.cdx.json
python3 -m scoring.gate scan.cdx.json --overlay my-cases --min-recall-for wrapper=50%
```

Overlay cases are scored with the public ones in the same language, and every threshold and baseline check covers
them. The gate holds an overlay to the public key's rules and stops with exit 2, saying what's wrong, if one is
broken. The rules: each anchor matches exactly one line; case ids match the folders, start with the letter of the
category (`d` direct, `a` alias, `w` wrapper, `c` runtime-config, `n` negative), and don't reuse a public id (a `90`
or higher number keeps clear of them); families are canonical; negative cases have no assets; and nothing named
`label` is inside `corpus/`. Languages are the benchmark's four: python, java, go and c.

The overlay is part of the answer key's fingerprint, so a baseline written without it warns when it's added.
In the action, set `overlay: my-cases` (a path in your workspace) and scan `$GROUNDTRUTH_OVERLAY_CORPUS` too. With
the image, mount it: `docker run --rm -v "$PWD:/work" groundtruth-pqc-gate scan.cdx.json --overlay my-cases`.

## GitHub Actions

```yaml
jobs:
  crypto-scanner-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<sha>            # your repo, for the baseline file
      - uses: staraysiv/groundtruth-pqc@<sha>   # pin by commit
        with:
          scan-command: my-scanner "$GROUNDTRUTH_CORPUS" --format cyclonedx -o scan.cdx.json
          scan: scan.cdx.json
          min-f1: 50%
          min-recall-for: |
            direct=60%
            alias=30%
          baseline: ci/groundtruth-baseline.json
      - uses: actions/upload-artifact@<sha>
        if: always()
        with: { name: groundtruth-gate, path: "groundtruth-gate.*" }
```

`scan-command` runs your scanner with `$GROUNDTRUTH_CORPUS` set to the answer key's corpus; leave it out if an earlier
step wrote the scan. Every input of `action.yml` matches a gate option. Inputs reach the gate as separate arguments and
are never run as code. The action's outputs are `result` (`pass` or `fail`) and `report` (the JSON report's path).

While this repository is private, other repositories can use the action only if they belong to the same account and
*Settings → Actions → General → Access* allows it.

## GitLab CI

Build the image and push it to a registry your runners can reach:

```bash
docker build -t registry.example.com/security/groundtruth-pqc-gate:v0.23 .
docker push registry.example.com/security/groundtruth-pqc-gate:v0.23
```

Then include [`ci/gitlab/groundtruth-gate.yml`](../ci/gitlab/groundtruth-gate.yml) and extend its two jobs:
`.groundtruth-corpus` hands the corpus to your scanner job as an artifact, and `.groundtruth-gate` scores the scan
and publishes the JUnit report to the merge request. The file's header has a complete example. Set `GT_IMAGE` to the
image by digest.

## Any other CI (Jenkins, Azure DevOps, Buildkite, …)

Use the image (about 150 MB), which holds the corpus, the labels and the scorer, runs as an unprivileged user, needs
no network (`--network none` works) and is built from a digest-pinned base:

```bash
docker run --rm -v "$PWD:/work" groundtruth-pqc-gate scan.cdx.json --min-f1 50% --junit gate.xml
docker run --rm --entrypoint cp -v "$PWD:/work" groundtruth-pqc-gate -R /groundtruth/corpus /work/groundtruth-corpus
```

The second line copies the corpus out for your scanner. Or check out this repository at a pinned commit and run
`python3 -m scoring.gate` directly.

## This repository's own pipeline

| Workflow | When | What it checks |
|---|---|---|
| [CI](../.github/workflows/ci.yml) | every push and pull request | the answer key, scorer, app and gate tests; the gate on Python 3.9; the front end's typecheck, tests and build, and that the committed `app/static` matches the source; the gate run as an Action (a passing and a failing scan) and as the Docker image (offline, as its own user) |
| [Security](../.github/workflows/security.yml) | every push and pull request, and weekly | secrets anywhere in the git history (gitleaks; the test programs in `corpus/` and the code they quote in `labels/` are allowed in `.gitleaks.toml`); known vulnerabilities in the npm lockfile and the pinned Python packages (osv-scanner); unsafe workflow patterns (zizmor); CodeQL once the repository is public |
| [Release](../.github/workflows/release.yml) | a `v*` tag | CI, then the gate image on ghcr.io with an SBOM and build provenance, and a GitHub release naming the image digest; signed attestations once the repository is public |

Every action is pinned by commit and every tool by checksum; jobs start with no permissions and get only what
they need; checkouts keep no credentials; npm installs run no package scripts. [Dependabot](../.github/dependabot.yml)
proposes updates to the pins, the base image, npm and pip weekly, each at least a week old. A Dependabot pull
request for npm packages fails the `app/static` check until someone rebuilds and commits the front end; that is on
purpose, so a changed dependency is never shipped unreviewed.
