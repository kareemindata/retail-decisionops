# Literature Starting Points

Status column: **checked** = bibliographic details confirmed; **verify** = taken from the planning draft, not yet confirmed. Confirm every "verify" entry against the publisher page before citing it.

| # | Reference | Why it matters | Status |
|---|---|---|---|
| 1 | Elmachtoub, A. N., & Grigas, P. (2022). Smart "Predict, then Optimize". *Management Science*, 68(1), 9–26. doi:10.1287/mnsc.2020.3922 | SPO / SPO+ loss; requires a linear objective in the predicted parameters (see problem_formulation.md §3.4) | checked |
| 2 | Mandi, J., et al. (2024). Decision-Focused Learning: Foundations, State of the Art, Benchmark and Future Opportunities. *Journal of Artificial Intelligence Research*, 80. | Survey and benchmark of DFL methods; the menu for P6 | checked |
| 3 | Ban, G.-Y., & Rudin, C. (2019). The Big Data Newsvendor: Practical Insights from Machine Learning. *Operations Research*, 67(1), 90–108. | Feature-based newsvendor; learning the quantile directly | checked |
| 4 | Bertsimas, D., & Kallus, N. (2020). From Predictive to Prescriptive Analytics. *Management Science*, 66(3), 1025–1044. | Weighted SAA from ML models | checked |
| 5 | Rockafellar, R. T., & Uryasev, S. (2000). Optimization of Conditional Value-at-Risk. *Journal of Risk*, 2(3), 21–41. | LP formulation of CVaR used in P5 | checked |
| 6 | Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2022). M5 accuracy competition: Results, findings, and conclusions. *International Journal of Forecasting*, 38(4), 1346–1364. | The dataset and its strongest baselines (LightGBM) | checked |
| 7 | Syntetos, A. A., & Boylan, J. E. (2005). The accuracy of intermittent demand estimates. *International Journal of Forecasting*, 21(2), 303–314. | SBA correction to Croston | checked |
| 8 | Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, 22(4), 679–688. | MASE | checked |
| 9 | "The Data-Driven Multi-Item Newsvendor Problem with Resource Constraints" (2026), doi:10.1007/s00291-025-00846-7 | Closest prior work on the constrained multi-item case; must be read before claiming any gap | **verify** |
| 10 | "The Data-Driven Newsvendor Problem" (2022), *Int. J. Production Economics*, doi:10.1016/j.ijpe.2022.108509 | Robust / service-level guarantees | **verify** |
| 11 | 2026 dataset of 38 real-world supply-chain structures with guaranteed-service inventory solutions (ScienceDirect) | Possible second benchmark for multi-echelon models | **verify** (title, venue unknown) |
| 12 | Y. Yaakoubi, AI4DM group research page | Fit with ML-augmented optimization and end-to-end optimization learning | verify current page |

## Reading order
1 → 2 → 9 (decide the gap) → 3, 4 → 5 → 6, 7.
