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

Week 0 — scaffolding.
