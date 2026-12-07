# OpsRAG Multi-Agent

A multi-agent IT incident triage & SRE runbook RAG system featuring a **Planner**, **BM25 Runbook Retriever**, **Allowlisted ToolExecutor**, and **Automated Evaluation Suite**.

## Architecture

```
Incident Ticket ─▶ PlannerAgent ─▶ BM25Retriever (Runbooks)
                        │                    │
                        ▼                    ▼
                 ToolExecutorAgent ──▶ Grounded TriageReport (Severity + Citations + Actions)
```

## Quick Start

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
