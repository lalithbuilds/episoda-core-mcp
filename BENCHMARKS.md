# Episoda Core MCP Benchmarks

Measured on **arm64 Darwin (macOS, Python 3.14.8)** using `python3 benchmark/benchmark_scale.py` (`seed=42`, 20 queries per scale).

| Scale (N) | Batch Save Total | Save / Doc | Search Latency (p50) | Recall@5 (Keyword Baseline) |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 12.5 ms | 0.0125 ms | 2.36 ms | 100% |
| 10,000 | 135.0 ms | 0.0135 ms | 13.73 ms | 100% |
| 50,000 | 724.4 ms | 0.0145 ms | 71.48 ms | 100% |

## Reproduce Locally

```bash
python3 benchmark/benchmark_scale.py
```
