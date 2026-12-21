# Local Ollama Worker

## What "local model" means in this workflow

The scheduled AI maintainer runs on an ephemeral GitHub-hosted Ubuntu runner. Ollama runs locally on that runner for the duration of the job; it does not connect to, install on, or update a developer's Windows machine.

The model is selected by the `model` input when manually dispatching the workflow. The scheduled run defaults to `qwen2.5:7b`.

## Model refresh lifecycle

1. Restore the newest available cache matching the operating system and selected model name.
2. Install Ollama on the runner and poll `/api/version` until the local API is ready (up to 120 seconds).
3. Run `ollama pull <model>` on every workflow run. This checks the selected registry tag and retrieves missing or changed model layers.
4. Query `/api/tags` and require an exact model-name match plus a non-empty model digest.
5. Save the model directory with a cache key containing that digest.
6. Run the data worker and record model metadata, generation metrics, report status and report checksum in `reports/ollama_model_status.json`.

GitHub Actions caches are immutable. Therefore, a changed model digest creates a new cache key; an unchanged digest reuses its existing cache entry. The cache is scoped by runner OS and selected model, so switching model families does not accidentally restore another model's weights.

## Manual run

1. Open the repository's **Actions** tab.
2. Select **Autonomous AI Maintainer Worker (Ollama digest-aware refresh)**.
3. Choose **Run workflow**.
4. Select one of the listed Ollama model tags and start the run.

The workflow always checks the selected tag against the registry. It does not silently assume that a restored cache is the latest model.

## Output and review

- `reports/ai_director_supervision.md`: bilingual, telemetry-grounded AI narrative.
- `reports/ollama_model_status.json`: model name, digest, size, runtime metadata, generation metrics, and report success/failure.
- Workflow artifact `ollama-worker-diagnostics-<run-id>`: model status and Ollama startup logs.

The AI report is an aid to review, not a source of truth. It must not be used to establish a dataset's license, validate an official boundary, or make investment claims. Data changes are proposed through a pull request and require human review.

## Failure behavior

The worker retries a failed generation once. An empty or too-short response is not published as a new report. The machine-readable status records a failure rather than implying that the AI review succeeded. Database validation, SDK/API unit tests and checksum verification remain separate quality gates.
