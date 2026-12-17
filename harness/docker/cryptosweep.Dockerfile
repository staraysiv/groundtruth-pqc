# cryptosweep, built from the vetted checkout in vendor/cryptosweep (MIT).
# The build needs network to fetch npm packages pinned by pnpm-lock.yaml;
# scans always run with --network none and the corpus mounted read-only.
FROM node:22-bookworm-slim
RUN corepack enable
WORKDIR /opt/cryptosweep
COPY vendor/cryptosweep/ ./
RUN pnpm install --frozen-lockfile && pnpm build && node dist/cli.js version
USER node
ENTRYPOINT ["node", "/opt/cryptosweep/dist/cli.js"]
