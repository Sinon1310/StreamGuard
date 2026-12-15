# StreamGuard
### Real-Time Transaction Intelligence & Fraud Investigation Platform

StreamGuard is an engineering portfolio project focused on building a real-time banking transaction intelligence platform.

It combines modern data engineering, stream processing, explainable risk detection and agentic AI to simulate how suspicious financial transactions can be identified, analyzed and investigated.

The platform will process continuously generated synthetic banking transactions, detect potentially suspicious activity and provide evidence-backed investigation assistance through an AI-powered analyst workflow.

> **Project status:** Under active development.

---

## Project Objectives

StreamGuard aims to demonstrate how a modern financial data platform can:

- Ingest transaction events continuously.
- Process streaming data with Apache Spark.
- Implement a Bronze, Silver and Gold data architecture.
- Detect suspicious transaction patterns using explainable risk rules.
- Generate and manage transaction alerts.
- Use AI agents to assist with investigations.
- Present transaction intelligence through an interactive dashboard.
- Operate through containerized and cloud-deployable infrastructure.

## Architecture

The planned architecture follows this flow:

```text
Synthetic Transaction Generator
              |
              v
       Redpanda / Kafka
              |
              v
  Spark Structured Streaming
              |
              v
          Delta Lake
              |
       +------+------+
       |      |      |
       v      v      v
    Bronze  Silver  Gold
                      |
                      v
              Explainable Risk
                   Engine
                      |
                 Risk Alerts
                      |
              +-------+-------+
              |               |
              v               v
        AI Investigation   Analytics
             Agent         Dashboard
              |
        RAG + Investigation
             Tools