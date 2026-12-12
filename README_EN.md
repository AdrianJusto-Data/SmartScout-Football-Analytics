# SmartScout · Football Analytics

[Español](README.md)

**Data-driven football scouting | Python · Machine Learning · Plotly Dash**

SmartScout 1.0 is a local football analytics application and master's final project by Adrian Justo Carballal. SmartScout supports player-profile comparison using cosine similarity, positional cohorts and configurable feature weights.

## Quick start

Extract the ZIP on Windows x64, install [CPython 3.13 x64](https://www.python.org/downloads/windows/) if needed, and double-click **`Abrir-SmartScout.bat`**. The first run sets up dependencies; subsequent runs reuse the environment and open the browser automatically. No account, hosting or private dataset is needed.

## Product gallery

Author-supplied screenshots using fictional profiles, in both dark and light mode.

![Player comparison](docs/screenshots/comparador.webp)
![Recruitment recommendations](docs/screenshots/recomendaciones.webp)
![Player profile](docs/screenshots/ficha-jugador.webp)
![Cross-section](docs/screenshots/cross-section.webp)
![Scouting V2](docs/screenshots/scouting-v2.webp)

The screenshots illustrate the reference design. Scouting V2 also includes the interactive M2–M4 similarity laboratory.

## Research evidence

| Metric | Result |
|---|---:|
| Input events | 3,071,395 |
| Accepted events | 2,832,753 |
| Derived profiles | 2,690 |
| Eligible experimental profiles | 1,914 |
| Holdout queries | 785 |
| Experimental rankings | 3,140 |
| Bounded model-score comparisons | 5,645 |
| Accepted canonical test methods in development | 240 |

The score comparisons comprise M2 (3,387), M3 (1,129) and M4 (1,129), not unique players or test methods. The 240 methods include 35 scientific and four UI incremental component tests. These figures describe component tests and research experiments.

## Methodology and model availability

- M1: frozen historical baseline, separate synthetic demonstration.
- M2: globally normalized cosine similarity, interactive in Scouting V2.
- M3: positional comparison with experimental redundancy weighting, interactive.
- M4: positional comparison with 13 configurable weights, interactive.
- M8, M14 and M16: interactive fictional clustering, multicriteria recommendation and declared tactical-fit panels in Scouting V2.
- M11–M13: research directions; no validated real-data predictive deployment.

OD003 uses activity per 100 accepted events and valid ratios, not per-90 productivity. Training uses Italy, France and Germany; England and Spain are held out. Ranking overlap measures sensitivity, not scouting accuracy.

## Reproducible model evidence

The demo supports local interactive inference and a reproducible **batch** evaluation, not a remote prediction API. See the [model card](docs/model-card.md), [versioned model registry](models/registry.json), [executed notebook](notebooks/01_scouting_evidence.ipynb), and [MLOps evidence and commands](docs/mlops-evidencias.md). The evaluation runs existing models on fictional profiles, producing a JSON report and structured inference logs.

## Run locally on Windows

Windows x64, standard 64-bit CPython 3.13.x (via `py` or `python` on PATH), and internet access for first-time dependency installation are required.

| File | Purpose |
|---|---|
| **`Abrir-SmartScout.bat`** | Installs dependencies as needed and opens Scouting V2 automatically. |
| `start-m1-demo.bat` | Opens the independent M1 baseline demonstration. |
| `install.bat` | Manual installation and repair with hash-pinned dependencies. |

If necessary, open [Scouting V2](http://127.0.0.1:8050/scouting-v2) or [M1](http://127.0.0.1:8051/similitud) manually. Keep the server window open; Ctrl+C stops it. Only loopback connections are accepted.

The application uses fictional profiles. Historical Windows dependency/HTTP checks and targeted Linux Scouting V2 rendering, numerical oracle and isolation checks provide scoped evidence; they do not constitute exhaustive browser certification.

## Data provenance and limitations

**The derived historical dataset is retained privately and is not included in the public repository.** The 2017/18 research covers five European leagues using Wyscout event data. See the scientific reference [Pappalardo et al. (2019)](https://doi.org/10.1038/s41597-019-0247-7) and the [technical data-quality notes](docs/metodologia-datos.md). The professional demo runs on fictional profiles; the MIT license covers code, not third-party data.

The evaluation is descriptive; no exposure-adjusted productivity, market valuation or future-performance claims are made.

## What changed from the original project

| Area | Original concept | SmartScout 1.0 |
|---|---|---|
| Data | Historical pipeline and metrics | Private event-based dataset, controlled exclusions and canonical identity |
| Similarity | Cosine baseline | M1 preserved; executable M2 global, M3 positional, M4 weighted |
| Evaluation | Exploratory comparisons | League-based train/holdout; 785 queries, 3,140 rankings, 5,645 numerical comparisons |
| Decision support | Heuristic prioritization | Configurable decision centre and illustrative M8/M14/M16 |
| Delivery | Application and scripts | Separate private/professional editions, one-click launch, hash-pinned dependencies |

## Future research

The architecture supports future work on rights-cleared data sources, exposure-adjusted metrics and longitudinal validation. These are not required for the 1.0 scope and are not claimed as deployed capabilities.

## Skills demonstrated

Python · NumPy · Data engineering · Feature engineering · Unsupervised machine learning · Data quality · Plotly Dash · Testing · CI/CD · Football analytics.

## Professional contact

**Manuel Adrian Justo Carballal** — Data Analytics & Football Analytics

[Email](mailto:madrianjusto@gmail.com) · [Portfolio](https://adrianjusto-data.github.io/) · [LinkedIn](https://www.linkedin.com/in/adrian-justo-carballal/)

Open to Data Analytics, Business Intelligence and Football Analytics opportunities.

[MIT license](LICENSE) applies to project code, not third-party data.

*SmartScout 1.0 · Master’s final project and football analytics portfolio.*
