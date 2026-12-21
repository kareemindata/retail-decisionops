# m5_store_CA_2

- version 0.1.0, 199 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5174 |  13.144 |   0.291 |   1.107 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5174 |  12.566 |   0.278 |   1.037 |   nan     |       nan     |
|   7 | all     | croston        | 5174 |  15.313 |   0.339 |   1.235 |   nan     |       nan     |
|   7 | all     | sba            | 5174 |  14.948 |   0.331 |   1.21  |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5174 |  12.44  |   0.275 |   1.026 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5174 |  11.668 |   0.258 |   0.972 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5174 | nan     | nan     | nan     |     5.159 |         0.76  |
|   7 | all     | lgbm_quantiles | 5174 | nan     | nan     | nan     |     3.884 |         0.781 |
|  14 | all     | seasonal_naive | 4975 |  22.509 |   0.249 |   1.069 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 4975 |  22.797 |   0.252 |   1.059 |   nan     |       nan     |
|  14 | all     | croston        | 4975 |  27.687 |   0.306 |   1.245 |   nan     |       nan     |
|  14 | all     | sba            | 4975 |  26.93  |   0.298 |   1.221 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 4975 |  21.867 |   0.242 |   1.018 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 4975 |  20.933 |   0.231 |   0.986 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 4975 | nan     | nan     | nan     |     9.62  |         0.713 |
|  14 | all     | lgbm_quantiles | 4975 | nan     | nan     | nan     |     7.005 |         0.788 |
|  21 | all     | seasonal_naive | 4776 |  33.438 |   0.247 |   1.069 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4776 |  33.743 |   0.249 |   1.068 |   nan     |       nan     |
|  21 | all     | croston        | 4776 |  40.281 |   0.297 |   1.233 |   nan     |       nan     |
|  21 | all     | sba            | 4776 |  39.109 |   0.288 |   1.206 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4776 |  32.627 |   0.241 |   1.023 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4776 |  31.422 |   0.232 |   1.006 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4776 | nan     | nan     | nan     |    14.229 |         0.673 |
|  21 | all     | lgbm_quantiles | 4776 | nan     | nan     | nan     |    10.477 |         0.765 |
|  28 | all     | seasonal_naive | 4577 |  45.009 |   0.249 |   1.053 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4577 |  45.009 |   0.249 |   1.053 |   nan     |       nan     |
|  28 | all     | croston        | 4577 |  52.768 |   0.292 |   1.199 |   nan     |       nan     |
|  28 | all     | sba            | 4577 |  51.074 |   0.282 |   1.168 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4577 |  44.076 |   0.244 |   1.008 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4577 |  41.87  |   0.231 |   0.981 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4577 | nan     | nan     | nan     |    18.885 |         0.635 |
|  28 | all     | lgbm_quantiles | 4577 | nan     | nan     | nan     |    14.088 |         0.766 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      30507.1 |       1246.77  |        20510.3  |         8750 |       0.911 |                 0.74  |                        0.846 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      33515.2 |       1179.92  |        22785.3  |         9550 |       0.906 |                 0.757 |                        0.923 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      40750   |       1251.16  |        29492.9  |        10006 |       0.884 |                 0.687 |                        0.967 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      34440.8 |       1240.88  |        23363.9  |         9836 |       0.907 |                 0.748 |                        0.951 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      21400   |       1573.4   |        12284.6  |         7542 |       0.917 |                 0.781 |                        0.729 | True              |             0 |               0 |          28.908 |                   18 |
| base        | REF_hindsight          |      17484.4 |        667.485 |         7326.93 |         9490 |       0.97  |                 0.594 |                        0.917 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |     105267   |        382.738 |        95342.1  |         9542 |       0.602 |                 0.229 |                        0.922 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |     106400   |        409.854 |        96214.5  |         9776 |       0.606 |                 0.256 |                        0.945 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |     107221   |        488.109 |        96486.7  |        10246 |       0.61  |                 0.279 |                        0.99  | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |     106811   |        429.833 |        96281.1  |        10100 |       0.606 |                 0.28  |                        0.976 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      85172.2 |        531.544 |        78264.6  |         6376 |       0.601 |                 0.328 |                        0.616 | True              |             0 |               0 |          18.925 |                    3 |
| constrained | REF_hindsight          |     103858   |        264.836 |        94023.6  |         9570 |       0.607 |                 0.122 |                        0.925 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      53836.3 |       1073.6   |        44346.7  |         8416 |       0.813 |                 0.578 |                        0.813 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      58599.1 |       1012.17  |        48042.9  |         9544 |       0.804 |                 0.609 |                        0.922 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      64184.4 |       1085.24  |        53073.2  |        10026 |       0.79  |                 0.571 |                        0.969 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      63452.7 |       1117.27  |        52205.4  |        10130 |       0.791 |                 0.596 |                        0.979 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      35620.9 |       1968.42  |        27248.5  |         6404 |       0.805 |                 0.646 |                        0.619 | True              |             0 |               0 |          28.452 |                   10 |
| disrupted   | REF_hindsight          |      27205.6 |        977.211 |        18054.4  |         8174 |       0.926 |                 0.623 |                        0.79  | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -465.972 |  -545.685 |  -373.654 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -501.57  |  -586.982 |  -414.198 |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |     278.262 |   228.122 |   369.329 |        0     |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -816.47  |  -897.712 |  -722.254 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -832.259 |  -926.438 |  -729.598 |        1     |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |      31.554 |   -56.062 |   113.544 |        0.292 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |    -883.778 | -1153.16  |  -616.45  |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |   -1070.45  | -1340.7   |  -810.352 |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |     214.819 |   150.84  |   340.458 |        0     |          26 |       4 |
