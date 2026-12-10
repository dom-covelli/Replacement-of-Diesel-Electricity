# Analysis Code

This folder contains the Python scripts used to analyze the aggregated PyPSA results and calculate the cost comparisons reported in the manuscript. The scripts use the aggregated CSVs provided in Folder 5.

## Scripts

| Script | Description |
| --- | --- |
| `Percent diesel spend by latitude.py` | Calculates the diesel contribution to total system cost at 0°, 30°N, and 60°N for the middle-cost WSBD scenario without carbon pricing. The percentage is calculated by dividing the latitude-averaged diesel cost by the latitude-averaged total system cost. |
| `Percent cost increase by latitude with CoC.py` | Calculates the percentage increase in latitude-averaged system costs upon introducing a carbon price (WSBDC versus WSBD), using middle cost parameters at 0°, 30°N, and 60°N. |
| `Percent cost increase by latitude with wsb.py` | Calculates the percentage increase in latitude-averaged system costs for fully renewable systems (WSB) relative to hybrid systems (WSBD), using middle cost parameters at 0°, 30°N, 45°N, and 60°N. |
| `Percent cost decrease from diesel only to wsbd noCoC.py` | Calculates the percentage reduction in latitude-averaged system costs for WSBD relative to diesel-only generation at 0°, 30°N, and 60°N, using high renewable and battery costs and low diesel costs. Neither system includes carbon pricing. |
| `Percent lats cheaper than d from CoC.py` | Calculates the percentage of modeled locations at each specified latitude (0°, 30°N, and 60°N) where WSBDC is less costly than diesel-only generation without carbon pricing, using middle cost parameters. |
| `Percent lats cheaper than d from wsb.py` | Calculates the percentage of modeled locations at each specified latitude (0°, 30°N, and 60°N) where WSB is less costly than diesel-only generation, using middle cost parameters. |
| `Percent all_techs less costly than 9 combos.py` | Calculates both the percentage of individual modeled locations and the percentage of evaluated latitudes whose latitude-averaged system costs for WSBDC are below diesel-only costs without carbon pricing, for all nine cost combinations. |
| `Percent wsb less costly than 9 combos.py` | Calculates both the percentage of individual modeled locations and the percentage of evaluated latitudes whose latitude-averaged system costs for WSB are below diesel-only costs, for all nine combinations of renewable/battery and diesel cost parameters. |

## System configurations

- **WSB:** Wind, solar, and battery storage.
- **WSBD (`noCoC`):** Wind, solar, battery storage, and diesel-based generation without carbon pricing.
- **WSBDC (`all_techs`):** WSBD with a carbon price representing the cost of offsetting residual diesel-related CO₂ emissions through remote direct air capture.
