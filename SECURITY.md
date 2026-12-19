# Security policy

## Reporting a vulnerability

Report it privately: open the [Security tab](https://github.com/staraysiv/groundtruth-pqc/security) and choose **Report a vulnerability**. Please don't open a public issue for it. You'll get a reply within 7 days, and a fix or a decision within 30.

## What counts

- The scorer and the CI gate (`harness/`, `ci/`, the `ghcr.io/staraysiv/groundtruth-pqc-gate` image and the GitHub Action): for example, a crafted CBOM or SARIF file that runs code, reads files outside the run, or changes another scanner's result.
- The local app (`python3 -m app`): for example, a way for another web page to read or change its data, or a file dropped on its Score page that does more than get scored.
- The release workflow and its signed images.

## What doesn't

- **Weak or broken crypto in `corpus/`.** The test programs are meant to contain it; that is what the scanners are scored on. A label you think is wrong is an ordinary [issue](https://github.com/staraysiv/groundtruth-pqc/issues).
- **`cryptoscan.py scan_tls` accepting old TLS versions.** It connects to report what an endpoint still allows, so it has to.
- Flaws in the scanners being scored. Report those to each scanner's own project.

## Supported versions

Only the latest release. Pin the gate image by the digest in its release notes.
