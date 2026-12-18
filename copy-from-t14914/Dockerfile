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

FROM gen-dir AS gen-tar
RUN tar -cf /build.tar -C /build . && rm -rf /build

FROM alpine:3.20 AS release-dir
COPY --from=gen-dir /build /app
RUN find /app -type f | wc -l

FROM alpine:3.20 AS release-tar
COPY --from=gen-tar /build.tar /app.tar
RUN ls -l /app.tar
