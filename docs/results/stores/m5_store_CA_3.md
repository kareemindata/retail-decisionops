# m5_store_CA_3

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  21.054 |   0.266 |   0.874 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  21.433 |   0.271 |   0.848 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  23.154 |   0.292 |   0.911 |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  22.782 |   0.288 |   0.9   |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  20.175 |   0.255 |   0.837 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  18.685 |   0.236 |   0.773 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     9.632 |         0.743 |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     6.189 |         0.783 |
|  14 | all     | seasonal_naive | 5000 |  39.065 |   0.246 |   0.863 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  40.195 |   0.253 |   0.856 |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  43.478 |   0.274 |   0.918 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  42.598 |   0.268 |   0.903 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  36.539 |   0.23  |   0.808 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  34.435 |   0.217 |   0.776 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |    18.628 |         0.694 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |    11.565 |         0.77  |
|  21 | all     | seasonal_naive | 4800 |  59.784 |   0.25  |   0.897 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  60.788 |   0.255 |   0.898 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  65.538 |   0.274 |   0.962 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  64.06  |   0.268 |   0.946 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  55.595 |   0.233 |   0.846 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  52.77  |   0.221 |   0.817 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    27.982 |         0.65  |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |    17.593 |         0.77  |
|  28 | all     | seasonal_naive | 4600 |  82.42  |   0.258 |   0.919 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  82.42  |   0.258 |   0.919 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  88.325 |   0.277 |   0.979 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  86.632 |   0.271 |   0.964 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  74.841 |   0.234 |   0.856 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  71.526 |   0.224 |   0.826 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    37.594 |         0.602 |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    23.88  |         0.764 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      31916.9 |        3205.57 |       21929.3   |         6782 |       0.944 |                 0.861 |                        0.652 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      41194.4 |        2640.75 |       29185.7   |         9368 |       0.932 |                 0.845 |                        0.901 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      24305.7 |        4268.47 |       10429.3   |         9608 |       0.978 |                 0.931 |                        0.924 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      21871.2 |        4189.59 |        8629.59  |         9052 |       0.979 |                 0.951 |                        0.87  | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      17341.7 |        4617.49 |        6392.24  |         6332 |       0.979 |                 0.946 |                        0.609 | True              |             0 |               0 |          18.627 |                    1 |
| base        | REF_hindsight          |      11388.1 |        1310.26 |         711.788 |         9366 |       0.998 |                 0.995 |                        0.901 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      71824.1 |        1711.27 |       60974.8   |         9138 |       0.853 |                 0.592 |                        0.879 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      78755.8 |        1719.87 |       67487.9   |         9548 |       0.847 |                 0.62  |                        0.918 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |      95361.3 |        1990.53 |       83206.7   |        10164 |       0.822 |                 0.569 |                        0.977 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      83097   |        1814.3  |       71466.7   |         9816 |       0.841 |                 0.61  |                        0.944 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      53805.5 |        2062.18 |       43589.3   |         8154 |       0.859 |                 0.642 |                        0.784 | True              |             0 |               0 |          25.604 |                   15 |
| constrained | REF_hindsight          |      64607.5 |        1033.96 |       54109.6   |         9464 |       0.871 |                 0.32  |                        0.91  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      65144.1 |        2842.73 |       55945.3   |         6356 |       0.869 |                 0.721 |                        0.611 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      80015   |        2328.44 |       68374.6   |         9312 |       0.85  |                 0.696 |                        0.895 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      53267   |        3771.78 |       39929.2   |         9566 |       0.918 |                 0.821 |                        0.92  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      54302.8 |        3672.12 |       40680.7   |         9950 |       0.911 |                 0.828 |                        0.957 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      34739.8 |        5319.79 |       22754     |         6666 |       0.909 |                 0.812 |                        0.641 | True              |             0 |               0 |          18.825 |                    1 |
| disrupted   | REF_hindsight          |      16002.1 |        2154.14 |        5985.92  |         7862 |       0.987 |                 0.971 |                        0.756 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -917.411 | -1229.64  |  -733.397 |            1 |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -174.21  |  -224.801 |  -125.275 |            1 |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |    -649.565 |  -884.43  |  -510.943 |            1 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -959.625 | -1247.76  |  -758.744 |            1 |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |   -1126.59  | -1461.02  |  -897.648 |            1 |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     638.673 |   391.254 |   971.892 |            0 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |   -1741.36  | -2307.28  | -1435.66  |            1 |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |    -752.425 | -1080.96  |  -562.278 |            1 |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |   -1028.77  | -1320.52  |  -855.642 |            1 |          26 |       4 |
