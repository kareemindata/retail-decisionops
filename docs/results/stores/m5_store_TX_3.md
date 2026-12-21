# m5_store_TX_3

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  14.668 |   0.278 |   1.035 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  14.605 |   0.277 |   1.006 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  18.305 |   0.347 |   1.278 |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  18.033 |   0.342 |   1.267 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  14.143 |   0.268 |   0.973 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  13.16  |   0.25  |   0.91  |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     6.394 |         0.74  |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     4.324 |         0.784 |
|  14 | all     | seasonal_naive | 5000 |  26.998 |   0.256 |   1.01  |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  26.972 |   0.256 |   0.99  |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  34.105 |   0.324 |   1.247 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  33.517 |   0.318 |   1.241 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  26.034 |   0.247 |   0.963 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  24.887 |   0.236 |   0.923 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |    12.202 |         0.684 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |     8.289 |         0.762 |
|  21 | all     | seasonal_naive | 4800 |  39.371 |   0.249 |   1.006 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  39.745 |   0.252 |   1.008 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  49.434 |   0.313 |   1.234 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  48.561 |   0.308 |   1.227 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  38.273 |   0.242 |   0.975 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  37.444 |   0.237 |   0.954 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    18.189 |         0.636 |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |    12.422 |         0.771 |
|  28 | all     | seasonal_naive | 4600 |  53.09  |   0.252 |   1.039 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  53.09  |   0.252 |   1.039 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  64.547 |   0.307 |   1.224 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  63.262 |   0.301 |   1.218 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  51.718 |   0.246 |   0.996 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  49.702 |   0.236 |   0.974 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    24.381 |         0.596 |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    16.653 |         0.767 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      26828.7 |       2772.53  |        17212.1  |         6844 |       0.939 |                 0.843 |                        0.658 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      33213.4 |       2257.31  |        21824.1  |         9132 |       0.93  |                 0.834 |                        0.878 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      35618.7 |       2639.02  |        23393.7  |         9586 |       0.946 |                 0.861 |                        0.922 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      29825.4 |       2756.2   |        17675.2  |         9394 |       0.951 |                 0.872 |                        0.903 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      20297.7 |       3463.43  |         9828.3  |         7006 |       0.96  |                 0.892 |                        0.674 | True              |             0 |               0 |          18.798 |                    3 |
| base        | REF_hindsight          |      14286   |       1160.41  |         4027.55 |         9098 |       0.989 |                 0.873 |                        0.875 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |     142608   |        713.243 |       132763    |         9132 |       0.653 |                 0.301 |                        0.878 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |     143677   |        816.651 |       133420    |         9440 |       0.664 |                 0.349 |                        0.908 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |     147110   |       1075.28  |       135890    |        10144 |       0.695 |                 0.413 |                        0.975 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |     145382   |        966.385 |       134538    |         9878 |       0.677 |                 0.386 |                        0.95  | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |     117251   |        928.941 |       109540    |         6782 |       0.622 |                 0.387 |                        0.652 | True              |             0 |               0 |           4.71  |                    0 |
| constrained | REF_hindsight          |     138965   |        562.707 |       129134    |         9268 |       0.669 |                 0.173 |                        0.891 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      59484.1 |       2378.88  |        50895.2  |         6210 |       0.858 |                 0.705 |                        0.597 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      70965.9 |       1960.38  |        59961.5  |         9044 |       0.841 |                 0.69  |                        0.87  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      72311.7 |       2338.04  |        60379.7  |         9594 |       0.869 |                 0.74  |                        0.922 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      77857.7 |       2428.04  |        65539.7  |         9890 |       0.847 |                 0.725 |                        0.951 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      39837.8 |       4546.85  |        28922.9  |         6368 |       0.859 |                 0.72  |                        0.612 | True              |             0 |               0 |          13.748 |                    0 |
| disrupted   | REF_hindsight          |      28141.3 |       1770.95  |        18568.3  |         7802 |       0.956 |                 0.79  |                        0.75  | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -496.756 |  -645.865 |  -331.725 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -366.447 |  -475.874 |  -244.707 |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |      92.511 |    10.603 |   208.046 |        0.013 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |   -1016.4   | -1131.04  |  -913.002 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |   -1081.98  | -1231.55  |  -944.497 |        1     |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     132.019 |    15.564 |   286.64  |        0.009 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |   -1197.24  | -1576.39  |  -955.192 |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |   -1462.31  | -2009.89  | -1098.91  |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |      51.762 |   -84.122 |   255.581 |        0.185 |          26 |       4 |
