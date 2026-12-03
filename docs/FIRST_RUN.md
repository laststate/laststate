# First run

Two paths. Pick by whether you have the private `billing-service` submodule.

## A. Stranger path — Lite (2 containers)

No credentials, no private repo, no MinIO, no Prometheus/Grafana, no simulator.
Lite is explicit **local single-operator mode** (`TRACE_DEPLOYMENT=local`,
`TRACE_ENV=local`), not a hidden enterprise/production deployment; the only
exposed port is `127.0.0.1:8080`.

```sh
git clone https://github.com/laststate/laststate.git
cd laststate
docker compose -f docker-compose.lite.yml up -d
docker compose -f docker-compose.lite.yml ps   # both services healthy
```

On first boot Trace generates a random ingest token and admin password and
writes them into the `trace-data` volume:

```sh
docker compose -f docker-compose.lite.yml cp trace:/data/bootstrap-admin.txt .
docker compose -f docker-compose.lite.yml cp trace:/data/bootstrap-token.txt .
```

Open `http://localhost:8080`, sign in with the generated admin credentials,
and upload an ELF + send one LEP envelope to get the **first real trace**
(not simulator data). Postgres is internal-only with trust auth on the private
compose network — never expose this file's stack to the internet.

## B. Full dev stack (needs the private billing submodule)

```sh
git clone --recurse-submodules https://github.com/laststate/laststate.git
cd laststate
cp .env.example .env
# generate and set every *_PASSWORD / *_SECRET / *_KEY in .env:
#   openssl rand -hex 32
docker compose --profile demo up -d
```

Secrets are **required** (compose uses `${VAR:?...}`), so `up` fails loudly
instead of shipping `laststate:laststate`. Optional services:

| Profile | Service | When |
|---------|---------|------|
| `billing` | billing-service | paid tiers / checkout flows; needs the private submodule |
| `demo` | simulator | end-to-end demo traffic only |

Without `billing`, Trace returns `billing_unavailable` on subscription and
checkout endpoints and keeps ingest/analysis working.

## Image pinning status

Public images resolved here are pinned by `@sha256:` (postgres, prometheus,
grafana). `minio/*` could not be resolved because Docker Hub anonymous inspect
was denied in the authoring environment; `ghcr.io/laststate/*` have no published
packages yet and are built from source. Resolve and pin before production:

```sh
docker buildx imagetools inspect <image> | grep '^Digest:'
```
