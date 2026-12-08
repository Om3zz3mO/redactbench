# Rules-only demo image (GLiNER is left out to keep it small).
FROM golang:1 AS build
ENV GOTOOLCHAIN=auto
COPY NETBIRD_COMMIT harness/main.go /src/
RUN git init -q /nb && cd /nb \
 && git fetch -q --depth 1 https://github.com/netbirdio/netbird.git "$(cat /src/NETBIRD_COMMIT)" \
 && git checkout -q FETCH_HEAD && mkdir -p proxy/redactcli \
 && sed '/^\/\/go:build ignore$/d' /src/main.go > proxy/redactcli/main.go \
 && CGO_ENABLED=0 go build -o /redactcli ./proxy/redactcli

FROM python:3.14-slim
WORKDIR /app
COPY requirements-ci.txt .
RUN pip install --no-cache-dir -r requirements-ci.txt
COPY api api
COPY detectors detectors
COPY eval eval
COPY data/labels.py data/
COPY --from=build /redactcli bin/redactcli
USER nobody
CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]
