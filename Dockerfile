# groundtruth-pqc gate: the answer key (corpus, labels) and the scorer, for CI jobs that don't check out this repo.
#   docker build -t groundtruth-pqc-gate .
#   docker run --rm --network none -v "$PWD:/work" groundtruth-pqc-gate scan.cdx.json --min-f1 50%
#   docker run --rm --entrypoint cp -v "$PWD:/work" groundtruth-pqc-gate -R /groundtruth/corpus /work/groundtruth-corpus
# Base pinned by digest (python:3.12-slim); jsonschema pinned by hash. Runs as an unprivileged user.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY ci/requirements-cbom.txt /tmp/requirements-cbom.txt
RUN python3 -m pip install --require-hashes --only-binary=:all: -r /tmp/requirements-cbom.txt && rm /tmp/requirements-cbom.txt

WORKDIR /groundtruth
COPY LICENSE ./
COPY corpus ./corpus
COPY labels ./labels
COPY scoring ./scoring
RUN printf '#!/bin/sh\nexec python3 /groundtruth/scoring/gate.py "$@"\n' > /usr/local/bin/groundtruth-gate \
 && chmod 755 /usr/local/bin/groundtruth-gate \
 && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin gate
USER 10001
WORKDIR /work

LABEL org.opencontainers.image.title="groundtruth-pqc gate" \
      org.opencontainers.image.description="Score a crypto-discovery or CBOM scanner against the groundtruth-pqc answer key" \
      org.opencontainers.image.authors="Siva Chandra AV" \
      org.opencontainers.image.licenses="Apache-2.0"
ENTRYPOINT ["groundtruth-gate"]
