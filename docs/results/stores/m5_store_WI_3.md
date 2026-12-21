# m5_store_WI_3

- version 0.1.0, 198 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5148 |  16.521 |   0.294 |   1.071 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5148 |  15.989 |   0.284 |   1.014 |   nan     |       nan     |
|   7 | all     | croston        | 5148 |  21.26  |   0.378 |   1.346 |   nan     |       nan     |
|   7 | all     | sba            | 5148 |  20.745 |   0.369 |   1.32  |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5148 |  15.426 |   0.274 |   0.993 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5148 |  14.247 |   0.253 |   0.911 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5148 | nan     | nan     | nan     |     6.825 |         0.762 |
|   7 | all     | lgbm_quantiles | 5148 | nan     | nan     | nan     |     4.686 |         0.772 |
|  14 | all     | seasonal_naive | 4950 |  30.718 |   0.272 |   1.028 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 4950 |  29.029 |   0.257 |   0.957 |   nan     |       nan     |
|  14 | all     | croston        | 4950 |  39.298 |   0.348 |   1.264 |   nan     |       nan     |
|  14 | all     | sba            | 4950 |  38.266 |   0.339 |   1.238 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 4950 |  27.887 |   0.247 |   0.938 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 4950 |  26.918 |   0.239 |   0.896 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 4950 | nan     | nan     | nan     |    12.756 |         0.714 |
|  14 | all     | lgbm_quantiles | 4950 | nan     | nan     | nan     |     8.968 |         0.768 |
|  21 | all     | seasonal_naive | 4752 |  42.596 |   0.252 |   1.026 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4752 |  42.536 |   0.252 |   1.013 |   nan     |       nan     |
|  21 | all     | croston        | 4752 |  56.521 |   0.334 |   1.281 |   nan     |       nan     |
|  21 | all     | sba            | 4752 |  54.794 |   0.324 |   1.254 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4752 |  41.44  |   0.245 |   0.978 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4752 |  40.022 |   0.237 |   0.951 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4752 | nan     | nan     | nan     |    18.81  |         0.657 |
|  21 | all     | lgbm_quantiles | 4752 | nan     | nan     | nan     |    13.482 |         0.758 |
|  28 | all     | seasonal_naive | 4554 |  56.871 |   0.253 |   1.033 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4554 |  56.871 |   0.253 |   1.033 |   nan     |       nan     |
|  28 | all     | croston        | 4554 |  72.911 |   0.324 |   1.244 |   nan     |       nan     |
|  28 | all     | sba            | 4554 |  70.545 |   0.313 |   1.216 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4554 |  55.475 |   0.246 |   0.99  |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4554 |  54.087 |   0.24  |   0.967 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4554 | nan     | nan     | nan     |    25.208 |         0.611 |
|  28 | all     | lgbm_quantiles | 4554 | nan     | nan     | nan     |    18.382 |         0.764 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      31118.1 |       1712.97  |        21419.1  |         7986 |       0.922 |                 0.789 |                        0.776 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      33389.5 |       1659.87  |        22653.6  |         9076 |       0.918 |                 0.803 |                        0.882 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      44220.9 |       1768.72  |        32792.2  |         9660 |       0.887 |                 0.721 |                        0.938 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      40279.5 |       1729.52  |        29071.9  |         9478 |       0.897 |                 0.764 |                        0.921 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      22461.7 |       2181.5   |        12996.2  |         7284 |       0.917 |                 0.814 |                        0.707 | True              |             0 |               0 |          17.501 |                    1 |
| base        | REF_hindsight          |      13841.1 |        871.207 |         3983.94 |         8986 |       0.984 |                 0.845 |                        0.873 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |     107933   |        600.014 |        98220.7  |         9112 |       0.658 |                 0.311 |                        0.885 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |     109358   |        653.817 |        99354.6  |         9350 |       0.656 |                 0.342 |                        0.908 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |     115415   |        827.119 |       104629    |         9958 |       0.641 |                 0.348 |                        0.967 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |     111026   |        781.36  |       100512    |         9732 |       0.651 |                 0.358 |                        0.945 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      87279   |        769.791 |        79647.2  |         6862 |       0.649 |                 0.425 |                        0.666 | True              |             0 |               0 |          12.393 |                    0 |
| constrained | REF_hindsight          |     105969   |        420.797 |        96400.6  |         9148 |       0.66  |                 0.174 |                        0.889 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      63907.2 |       1431.32  |        55147.9  |         7328 |       0.803 |                 0.602 |                        0.712 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      67966.3 |       1386.46  |        57553.9  |         9026 |       0.798 |                 0.612 |                        0.877 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      76829.1 |       1502.59  |        65654.5  |         9672 |       0.773 |                 0.574 |                        0.939 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      80599.2 |       1537.48  |        69219.8  |         9842 |       0.759 |                 0.585 |                        0.956 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      43503.9 |       2448.88  |        34963    |         6092 |       0.785 |                 0.644 |                        0.592 | True              |             0 |               0 |          14.122 |                    0 |
| disrupted   | REF_hindsight          |      35268.1 |       1281.34  |        26522.8  |         7464 |       0.904 |                 0.721 |                        0.725 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -420.298 |  -518.865 |  -329.137 |            1 |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -685.299 |  -811.811 |  -552.947 |            1 |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |     416.594 |   356.127 |   506.994 |            0 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -849.211 |  -934.739 |  -748.276 |            1 |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -913.341 | -1028.58  |  -799.338 |            1 |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     232.927 |    97.716 |   446.309 |            0 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |    -940.864 | -1197.94  |  -749.222 |            1 |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |   -1426.75  | -1718.08  | -1177.41  |            1 |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |     340.878 |   287.675 |   446.173 |            0 |          26 |       4 |
