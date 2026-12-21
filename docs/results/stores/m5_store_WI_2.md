# m5_store_WI_2

- version 0.1.0, 198 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5148 |  25.161 |   0.352 |   1.083 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5148 |  24.02  |   0.336 |   1.033 |   nan     |       nan     |
|   7 | all     | croston        | 5148 |  29.206 |   0.409 |   1.282 |   nan     |       nan     |
|   7 | all     | sba            | 5148 |  28.805 |   0.403 |   1.263 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5148 |  22.375 |   0.313 |   0.968 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5148 |  21.052 |   0.295 |   0.905 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5148 | nan     | nan     | nan     |    10.047 |         0.73  |
|   7 | all     | lgbm_quantiles | 5148 | nan     | nan     | nan     |     6.941 |         0.784 |
|  14 | all     | seasonal_naive | 4950 |  46.822 |   0.325 |   1.024 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 4950 |  43.001 |   0.299 |   0.938 |   nan     |       nan     |
|  14 | all     | croston        | 4950 |  53.03  |   0.369 |   1.159 |   nan     |       nan     |
|  14 | all     | sba            | 4950 |  52.45  |   0.365 |   1.146 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 4950 |  41.227 |   0.287 |   0.91  |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 4950 |  39.656 |   0.276 |   0.874 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 4950 | nan     | nan     | nan     |    18.875 |         0.689 |
|  14 | all     | lgbm_quantiles | 4950 | nan     | nan     | nan     |    13.253 |         0.778 |
|  21 | all     | seasonal_naive | 4752 |  63.814 |   0.296 |   1.059 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4752 |  62.367 |   0.289 |   1.022 |   nan     |       nan     |
|  21 | all     | croston        | 4752 |  76.012 |   0.353 |   1.24  |   nan     |       nan     |
|  21 | all     | sba            | 4752 |  74.911 |   0.348 |   1.224 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4752 |  60.479 |   0.281 |   1     |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4752 |  58.435 |   0.271 |   0.97  |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4752 | nan     | nan     | nan     |    27.824 |         0.627 |
|  21 | all     | lgbm_quantiles | 4752 | nan     | nan     | nan     |    19.881 |         0.762 |
|  28 | all     | seasonal_naive | 4554 |  82.96  |   0.289 |   1.077 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4554 |  82.96  |   0.289 |   1.077 |   nan     |       nan     |
|  28 | all     | croston        | 4554 |  96.504 |   0.337 |   1.229 |   nan     |       nan     |
|  28 | all     | sba            | 4554 |  95.112 |   0.332 |   1.215 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4554 |  80.553 |   0.281 |   1.041 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4554 |  78.245 |   0.273 |   1.017 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4554 | nan     | nan     | nan     |    37.444 |         0.579 |
|  28 | all     | lgbm_quantiles | 4554 | nan     | nan     | nan     |    26.901 |         0.761 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      43711   |       2317.32  |         33631.7 |         7762 |       0.898 |                 0.784 |                        0.754 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      48822.6 |       2173.94  |         37440.7 |         9208 |       0.894 |                 0.771 |                        0.894 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      57254.1 |       2608.41  |         44969.6 |         9676 |       0.899 |                 0.75  |                        0.94  | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      51521.3 |       2543.42  |         39467.9 |         9510 |       0.9   |                 0.775 |                        0.924 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      28058.2 |       3268.6   |         17267.6 |         7522 |       0.904 |                 0.846 |                        0.731 | True              |             0 |               0 |          16.241 |                    0 |
| base        | REF_hindsight          |      25515.6 |       1163.4   |         15162.2 |         9190 |       0.96  |                 0.706 |                        0.893 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |     145662   |        875.057 |        135611   |         9176 |       0.646 |                 0.327 |                        0.891 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |     147463   |        968.939 |        137008   |         9486 |       0.652 |                 0.348 |                        0.921 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |     153738   |       1229.59  |        142458   |        10050 |       0.659 |                 0.379 |                        0.976 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |     148699   |       1137.73  |        137709   |         9852 |       0.657 |                 0.373 |                        0.957 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |     119599   |       1097.09  |        110949   |         7552 |       0.649 |                 0.437 |                        0.733 | True              |             0 |               0 |           6.665 |                    0 |
| constrained | REF_hindsight          |     144593   |        608.018 |        134659   |         9326 |       0.652 |                 0.181 |                        0.906 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      88655.9 |       1925.62  |         79628.2 |         7102 |       0.775 |                 0.599 |                        0.69  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      95782.4 |       1831.69  |         84790.7 |         9160 |       0.772 |                 0.587 |                        0.89  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      98905.4 |       2190.68  |         87020.7 |         9694 |       0.788 |                 0.605 |                        0.942 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |     104149   |       2182.21  |         92052.3 |         9914 |       0.771 |                 0.61  |                        0.963 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      52092.6 |       3647.62  |         41799   |         6646 |       0.782 |                 0.7   |                        0.645 | True              |             0 |               0 |          13.821 |                    0 |
| disrupted   | REF_hindsight          |      38453.6 |       1813.6   |         28910   |         7730 |       0.92  |                 0.691 |                        0.751 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -798.634 |  -960.621 |  -627.227 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -902.427 | -1214.33  |  -574.824 |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |     324.285 |   155.406 |   482.624 |        0     |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |   -1071.71  | -1209.72  |  -935.279 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |   -1119.24  | -1280.28  | -1003.89  |        1     |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     241.323 |    22.638 |   514.276 |        0.015 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |   -1680.38  | -2067.56  | -1351.56  |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |   -2002.15  | -2635.01  | -1478.21  |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |     120.117 |   -77.203 |   309.976 |        0.098 |          26 |       4 |
