"""Multi-agent orchestrator: Planner -> Retriever -> ToolExecutor -> Responder."""

from dataclasses import dataclass, field
from typing import Any

from .retriever import BM25Retriever, RunbookDoc
from .tools import ToolRegistry

DEFAULT_RUNBOOKS = [
    RunbookDoc(
        doc_id="RB-101",
        title="Checkout API 503 & High Latency",
        service="checkout-api",
        content="503 errors or p95 latency spikes after deployment indicate thread-pool saturation or bad release.",
        remediation_steps=[
            "Verify recent deployment version and error rate",
            "Roll back checkout-api if error_rate > 5% after recent deploy",
            "Scale replicas horizontally if CPU > 80%",
        ],
    ),
    RunbookDoc(
        doc_id="RB-102",
        title="Payments DB Connection Pool Exhaustion",
        service="payments-db",
        content="Database timeouts, high CPU, and schema lock contention following migrations.",
        remediation_steps=[
            "Check active locks and recent schema migrations",
            "Kill long-running blocked queries or roll back migration",
        ],
    ),
]


@dataclass
class TriageReport:
    service: str
    severity: str
    cited_runbooks: list[str]
    tool_observations: dict[str, Any]
    recommended_actions: list[str]
    trace: list[str] = field(default_factory=list)


class IncidentTriageOrchestrator:
    """Coordinates Planner, BM25 Retriever, and ToolExecutor agents."""

    def __init__(self, runbooks: list[RunbookDoc] | None = None) -> None:
        self.retriever = BM25Retriever(runbooks or DEFAULT_RUNBOOKS)
        self.tools = ToolRegistry()

    def _infer_service(self, incident_text: str) -> str:
        lower = incident_text.lower()
        for svc in ("checkout-api", "payments-db", "auth-service"):
            if svc in lower:
                return svc
        hits = self.retriever.search(incident_text, top_k=1)
        return hits[0][0].service if hits else "unknown-service"

    def triage(self, incident_text: str) -> TriageReport:
        trace: list[str] = []

        # 1. Planner step
        service = self._infer_service(incident_text)
        trace.append(f"Planner: identified target service={service}")

        # 2. Retriever step
        docs = self.retriever.search(f"{service} {incident_text}", top_k=2)
        cited = [d.doc_id for d, _ in docs]
        trace.append(f"Retriever: matched runbooks={cited}")

        # 3. ToolExecutor step
        metrics = self.tools.execute("get_service_metrics", service=service)
        deploys = self.tools.execute("check_recent_deploys", service=service)
        trace.append(f"ToolExecutor: error_rate={metrics['error_rate']}, p95_ms={metrics['p95_ms']}")

        # 4. Severity & remediation synthesis
        severity = "SEV-1" if metrics["error_rate"] >= 0.05 or metrics["p95_ms"] >= 500 else "SEV-3"
        actions = list(docs[0][0].remediation_steps) if docs else ["Escalate to on-call SRE"]

        return TriageReport(
            service=service,
            severity=severity,
            cited_runbooks=cited,
            tool_observations={"metrics": metrics, "deploys": deploys},
            recommended_actions=actions,
            trace=trace,
        )
