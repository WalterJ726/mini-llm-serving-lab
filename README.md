# mini-llm-serving-lab

A mini LLM serving lab for studying request routing, streaming, rate limiting,
prompt caching, observability, and latency-throughput tradeoffs.

## Goal

Build an OpenAI-compatible LLM gateway from scratch, then swap the mock backend
for a real serving engine (vLLM) and benchmark it.

## Roadmap

| Week | Focus | Deliverable |
|------|-------|-------------|
| 1 | Gateway v0 | OpenAI-like endpoint, mock worker, streaming response |
| 2 | Queue + rate limit | Request queue, user-level rate limit, timeout |
| 3 | Observability | Prometheus metrics, OpenTelemetry traces, Grafana dashboard |
| 4 | Reliability | Retry w/ backoff, circuit breaker, fallback, degraded mode |
| 5 | vLLM integration | Gateway → vLLM OpenAI-compatible backend |
| 6 | Benchmark | Locust/k6, P50/P95/P99 across concurrency levels |
| 7 | Caching | Prompt cache, cache hit rate, cache on/off benchmark |
| 8 | Architecture | Gateway architecture diagram v1, design doc |

## Metrics tracked

QPS · avg / P50 / P95 / P99 latency · error rate · timeout count ·
retry count · cache hit rate · tokens/sec

## Stack

FastAPI · Redis · Prometheus + Grafana · OpenTelemetry · vLLM · Locust / k6

## Status

Week 1 — FastAPI gateway scaffold with mock non-streaming and SSE streaming responses.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000/docs`, or send a request:

```bash
curl http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"mock-1","messages":[{"role":"user","content":"hello"}]}'
```

Add `"stream":true` to observe OpenAI-style server-sent events ending in
`data: [DONE]`.

## Your Week 1 implementation targets

1. Implement model behavior in `app/workers/mock.py` without changing the HTTP layer.
2. Replace `_count_tokens` in `app/services/chat.py` with a real tokenizer.
3. Decide how `max_tokens`, `stop`, and `finish_reason` should interact, then add tests.

The schemas intentionally support only a small, explicit subset of the OpenAI Chat
Completions format. Unsupported fields fail validation instead of being silently
ignored. Tool calls, multimodal content, multiple choices, authentication, and the
newer Responses API are later exercises.
