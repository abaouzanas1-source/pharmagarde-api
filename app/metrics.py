"""Metrics that Prometheus reads on /metrics."""
from prometheus_client import Counter, Histogram

REQUESTS = Counter(
    "http_requests_total", "Number of HTTP requests", ["method", "path", "status"]
)
DURATION = Histogram(
    "http_request_duration_seconds",
    "Time to answer a request",
    ["path"],
    # The API answers in about 1 ms, so the first buckets are very small.
    buckets=(0.0005, 0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5),
)
REPORTS = Counter(
    "pharmagarde_reports_total", "Wrong information reports sent by users", ["reason"]
)
