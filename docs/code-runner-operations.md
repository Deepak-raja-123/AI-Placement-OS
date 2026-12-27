# Code Runner Operations Guide

This guide documents immutable image identity configuration and safe orphan container cleanup for `backend/app/services/code_runner.py`.

## 1. Immutable Docker Image Identity

The runner never pulls images automatically (`client.images.get()` only) and passes the verified immutable image ID (`image.id`) to `client.containers.create(...)`.

### Environment variables (server-controlled only)

Read directly via `os.getenv()` in `backend/app/services/code_runner.py` at module import time (not defined in `backend/app/core/config.py`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `CODE_RUNNER_IMAGE` | `ai-placement-code-runner:1.0` | Local tag or immutable `repo@sha256:<64-hex>` reference. |
| `CODE_RUNNER_IMAGE_DIGEST` | `""` (empty) | Optional expected `sha256:<64-hex>` image ID or repo digest. Fails closed if malformed or mismatched. |
| `CODE_RUNNER_MAX_CONCURRENCY` | `4` | Maximum concurrent sandbox executions (`MAX_CONCURRENCY`, clamped to `>= 1`). |

### Timeout constants (`backend/app/services/code_runner.py`)

Fixed module-level constants (not environment variables and not defined in `backend/app/core/config.py`):

| Constant | Value | Purpose |
| --- | --- | --- |
| `EXECUTION_TIMEOUT_SECONDS` | `10` | Per-container execution timeout (all five languages). |
| `COMPILE_TIMEOUT_SECONDS` | `10` | Compilation timeout for C and C++. |
| `JAVA_COMPILE_TIMEOUT_SECONDS` | `15` | Compilation timeout for Java (`javac`). |
| `CONTAINER_CLEANUP_TIMEOUT_SECONDS` | `5` | `container.wait()` timeout window during cleanup or timeout handling. |

### Local development

Local development works with the default tag (`ai-placement-code-runner:1.0`) when built locally with `docker/code-runner/Dockerfile`. To pin your local build, inspect its image ID first:

```powershell
docker image inspect ai-placement-code-runner:1.0 --format "{{.Id}}"
```

Copy the returned `sha256:...` image ID and set it as your `CODE_RUNNER_IMAGE_DIGEST` value:

```powershell
$env:CODE_RUNNER_IMAGE = "ai-placement-code-runner:1.0"
$env:CODE_RUNNER_IMAGE_DIGEST = "<copied-image-id>"
```

### Production configuration

Pin the image by digest (and optionally set `CODE_RUNNER_IMAGE_DIGEST` to the same digest) on the dedicated runner host:

```env
CODE_RUNNER_IMAGE=ai-placement-code-runner@sha256:<verified-64-hex-digest>
CODE_RUNNER_IMAGE_DIGEST=sha256:<verified-64-hex-digest>
```

Check the local image ID and repo digests with:

```powershell
docker image inspect ai-placement-code-runner:1.0 --format "Id={{.Id}} RepoDigests={{.RepoDigests}}"
```

If the image is missing, `CODE_RUNNER_IMAGE_DIGEST` is malformed, or the resolved image matches neither `image.id` nor `RepoDigests`, execution fails closed with `"Sandbox Unavailable"` (HTTP `503` on `/api/v1/coding/execute`) without counting student attempts.

## 2. Safe Orphan Container Cleanup

`cleanup_orphan_containers(min_age_seconds=120)` is **not** called automatically during application startup, so live executions are never killed by a backend restart.

Safety guarantees:
- Targets only containers labelled `component=code-runner` (`containers.list(all=True, filters={"label": "component=code-runner"})`).
- Preserves any container younger than `min_age_seconds` (clamped via `max(0, int(min_age_seconds))`).
- Preserves any container with a missing or unparseable `Created` timestamp.
- Logs skipped invalid timestamps, failed removals, and list failures at `warning`, and removal totals at `info` when `removed > 0`, via `app.core.logging.logger`.
- Does **not** distinguish running vs exited containers beyond the age threshold; severe Docker daemon stalls or host clock skew could still cause an active container whose apparent age meets `min_age_seconds` to be force-removed.

### Manual invocation (from `backend/`)

```powershell
.\venv\Scripts\python.exe -c "from app.services.code_runner import cleanup_orphan_containers; print(cleanup_orphan_containers(min_age_seconds=120))"
```

### Scheduled operational cleanup

On a dedicated runner host, schedule the same command externally (e.g., Windows Task Scheduler or cron/systemd timer every 5 minutes) with a `min_age_seconds` value safely above `JAVA_COMPILE_TIMEOUT_SECONDS + EXECUTION_TIMEOUT_SECONDS` (`15 + 10 = 25` seconds, or `35` seconds including `CONTAINER_CLEANUP_TIMEOUT_SECONDS` wait grace per container; the function default `min_age_seconds=120` satisfies this margin).
