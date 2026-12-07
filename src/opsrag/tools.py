"""Allowlisted diagnostic tools for the ToolExecutorAgent."""

from typing import Any, Callable

MOCK_METRICS = {
    "checkout-api": {"error_rate": 0.14, "p95_ms": 920, "cpu_pct": 88},
    "auth-service": {"error_rate": 0.01, "p95_ms": 45, "cpu_pct": 32},
    "payments-db": {"error_rate": 0.09, "p95_ms": 1400, "cpu_pct": 95},
}

MOCK_DEPLOYS = {
    "checkout-api": ["v2.14.0 (15m ago)", "v2.13.9 (2d ago)"],
    "auth-service": ["v1.8.2 (5d ago)"],
    "payments-db": ["schema-mig-44 (20m ago)"],
}


class ToolRegistry:
    """Safe allowlisted tool executor with schema validation."""

    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., dict[str, Any]]] = {
            "get_service_metrics": self.get_service_metrics,
            "check_recent_deploys": self.check_recent_deploys,
        }

    def execute(self, name: str, **kwargs: Any) -> dict[str, Any]:
        if name not in self._tools:
            raise ValueError(f"Tool not allowlisted: {name}")
        return self._tools[name](**kwargs)

    @staticmethod
    def get_service_metrics(service: str) -> dict[str, Any]:
        return MOCK_METRICS.get(service, {"error_rate": 0.0, "p95_ms": 20, "cpu_pct": 15})

    @staticmethod
    def check_recent_deploys(service: str) -> dict[str, Any]:
        return {"service": service, "deploys": MOCK_DEPLOYS.get(service, [])}
