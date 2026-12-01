FROM node:22-slim
WORKDIR /app

COPY package.json ./
RUN --mount=type=cache,id=t14211-npm,target=/root/.npm npm install --no-audit --no-fund

COPY . .

ARG RUN_ID
ARG PREWARM=0
RUN --mount=type=cache,id=t14211-next,target=/app/.next/cache,sharing=locked \
    echo "export const RUN_ID = '${RUN_ID}'" > app/run-id.js && \
    echo "[REPRO] run=${RUN_ID} prewarm=${PREWARM} cpus=$(nproc) turbopack_cache=$(du -sh .next/cache 2>/dev/null | cut -f1) files=$(find .next/cache -type f 2>/dev/null | wc -l)" && \
    if [ "${PREWARM}" = "1" ]; then \
      s=$(date +%s%N); \
      find .next/cache -type f -print0 | xargs -0 -r -P 32 cat > /dev/null; \
      echo "[REPRO] prewarm took $(( ($(date +%s%N) - s) / 1000000 ))ms"; \
    fi && \
    s=$(date +%s%N); \
    npx next build --turbopack && \
    echo "[REPRO] next build took $(( ($(date +%s%N) - s) / 1000000 ))ms"
