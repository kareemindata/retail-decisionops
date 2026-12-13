# m5_run

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  15.492 |   0.287 |   0.916 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  14.837 |   0.275 |   0.856 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  19.384 |   0.359 |   1.118 |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  18.915 |   0.35  |   1.091 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  14.639 |   0.271 |   0.871 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  13.762 |   0.255 |   0.81  |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     6.221 |         0.758 |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     4.513 |         0.772 |
|  14 | all     | seasonal_naive | 5000 |  26.897 |   0.249 |   0.872 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  26.815 |   0.248 |   0.855 |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  35.218 |   0.326 |   1.093 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  34.269 |   0.317 |   1.063 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  25.546 |   0.237 |   0.837 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  24.871 |   0.23  |   0.81  |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |    11.48  |         0.723 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |     8.145 |         0.767 |
|  21 | all     | seasonal_naive | 4800 |  38.814 |   0.24  |   0.876 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  38.896 |   0.24  |   0.868 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  50.611 |   0.313 |   1.092 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  49.248 |   0.304 |   1.061 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  37.572 |   0.232 |   0.853 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  36.749 |   0.227 |   0.833 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    16.837 |         0.676 |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |    12.027 |         0.736 |
|  28 | all     | seasonal_naive | 4600 |  51.801 |   0.24  |   0.877 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  51.801 |   0.24  |   0.877 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  66.118 |   0.306 |   1.078 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  64.348 |   0.298 |   1.047 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  50.261 |   0.233 |   0.86  |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  48.301 |   0.224 |   0.827 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    22.243 |         0.643 |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    15.914 |         0.748 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      23516.8 |       2217.35  |        14921.5  |         6378 |       0.947 |                 0.857 |                        0.613 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      28169.1 |       1861.61  |        17303.5  |         9004 |       0.943 |                 0.858 |                        0.866 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      22467.5 |       2661.04  |        10458.4  |         9348 |       0.968 |                 0.911 |                        0.899 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      19099.4 |       2568.76  |         7308.69 |         9222 |       0.976 |                 0.938 |                        0.887 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      14480.9 |       2990.7   |         5180.15 |         6310 |       0.973 |                 0.929 |                        0.607 | True              |             0 |               0 |          10.863 |                    0 |
| base        | P5_cvar_milp_l0.5      |      14949.4 |       3042.86  |         4934.59 |         6972 |       0.974 |                 0.932 |                        0.67  | True              |             0 |               0 |          28.362 |                   19 |
| base        | REF_hindsight          |      11062.1 |        927.436 |         1146.68 |         8988 |       0.996 |                 0.994 |                        0.864 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      63666.2 |       1050.77  |        53753.4  |         8862 |       0.817 |                 0.531 |                        0.852 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      70751.1 |       1013.62  |        60455.5  |         9282 |       0.803 |                 0.538 |                        0.892 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |      80566.3 |       1211.77  |        69514.5  |         9840 |       0.777 |                 0.523 |                        0.946 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      74531.4 |       1119.5   |        63673.9  |         9738 |       0.792 |                 0.537 |                        0.936 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      47878   |       1318.9   |        39271.1  |         7288 |       0.818 |                 0.596 |                        0.701 | True              |             0 |               0 |          20.268 |                    1 |
| constrained | P5_cvar_milp_l0.5      |      47318.3 |       1347.84  |        38630.4  |         7340 |       0.817 |                 0.612 |                        0.706 | True              |             0 |               0 |          21.046 |                    3 |
| constrained | REF_hindsight          |      56739.7 |        697.552 |        46890.1  |         9152 |       0.841 |                 0.295 |                        0.88  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      47216.3 |       1964.78  |        39329.5  |         5922 |       0.866 |                 0.721 |                        0.569 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      53077.4 |       1647.99  |        42497.4  |         8932 |       0.859 |                 0.711 |                        0.859 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      43956.3 |       2346.02  |        32260.3  |         9350 |       0.897 |                 0.788 |                        0.899 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      45870.7 |       2293.24  |        33749.4  |         9828 |       0.892 |                 0.787 |                        0.945 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      26819.1 |       3531.76  |        17395.3  |         5892 |       0.887 |                 0.783 |                        0.567 | True              |             0 |               0 |          10.059 |                    0 |
| disrupted   | P5_cvar_milp_l0.5      |      29982.7 |       4089.78  |        20041    |         5852 |       0.855 |                 0.762 |                        0.563 | True              |             0 |               0 |          12.53  |                    0 |
| disrupted   | REF_hindsight          |      13984   |       1409.12  |         5068.88 |         7506 |       0.984 |                 0.967 |                        0.722 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -526.471 |  -636.837 |  -404.074 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -177.638 |  -212.789 |  -143.01  |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |    -219.294 |  -321.099 |   -95.21  |        1     |          26 |       4 |
| base        | P5_cvar_milp_l0.5   | P4_saa_milp            |      18.023 |     1.835 |    27.811 |        0.012 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -879.734 | -1115.65  |  -695.529 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |   -1025.13  | -1352.32  |  -775.937 |        1     |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     377.506 |   288.907 |   501.217 |        0     |          26 |       4 |
| constrained | P5_cvar_milp_l0.5   | P4_saa_milp            |     -21.53  |   -49.795 |    16.719 |        0.813 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |   -1009.93  | -1201.97  |  -792.875 |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |    -732.753 |  -906.891 |  -571.311 |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |    -350.811 |  -513.664 |  -161.288 |        0.999 |          26 |       4 |
| disrupted   | P5_cvar_milp_l0.5   | P4_saa_milp            |     121.679 |    94.135 |   182.213 |        0     |          26 |       4 |
