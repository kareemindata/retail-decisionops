# m5_store_TX_1

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  13.13  |   0.297 |   0.962 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  13.094 |   0.296 |   0.933 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  16.058 |   0.363 |   1.212 |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  15.782 |   0.356 |   1.193 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  12.631 |   0.285 |   0.915 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  12.006 |   0.271 |   0.877 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     5.735 |         0.747 |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     3.941 |         0.767 |
|  14 | all     | seasonal_naive | 5000 |  24.115 |   0.273 |   0.924 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  23.821 |   0.269 |   0.903 |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  29.681 |   0.336 |   1.164 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  29.149 |   0.33  |   1.148 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  22.764 |   0.257 |   0.871 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  22.249 |   0.252 |   0.86  |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |    10.926 |         0.702 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |     7.525 |         0.755 |
|  21 | all     | seasonal_naive | 4800 |  35.437 |   0.267 |   0.948 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  35.077 |   0.265 |   0.938 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  43.292 |   0.327 |   1.183 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  42.412 |   0.32  |   1.161 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  34.233 |   0.258 |   0.916 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  33.573 |   0.253 |   0.901 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    16.259 |         0.653 |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |    11.422 |         0.745 |
|  28 | all     | seasonal_naive | 4600 |  47.12  |   0.267 |   0.975 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  47.12  |   0.267 |   0.975 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  56.782 |   0.321 |   1.186 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  55.716 |   0.315 |   1.165 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  44.929 |   0.254 |   0.928 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  44.778 |   0.253 |   0.918 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    21.857 |         0.61  |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    15.301 |         0.748 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      24735.2 |       1722.1   |        16417.1  |         6596 |       0.926 |                 0.828 |                        0.634 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      29285.5 |       1455.18  |        18682.3  |         9148 |       0.918 |                 0.825 |                        0.88  | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      26846.1 |       1904.64  |        15435.5  |         9506 |       0.934 |                 0.853 |                        0.914 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      23751   |       1886.23  |        12556.7  |         9308 |       0.944 |                 0.888 |                        0.895 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      15990.5 |       2214.47  |         7354.07 |         6422 |       0.954 |                 0.89  |                        0.618 | True              |             0 |               0 |          23.262 |                    9 |
| base        | REF_hindsight          |      11045.3 |        743.425 |         1161.88 |         9140 |       0.995 |                 0.994 |                        0.879 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      63533.8 |        749.391 |        53770.4  |         9014 |       0.762 |                 0.469 |                        0.867 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      66000.7 |        757.579 |        55771.1  |         9472 |       0.757 |                 0.505 |                        0.911 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |      74615.3 |        907.392 |        63791.9  |         9916 |       0.727 |                 0.501 |                        0.953 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      69689.3 |        854.248 |        59045.1  |         9790 |       0.746 |                 0.518 |                        0.941 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      56553.5 |        968.875 |        48708.6  |         6876 |       0.748 |                 0.541 |                        0.661 | True              |             0 |               0 |          30.657 |                   22 |
| constrained | REF_hindsight          |      60113.4 |        487.972 |        50293.4  |         9332 |       0.779 |                 0.233 |                        0.897 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      43026.2 |       1490.88  |        35431.3  |         6104 |       0.841 |                 0.691 |                        0.587 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      48308.5 |       1282.77  |        37957.8  |         9068 |       0.831 |                 0.691 |                        0.872 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      44689.3 |       1680.63  |        33528.7  |         9480 |       0.853 |                 0.736 |                        0.912 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      48828.9 |       1646.9   |        37340    |         9842 |       0.836 |                 0.735 |                        0.946 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      28614.9 |       2595.53  |        20103.4  |         5916 |       0.862 |                 0.758 |                        0.569 | True              |             0 |               0 |          29.299 |                   10 |
| disrupted   | REF_hindsight          |      13037.6 |       1119.02  |         4238.62 |         7680 |       0.98  |                 0.968 |                        0.738 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |   ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|---------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -511.345 | -612.655 |  -412.725 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -298.478 | -370.705 |  -234.332 |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |     -93.823 | -182.167 |   -23.524 |        0.995 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -363.353 | -627.227 |   110.818 |        0.927 |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -505.224 | -831.388 |   -65.573 |        0.988 |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     331.331 |  198.671 |   519.938 |        0     |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |    -757.446 | -890.752 |  -669.491 |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |    -777.459 | -988.781 |  -605.945 |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |    -139.201 | -242.593 |   -61.168 |        1     |          26 |       4 |
