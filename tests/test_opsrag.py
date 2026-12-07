"""Automated evaluation suite for OpsRAG Multi-Agent."""

import unittest

from opsrag.orchestrator import IncidentTriageOrchestrator


class TestOpsRAGMultiAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = IncidentTriageOrchestrator()

    def test_checkout_incident_triage_and_citation(self) -> None:
        report = self.agent.triage("checkout-api returning 503 errors and high latency after deploy")
        self.assertEqual(report.service, "checkout-api")
        self.assertEqual(report.severity, "SEV-1")
        self.assertIn("RB-101", report.cited_runbooks)
        self.assertGreaterEqual(len(report.recommended_actions), 2)

    def test_payments_db_incident_triage(self) -> None:
        report = self.agent.triage("payments-db experiencing schema lock timeouts and CPU spike")
        self.assertEqual(report.service, "payments-db")
        self.assertEqual(report.severity, "SEV-1")
        self.assertIn("RB-102", report.cited_runbooks)

    def test_disallowed_tool_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.agent.tools.execute("drop_database")


if __name__ == "__main__":
    unittest.main()
