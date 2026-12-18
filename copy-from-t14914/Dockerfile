# syntax=docker/dockerfile:1
FROM python:3.12-alpine AS gen-dir
ARG FILES=100000
ARG SIZE=4096
RUN python3 - <<'PY'
import os
n = int(os.environ.get('FILES', '100000'))
size = int(os.environ.get('SIZE', '4096'))
chunk = os.urandom(size)
for i in range(n):
    d = f'/build/node_modules/pkg{i // 200}/lib'
    os.makedirs(d, exist_ok=True)
    with open(f'{d}/f{i}.js', 'wb') as f:
        f.write(i.to_bytes(8, 'little') + chunk[8:])
print(f'wrote {n} files of {size} bytes')
PY

FROM python:3.12-alpine AS gen-pnpm
ARG FILES=100000
ARG SIZE=4096
ARG DEPS=20
RUN python3 - <<'PY'
import os, random
n = int(os.environ.get('FILES', '100000'))
size = int(os.environ.get('SIZE', '4096'))
deps = int(os.environ.get('DEPS', '20'))
per_pkg = 100
pkgs = max(1, n // per_pkg)
chunk = os.urandom(size)
store = '/build/node_modules/.pnpm'
random.seed(1)
for p in range(pkgs):
    lib = f'{store}/pkg{p}@1.0.0/node_modules/pkg{p}/lib'
    os.makedirs(lib, exist_ok=True)
    for i in range(per_pkg):
        with open(f'{lib}/f{i}.js', 'wb') as f:
            f.write((p * per_pkg + i).to_bytes(8, 'little') + chunk[8:])
for p in range(pkgs):
    nm = f'{store}/pkg{p}@1.0.0/node_modules'
    for d in random.sample(range(pkgs), min(deps, pkgs)):
        if d != p:
            os.symlink(f'../../pkg{d}@1.0.0/node_modules/pkg{d}', f'{nm}/pkg{d}')
    os.symlink(f'.pnpm/pkg{p}@1.0.0/node_modules/pkg{p}', f'/build/node_modules/pkg{p}')
print(f'{pkgs} packages, {pkgs * per_pkg} files, ~{pkgs * (deps + 1)} symlinks')
PY

FROM alpine:3.20 AS release-pnpm
COPY --from=gen-pnpm /build /app
RUN find /app -type f | wc -l; find /app -type l | wc -l

FROM gen-dir AS gen-tar
RUN tar -cf /build.tar -C /build . && rm -rf /build

FROM alpine:3.20 AS release-dir
COPY --from=gen-dir /build /app
RUN find /app -type f | wc -l

FROM alpine:3.20 AS release-tar
COPY --from=gen-tar /build.tar /app.tar
RUN ls -l /app.tar

FROM gen-dir AS gen-deploy
ARG BUST=0
RUN echo "bust=$BUST" && cp -a /build /deploy

FROM alpine:3.20 AS release-deploy
COPY --from=gen-deploy /deploy /app
RUN find /app -type f | wc -l

FROM gen-dir AS gen-prewarm
ARG BUST=0
RUN --mount=type=bind,from=gen-tar,source=/build.tar,target=/t.tar echo "bust=$BUST" && cat /t.tar > /dev/null
RUN echo "bust=$BUST" && find /build -type f -print0 | xargs -0 -P 64 -n 200 cat > /dev/null
RUN echo "bust=$BUST" && cp -a /build /deploy

FROM alpine:3.20 AS release-prewarm
COPY --from=gen-prewarm /deploy /app
