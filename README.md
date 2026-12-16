# StreamGuard
### Real-Time Transaction Intelligence & Fraud Investigation Platform

StreamGuard is an end-to-end data engineering and applied AI project that simulates a real-time banking transaction monitoring environment.

It is designed to ingest synthetic transaction events, process streaming data, build reliable data pipelines, identify potentially suspicious activity, and support evidence-based fraud investigations through AI.

The project brings together **stream processing, distributed data engineering, explainable risk analysis, and agentic AI** in one system.

> **Project status:** In active development. The transaction event generator and initial Redpanda-based ingestion pipeline are implemented. Spark processing, Delta Lake storage, risk analysis, and AI investigation capabilities are planned development milestones.

---

## Architecture

```mermaid
flowchart TD
    A["Synthetic Transaction Generator"] --> B["Redpanda / Kafka"]
    B --> C["Spark Structured Streaming"]
    C --> D["Bronze Layer"]
    D --> E["Silver Layer"]
    E --> F["Gold Layer"]
    F --> G["Explainable Risk Engine"]
    G --> H["Fraud Alerts"]
    H --> I["AI Investigation Agent"]
    F --> J["Streamlit Dashboard"]
    I --> J
    K["Fictional Banking Policies"] --> L["RAG Knowledge Base"]
    L --> I
```

The architecture follows a modular design, separating event generation, ingestion, processing, risk analysis, and investigation.

## Technology Stack

| Area | Technologies |
|---|---|
| Language | Python 3.11 |
| Event streaming | Redpanda, Kafka protocol |
| Kafka client | confluent-kafka |
| Event validation | Pydantic |
| Data processing | Apache Spark, PySpark |
| Data storage | Delta Lake |
| Data querying | SQL |
| Risk analysis | Python, statistical anomaly detection |
| AI investigation | LangGraph, RAG |
| Dashboard | Streamlit |
| Infrastructure | Docker, Docker Compose |
| Testing and quality | Pytest, Ruff, Mypy |
| Dependency management | uv |

*Technologies further down the roadmap will be integrated as their corresponding components are developed.*

## Current Implementation

### 1. Synthetic Transaction Generator
- Generates realistic synthetic banking transaction events.
- Supports purchases, cash withdrawals, refunds, and transfers.
- Models customers, accounts, cards, merchants, and transaction channels.
- Uses weighted transaction distributions to simulate more realistic activity.
- Supports deterministic generation through configurable random seeds.

### 2. Transaction Event Contract
- Defines a structured transaction event using Pydantic.
- Validates required fields, transaction amounts, currencies, and transaction types.
- Rejects unexpected fields.
- Uses immutable event models to protect validated transaction data.

### 3. Redpanda Streaming Infrastructure
- Runs Redpanda locally using Docker Compose.
- Uses a Kafka-compatible event streaming interface.
- Configures a `transactions` topic with three partitions.
- Uses customer IDs as message keys for consistent partition routing.

### 4. Python Kafka Producer
- Publishes validated transaction events to Redpanda.
- Serializes events into JSON messages.
- Handles asynchronous delivery callbacks and producer queue backpressure.
- Flushes pending messages and reports delivery failures.

### 5. Testing and Code Quality
- Unit tests for event validation and transaction generation.
- Tests for reproducibility, relationships, uniqueness, and weighted distributions.
- Ruff for linting and formatting.
- Mypy for static type checking.
- Pytest for automated testing.

**Current verification:** 21 tests passing, with Ruff, formatting, and Mypy checks passing.

## Planned Development

| Phase | Component | Objective |
|---|---|---|
| 1 | Project foundation | Event contracts and synthetic data generation |
| 2 | Event ingestion | Redpanda and Kafka producer |
| 3 | Stream processing | Spark Structured Streaming |
| 4 | Data lake | Delta Lake Bronze, Silver, and Gold layers |
| 5 | Performance engineering | Partitioning, shuffles, skew, joins, and query optimization |
| 6 | Risk intelligence | Explainable rules and anomaly detection |
| 7 | AI investigation | LangGraph agent, structured tools, and policy-based RAG |
| 8 | Dashboard | Real-time transaction and alert monitoring |
| 9 | Production engineering | Testing, observability, Docker, CI/CD, and AWS deployment |

## Getting Started

### Prerequisites

- Python 3.11
- [uv](https://docs.astral.sh/uv/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)

### 1. Clone the repository

```bash
git clone https://github.com/Sinon1310/StreamGuard.git
cd StreamGuard
```

### 2. Install dependencies

```bash
uv sync --all-groups
```

### 3. Generate synthetic transactions

```bash
uv run python -m streamguard.producer.cli --count 10000 --seed 42
```

This generates a JSONL dataset at:

```text
data/generated/transactions.jsonl
```

### 4. Start Redpanda

```bash
docker compose -f infrastructure/docker/docker-compose.yml up -d
```

### 5. Create the Kafka topic

```bash
docker exec streamguard-redpanda rpk topic create transactions \
  --partitions 3 \
  --replicas 1
```

If the topic already exists, it does not need to be created again.

### 6. Publish transactions

```bash
uv run python -m streamguard.producer.publish --count 100
```

### 7. Consume messages

```bash
docker exec -it streamguard-redpanda rpk topic consume transactions --num 10
```

### 8. Run quality checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src/ tests/
uv run pytest -v
```

### Stop Redpanda

```bash
docker compose -f infrastructure/docker/docker-compose.yml down
```

To remove the local Redpanda data volume as well, use `docker compose down -v`. This permanently deletes the broker's persisted local data.

## Project Structure

```text
StreamGuard/
│
├── src/
│   └── streamguard/
│       ├── common/
│       ├── producer/
│       │   ├── events.py
│       │   ├── generator.py
│       │   ├── cli.py
│       │   ├── profiling.py
│       │   ├── kafka_producer.py
│       │   └── publish.py
│       ├── ingestion/
│       ├── processing/
│       ├── risk/
│       ├── investigation/
│       └── dashboard/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── infrastructure/
│   └── docker/
│       └── docker-compose.yml
│
├── docs/
│   ├── architecture/
│   ├── decisions/
│   └── runbooks/
│
├── scripts/
├── data/
│   ├── generated/
│   └── reference/
│
├── pyproject.toml
├── uv.lock
├── .python-version
└── README.md
```

## Engineering Principles

StreamGuard is being developed around a few core principles:

- **Modularity:** Keep ingestion, processing, risk analysis, and AI investigation independently maintainable.
- **Data quality:** Validate events at system boundaries and preserve reliable data contracts.
- **Fault tolerance:** Use streaming checkpoints and reliable processing patterns as the pipeline evolves.
- **Explainability:** Risk alerts should be supported by identifiable rules and transaction evidence.
- **Scalability:** Design with distributed processing, partitioning, and performance optimization in mind.
- **Responsible AI:** AI-generated investigation summaries are advisory and evidence-backed, not independent determinations of fraud.

## Data and Usage Disclaimer

StreamGuard is an independent educational and portfolio project. It uses synthetic transaction data and fictional banking policies.

It does not use real customer information, confidential banking datasets, or proprietary employer systems. It is not a production banking or fraud detection service, and its outputs must not be used to make real financial or customer decisions.

---

**Built as a practical exploration of Real-Time Data Engineering, Distributed Systems, and Applied AI.**