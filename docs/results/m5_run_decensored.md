# m5_run_decensored

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5200 |  14.896 |   0.27  |   0.933 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5200 |  13.986 |   0.254 |   0.858 |   nan     |       nan     |
|   7 | all     | croston        | 5200 |  18.774 |   0.34  |   1.16  |   nan     |       nan     |
|   7 | all     | sba            | 5200 |  18.32  |   0.332 |   1.132 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5200 |  14.218 |   0.258 |   0.897 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5200 |  13.067 |   0.237 |   0.813 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5200 | nan     | nan     | nan     |     6.133 |         0.754 |
|   7 | all     | lgbm_quantiles | 5200 | nan     | nan     | nan     |     4.316 |         0.781 |
|  14 | all     | seasonal_naive | 5000 |  25.481 |   0.231 |   0.898 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 5000 |  25.189 |   0.228 |   0.869 |   nan     |       nan     |
|  14 | all     | croston        | 5000 |  34.144 |   0.309 |   1.164 |   nan     |       nan     |
|  14 | all     | sba            | 5000 |  33.244 |   0.301 |   1.132 |   nan     |       nan     |
|  14 | all     | lgbm_point     | 5000 |  24.109 |   0.219 |   0.856 |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 5000 |  22.781 |   0.206 |   0.809 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 5000 | nan     | nan     | nan     |    11.333 |         0.719 |
|  14 | all     | lgbm_quantiles | 5000 | nan     | nan     | nan     |     7.629 |         0.777 |
|  21 | all     | seasonal_naive | 4800 |  36.53  |   0.221 |   0.9   |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4800 |  36.571 |   0.221 |   0.887 |   nan     |       nan     |
|  21 | all     | croston        | 4800 |  49.206 |   0.298 |   1.175 |   nan     |       nan     |
|  21 | all     | sba            | 4800 |  47.9   |   0.29  |   1.142 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4800 |  35.365 |   0.214 |   0.874 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4800 |  33.966 |   0.205 |   0.853 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4800 | nan     | nan     | nan     |    16.66  |         0.675 |
|  21 | all     | lgbm_quantiles | 4800 | nan     | nan     | nan     |    11.244 |         0.756 |
|  28 | all     | seasonal_naive | 4600 |  48.946 |   0.222 |   0.899 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4600 |  48.946 |   0.222 |   0.899 |   nan     |       nan     |
|  28 | all     | croston        | 4600 |  64.494 |   0.293 |   1.161 |   nan     |       nan     |
|  28 | all     | sba            | 4600 |  62.815 |   0.285 |   1.128 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4600 |  47.3   |   0.215 |   0.882 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4600 |  44.111 |   0.2   |   0.837 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4600 | nan     | nan     | nan     |    22.148 |         0.642 |
|  28 | all     | lgbm_quantiles | 4600 | nan     | nan     | nan     |    14.877 |         0.763 |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      22519.2 |       2233.93  |        13725.3  |         6560 |       0.952 |                 0.864 |                        0.631 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      27936.2 |       1849.45  |        16900.8  |         9186 |       0.946 |                 0.862 |                        0.883 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      20895.2 |       2730.36  |         8690.88 |         9474 |       0.974 |                 0.928 |                        0.911 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      18077.2 |       2672.26  |         6128.9  |         9276 |       0.98  |                 0.947 |                        0.892 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      14214   |       3086.29  |         4789.71 |         6338 |       0.977 |                 0.935 |                        0.609 | True              |             0 |               0 |          20.463 |                    2 |
| base        | REF_hindsight          |      11063.9 |        932.624 |         1035.32 |         9096 |       0.996 |                 0.994 |                        0.875 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      61029.1 |       1063.57  |        50925.5  |         9040 |       0.83  |                 0.542 |                        0.869 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      67525.4 |       1033.52  |        57139.8  |         9352 |       0.819 |                 0.551 |                        0.899 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |      77297.1 |       1219.03  |        66220    |         9858 |       0.793 |                 0.527 |                        0.948 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      69903.8 |       1139.62  |        59054.2  |         9710 |       0.812 |                 0.553 |                        0.934 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      46333.2 |       1342.88  |        37368.3  |         7622 |       0.829 |                 0.613 |                        0.733 | True              |             0 |               0 |          30.107 |                   22 |
| constrained | REF_hindsight          |      54633.4 |        708.662 |        44694.7  |         9230 |       0.852 |                 0.282 |                        0.888 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      46420.8 |       1972.33  |        38356.4  |         6092 |       0.872 |                 0.722 |                        0.586 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      53371.7 |       1632.63  |        42623.1  |         9116 |       0.862 |                 0.709 |                        0.877 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      42067.7 |       2403.71  |        30204    |         9460 |       0.906 |                 0.802 |                        0.91  | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      41864.3 |       2364.73  |        29679.6  |         9820 |       0.907 |                 0.808 |                        0.944 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      26840.3 |       3591.99  |        16818.3  |         6430 |       0.895 |                 0.791 |                        0.618 | True              |             0 |               0 |          26.898 |                   10 |
| disrupted   | REF_hindsight          |      13894.8 |       1425.41  |         4861.43 |         7608 |       0.985 |                 0.967 |                        0.732 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -527.778 |  -628.878 |  -415.865 |            1 |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -148.583 |  -178.748 |  -114.875 |            1 |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |    -270.807 |  -356.825 |  -170.131 |            1 |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -815.082 | -1052.25  |  -628.955 |            1 |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -906.561 | -1211.46  |  -701.045 |            1 |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |     375.834 |   284.881 |   500.748 |            0 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |   -1020.44  | -1189.8   |  -844.441 |            1 |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |    -577.846 |  -714.187 |  -443.029 |            1 |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |    -434.768 |  -583.061 |  -246     |            1 |          26 |       4 |
