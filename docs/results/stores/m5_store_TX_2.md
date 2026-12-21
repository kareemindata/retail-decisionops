# m5_store_TX_2

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  15.059 |   0.27  |   0.972 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  15.794 |   0.283 |   0.988 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  19.475 |   0.349 |   1.235 |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  19.064 |   0.342 |   1.215 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  14.734 |   0.264 |   0.944 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  13.858 |   0.248 |   0.888 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     6.741 |         0.755 |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     4.536 |         0.788 |
|  14 | all     | seasonal_naive | 5000 |  29.692 |   0.266 |   1.019 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  30.087 |   0.269 |   1.01  |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  36.973 |   0.331 |   1.235 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  36.134 |   0.324 |   1.215 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  28.197 |   0.252 |   0.967 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  27.626 |   0.247 |   0.948 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |    12.908 |         0.708 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |     9.172 |         0.755 |
|  21 | all     | seasonal_naive | 4800 |  44.562 |   0.266 |   1.038 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  44.596 |   0.266 |   1.032 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  54.121 |   0.323 |   1.233 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  52.69  |   0.314 |   1.21  |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  42.152 |   0.251 |   0.996 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  41.682 |   0.248 |   0.984 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    19.207 |         0.664 |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |    13.985 |         0.755 |
|  28 | all     | seasonal_naive | 4600 |  59.823 |   0.267 |   1.053 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  59.823 |   0.267 |   1.053 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  71.207 |   0.318 |   1.216 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  69.094 |   0.308 |   1.19  |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  57.111 |   0.255 |   1.019 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  55.569 |   0.248 |   0.996 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    25.739 |         0.628 |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    18.796 |         0.766 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      29576.2 |       2192.4   |       20635.8   |         6748 |       0.931 |                 0.832 |                        0.649 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      32420.4 |       1899.84  |       21306.5   |         9214 |       0.928 |                 0.83  |                        0.886 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      34416.9 |       2388.29  |       22352.6   |         9676 |       0.931 |                 0.824 |                        0.93  | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      28994.9 |       2303.28  |       17123.6   |         9568 |       0.946 |                 0.86  |                        0.92  | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      19239.5 |       2744.87  |        9574.65  |         6920 |       0.952 |                 0.882 |                        0.665 | True              |             0 |               0 |          25.989 |                    9 |
| base        | REF_hindsight          |      11079.9 |        960.422 |         979.459 |         9140 |       0.997 |                 0.994 |                        0.879 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      90692.3 |        831.078 |       80749.2   |         9112 |       0.735 |                 0.406 |                        0.876 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      93532.9 |        879.575 |       83171.4   |         9482 |       0.729 |                 0.445 |                        0.912 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |     103393   |       1152.66  |       92164.4   |        10076 |       0.707 |                 0.453 |                        0.969 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      97706.4 |        992.914 |       86767.5   |         9946 |       0.724 |                 0.459 |                        0.956 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      80858.2 |       1002.68  |       72817.5   |         7038 |       0.713 |                 0.449 |                        0.677 | True              |             0 |               0 |          29.364 |                   20 |
| constrained | REF_hindsight          |      87516.9 |        590.098 |       77602.8   |         9324 |       0.748 |                 0.205 |                        0.897 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      53216.3 |       1920.35  |       45015.9   |         6280 |       0.851 |                 0.698 |                        0.604 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      58658.7 |       1685.92  |       47802.8   |         9170 |       0.84  |                 0.686 |                        0.882 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      59672.2 |       2102.62  |       47931.6   |         9638 |       0.846 |                 0.708 |                        0.927 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      63499.6 |       1991.71  |       51505.9   |        10002 |       0.835 |                 0.711 |                        0.962 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      35424.8 |       3236.45  |       25942.4   |         6246 |       0.853 |                 0.721 |                        0.601 | True              |             0 |               0 |          30.245 |                   10 |
| disrupted   | REF_hindsight          |      14963.3 |       1427.24  |        5836.05  |         7700 |       0.982 |                 0.96  |                        0.74  | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -506.956 |  -671.965 |  -381.227 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -375.207 |  -488.972 |  -310.139 |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |      76.788 |   -75.31  |   206.266 |        0.155 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -487.491 |  -808.345 |    56.281 |        0.959 |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -648.009 |  -998.931 |  -172.879 |        0.996 |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     379.236 |   193.591 |   636.799 |        0     |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |    -893.609 | -1052.71  |  -795.565 |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |   -1079.8   | -1522.84  |  -785.261 |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |      38.981 |  -105.835 |   142.361 |        0.293 |          26 |       4 |
