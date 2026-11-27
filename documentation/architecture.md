# Architecture

```mermaid
flowchart LR
  G[Seeded generator] --> R[data/raw CSV]
  R --> I[Header and value validation]
  I --> C[data/clean CSV]
  I --> Q[Rejects and quality log]
  C --> P[Python KPI and chart pipeline]
  C --> O[Oracle dimension and fact loader]
  O --> V[Oracle analytical views]
  C --> B[Power BI Desktop model]
```

The raw-to-clean boundary is traceable through source filename and original physical row. Invalid records are not silently removed. Oracle and Power BI are optional external execution environments.
