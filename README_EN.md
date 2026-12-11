# SmartScout · Football Analytics

[Español](README.md)

**Data-driven football scouting | Python · Machine Learning · Plotly Dash**

Master's final project and analytics portfolio by Adrian Justo Carballal. SmartScout supports player-profile comparison using cosine similarity, positional cohorts and configurable feature weights.

## Product gallery

Native dark-mode screenshots using fictional profiles. M4 shows a separate development candidate.

![Home](docs/screenshots/home.png)
![Explorer](docs/screenshots/explorer.png)
![Player profile](docs/screenshots/profile.png)
![Comparison](docs/screenshots/compare.png)
![M1 similarity](docs/screenshots/similarity-M1.png)
![M4 weights](docs/screenshots/weights-M4.png)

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

The score comparisons comprise M2 (3,387), M3 (1,129) and M4 (1,129), not unique players or test methods. The 240 methods include 35 scientific and four UI incremental component tests. These results do not certify the integrated distribution.

## Methodology and model availability

- M1: frozen historical baseline, separate synthetic demonstration.
- M2: globally normalized cosine similarity.
- M3: positional comparison with experimental redundancy weighting.
- M4: positional comparison with configurable weights.
- M8, M14 and M16: experimental fictional clustering, multicriteria recommendation and declared tactical-fit panels in the gated Scouting V2 candidate; integrated runtime acceptance pending.
- M11–M13: research candidates; no validated real-data predictive deployment.

OD003 uses activity per 100 accepted events and valid ratios, not per-90 productivity. Training uses Italy, France and Germany; England and Spain are held out. Ranking overlap measures sensitivity, not scouting accuracy.

## Run the local synthetic demo

Windows x64, Python 3.13.5 x64 with the py launcher, and internet access for dependency installation are required.

1. Extract the repository ZIP.
2. Run `install.bat`.
3. Run `start-m1-demo.bat`.
4. Open http://127.0.0.1:8051/similitud if necessary.

For the experimental M8, M14 and M16 panels, run `start-scouting-v2-demo.bat` after installation and open http://127.0.0.1:8050/scouting-v2 if necessary. This launcher enables fictional Scouting V2 only; functional validation is pending.

The M1 launcher disables the experimental Scouting V2 route. The demo uses fictional profiles only. Historical Windows dependency and HTTP checks do not certify complete browser interaction.

## Data provenance and limitations

Historical Wyscout event data from five European leagues are retained privately. The candidate bibliographic reference is [Pappalardo et al. (2019)](https://doi.org/10.1038/s41597-019-0247-7); exact source-version attribution and usage rights remain unverified. Third-party data are not distributed here.

238,642 events (7.77%) were excluded; 226,039 were not assigned to profiles. Ten score discrepancies remain, with provisional own-goal and assist attribution conventions. OD003 is accepted only for controlled private descriptive evaluation. No fabricated minutes, market valuations or future-performance claims.

## Skills demonstrated

Python · NumPy · Data engineering · Feature engineering · Unsupervised machine learning · Data quality · Plotly Dash · Testing · CI/CD · Football analytics.

## Professional contact

**Manuel Adrian Justo Carballal** — Data Analytics & Football Analytics

[Email](mailto:madrianjusto@gmail.com) · [Portfolio](https://adrianjusto-data.github.io/) · [LinkedIn](https://www.linkedin.com/in/adrian-justo-carballal/)

Open to Data Analytics, Business Intelligence and Football Analytics opportunities.

[MIT license](LICENSE) applies to project code, not third-party data.

*Integration candidate; see the Spanish README for detailed experimental results and current release status.*
