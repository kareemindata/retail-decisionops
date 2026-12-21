# m5_store_WI_1

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  12.534 |   0.306 |   1.063 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  12.001 |   0.293 |   0.994 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  15.948 |   0.39  |   1.329 |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  15.495 |   0.379 |   1.294 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  11.698 |   0.286 |   0.989 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  10.8   |   0.264 |   0.91  |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     5.002 |         0.764 |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     3.565 |         0.788 |
|  14 | all     | seasonal_naive | 5000 |  21.799 |   0.266 |   1.037 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  21.762 |   0.266 |   1.019 |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  28.989 |   0.354 |   1.326 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  28.084 |   0.343 |   1.286 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  20.797 |   0.254 |   0.986 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  19.77  |   0.241 |   0.941 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |     9.33  |         0.711 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |     6.506 |         0.77  |
|  21 | all     | seasonal_naive | 4800 |  32.16  |   0.262 |   1.058 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  32.318 |   0.263 |   1.051 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  41.992 |   0.342 |   1.303 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  40.496 |   0.33  |   1.259 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  30.656 |   0.25  |   1.003 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  29.553 |   0.241 |   0.97  |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    13.769 |         0.666 |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |     9.699 |         0.761 |
|  28 | all     | seasonal_naive | 4600 |  43.488 |   0.266 |   1.077 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  43.488 |   0.266 |   1.077 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  54.815 |   0.335 |   1.281 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  52.777 |   0.322 |   1.237 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  40.739 |   0.249 |   1.006 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  38.93  |   0.238 |   0.971 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    18.264 |         0.632 |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    12.837 |         0.773 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      19443.1 |       1479.41  |       10931.7   |         7032 |       0.939 |                 0.845 |                        0.676 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      22682.3 |       1315.95  |       12138.3   |         9228 |       0.94  |                 0.859 |                        0.887 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      24768.1 |       1400.2   |       13613.9   |         9754 |       0.936 |                 0.825 |                        0.938 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      20940.8 |       1392.1   |        9908.74  |         9640 |       0.95  |                 0.865 |                        0.927 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      14451.1 |       1728.8   |        5802.28  |         6920 |       0.952 |                 0.872 |                        0.665 | True              |             0 |               0 |          20.671 |                    7 |
| base        | REF_hindsight          |      10215.8 |        586.028 |         459.735 |         9170 |       0.998 |                 0.992 |                        0.882 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      64653.1 |        514.931 |       54900.2   |         9238 |       0.716 |                 0.37  |                        0.888 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      66418.3 |        537.438 |       56354.8   |         9526 |       0.723 |                 0.402 |                        0.916 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |      68655.6 |        637.978 |       57905.6   |        10112 |       0.721 |                 0.418 |                        0.972 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      66684.5 |        584.329 |       56142.2   |         9958 |       0.724 |                 0.418 |                        0.958 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      52236.2 |        620.043 |       44966.2   |         6650 |       0.7   |                 0.435 |                        0.639 | True              |             0 |               0 |          18.804 |                    0 |
| constrained | REF_hindsight          |      63329.4 |        333.227 |       53600.2   |         9396 |       0.727 |                 0.187 |                        0.903 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      35395.7 |       1295.25  |       27598.4   |         6502 |       0.854 |                 0.694 |                        0.625 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      38659.7 |       1151.85  |       28343.9   |         9164 |       0.86  |                 0.713 |                        0.881 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      41340.9 |       1233.19  |       30359.7   |         9748 |       0.855 |                 0.7   |                        0.937 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      42093.2 |       1224.17  |       30783     |        10086 |       0.85  |                 0.697 |                        0.97  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      23608.6 |       2186.89  |       15853.8   |         5568 |       0.84  |                 0.723 |                        0.535 | True              |             0 |               0 |          12.331 |                    1 |
| disrupted   | REF_hindsight          |      13131.8 |        919.298 |        4458.49  |         7754 |       0.978 |                 0.907 |                        0.746 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |   ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|---------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -316.585 | -366.622 |  -263.758 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -249.606 | -290.441 |  -224.039 |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |      80.224 |   16.19  |   148.705 |        0.007 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -545.464 | -630.919 |  -467.263 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -555.702 | -660.978 |  -466.807 |        1     |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |      86.049 |    4.247 |   180.878 |        0.021 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |    -578.887 | -687.387 |  -515.233 |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |    -710.945 | -848.925 |  -636.478 |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |     103.123 |   52.565 |   159.414 |        0     |          26 |       4 |
