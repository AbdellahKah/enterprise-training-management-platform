# Enterprise Training Management Platform

[![CI](https://github.com/AbdellahKah/enterprise-training-management-platform/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AbdellahKah/enterprise-training-management-platform/actions/workflows/ci.yml)

[![Release](https://img.shields.io/badge/Release-v1.0.0-2563eb)](https://github.com/AbdellahKah/enterprise-training-management-platform/releases/tag/v1.0.0)

**43 local automated tests passed · React production build passed · PostgreSQL CI passed**

[Release v1.0.0](https://github.com/AbdellahKah/enterprise-training-management-platform/releases/tag/v1.0.0) · [Static dashboard preview](https://abdellahkah.github.io/enterprise-training-management-platform/demo/) · [Validation evidence](docs/validation.md)

An independent synthetic-data portfolio application covering training operations, data ingestion, constrained allocation and business intelligence. It is not a reproduction of any former employer's production application. All people, departments and training plans are fictional.

## Features

- Django REST Framework backend, React / TypeScript frontend, SQLite or optional PostgreSQL 16.
- CSV/XLSX employee validation and transactional insert-only import; employee directory.
- Training session planning, module-based employee eligibility, completion-history constraints and cancellation of pending enrollments.
- Allocation preview and transactional commit; greedy department/team rotation and optional binary mixed-integer optimization using SciPy/HiGHS.
- Attendance, evaluation and departmental reporting; formatted Excel export and per-participant PDF invitations for a selected session.
- Local Docker Compose PostgreSQL configuration and CI jobs for Python, TypeScript and PostgreSQL.

## Quick start

Requires Python 3.12+ and Node 22+ (with available compatible wheels and npm registry access). Run from the project root:

```bash
bash setup.sh
bash run_local.sh
```

Open http://127.0.0.1:5175/. The setup installs dependencies, runs standalone and Django tests, checks migrations, seeds an empty demo database and builds the frontend. Existing local demo records are not overwritten. Use the included `examples/employees.csv` for the import flow. All web services bind to loopback; do not deploy this development configuration publicly.

## Architecture

```mermaid
flowchart LR
    A[React / TypeScript] --> B[Django REST API]
    B --> C[Greedy or MILP allocation]
    B --> D[CSV / XLSX validation]
    B --> E[(SQLite / PostgreSQL)]
    B --> F[Department KPIs / Excel / PDF]
```

## Allocation benchmark

The deterministic synthetic benchmark has 48 employees, 12 sessions and 120 available seats. The greedy algorithm fills 110 seats (91.7%). The maximum-cardinality MILP also fills 110, with optimality certified by HiGHS. This means that no feasible allocation under the specified constraints can fill more seats in this benchmark; it does not prove fairness optimality or generalize to other scenarios. A separate regression case demonstrates improvement from one to two allocations. Existing bookings are fixed. Large candidate sets or an invalid solver result fall back to the greedy engine. See [rules](docs/allocation.md) and [validation](docs/validation.md).

[Hosted static synthetic dashboard preview](https://abdellahkah.github.io/enterprise-training-management-platform/demo/) — or [download the HTML source](docs/demo/index.html) and open locally. This preview is separate from the live Django/React app.

## Optional PostgreSQL

Use a fresh disposable demo database. Set `POSTGRES_PASSWORD` to a local demo value, run `docker compose up -d --wait`, and export `POSTGRES_HOST=127.0.0.1`, `POSTGRES_PORT=55433`, `POSTGRES_DB=training_demo`, `POSTGRES_USER=demo` and the same password before migration or testing. `run_local.sh` intentionally forces SQLite. The initial PostgreSQL CI job passed remotely, together with the backend and frontend jobs. See the [verified workflow](https://github.com/AbdellahKah/enterprise-training-management-platform/actions/runs/47824893287).

## Scope and limits

This is a local portfolio application, not an enterprise production system. No authentication, RBAC, live email, native Power BI file, separate module catalog model, production hosting or audit trail is implemented. Training modules are represented by session module names. The local SQLite mode is single-user; PostgreSQL row locks serialize allocation and planning writes, but concurrent stress testing has not been performed. Commit recalculates the allocation rather than storing a prior preview. Attendance rate excludes pending records; the mean score includes evaluated participants only. A score does not automatically alter historical completions. PDF invitations are synthetic notices, never sent. The static dashboard is public-safe; keep the unauthenticated live API local. Do not use real employee data. No employer source code, branding, internal templates or records are included.

No license is assigned until the repository owner confirms ownership and licensing rights.
