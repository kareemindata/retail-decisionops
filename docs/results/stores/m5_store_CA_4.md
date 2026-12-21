# m5_store_CA_4

- version 0.1.0, 199 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'base': '9d1dc37a1b9f', 'constrained': 'f5f46bb1ffd9', 'disrupted': '2e0e15baf0b4'}`

## Forecast quality (all SKUs)

|   h | class   | model          |    n |     MAE |    WAPE |    MASE |   pinball |   coverage_80 |
|----:|:--------|:---------------|-----:|--------:|--------:|--------:|----------:|--------------:|
|   7 | all     | seasonal_naive | 5174 |   9.573 |   0.336 |   0.943 |   nan     |       nan     |
|   7 | all     | moving_avg_28  | 5174 |   8.702 |   0.306 |   0.848 |   nan     |       nan     |
|   7 | all     | croston        | 5174 |  10.852 |   0.381 |   1.092 |   nan     |       nan     |
|   7 | all     | sba            | 5174 |  10.646 |   0.374 |   1.072 |   nan     |       nan     |
|   7 | all     | lgbm_point     | 5174 |   8.53  |   0.3   |   0.848 |   nan     |       nan     |
|   7 | all     | lgbm_q0.5      | 5174 |   8.154 |   0.287 |   0.804 |   nan     |       nan     |
|   7 | all     | emp_quantiles  | 5174 | nan     | nan     | nan     |     3.441 |         0.776 |
|   7 | all     | lgbm_quantiles | 5174 | nan     | nan     | nan     |     2.65  |         0.784 |
|  14 | all     | seasonal_naive | 4975 |  15.846 |   0.279 |   0.925 |   nan     |       nan     |
|  14 | all     | moving_avg_28  | 4975 |  15.162 |   0.267 |   0.866 |   nan     |       nan     |
|  14 | all     | croston        | 4975 |  19.214 |   0.338 |   1.109 |   nan     |       nan     |
|  14 | all     | sba            | 4975 |  18.849 |   0.331 |   1.09  |   nan     |       nan     |
|  14 | all     | lgbm_point     | 4975 |  14.443 |   0.254 |   0.85  |   nan     |       nan     |
|  14 | all     | lgbm_q0.5      | 4975 |  14.147 |   0.249 |   0.827 |   nan     |       nan     |
|  14 | all     | emp_quantiles  | 4975 | nan     | nan     | nan     |     6.206 |         0.736 |
|  14 | all     | lgbm_quantiles | 4975 | nan     | nan     | nan     |     4.591 |         0.772 |
|  21 | all     | seasonal_naive | 4776 |  21.92  |   0.257 |   0.892 |   nan     |       nan     |
|  21 | all     | moving_avg_28  | 4776 |  21.69  |   0.254 |   0.872 |   nan     |       nan     |
|  21 | all     | croston        | 4776 |  27.334 |   0.321 |   1.089 |   nan     |       nan     |
|  21 | all     | sba            | 4776 |  26.773 |   0.314 |   1.066 |   nan     |       nan     |
|  21 | all     | lgbm_point     | 4776 |  20.412 |   0.239 |   0.842 |   nan     |       nan     |
|  21 | all     | lgbm_q0.5      | 4776 |  20.046 |   0.235 |   0.828 |   nan     |       nan     |
|  21 | all     | emp_quantiles  | 4776 | nan     | nan     | nan     |     9.017 |         0.686 |
|  21 | all     | lgbm_quantiles | 4776 | nan     | nan     | nan     |     6.507 |         0.771 |
|  28 | all     | seasonal_naive | 4577 |  28.603 |   0.252 |   0.872 |   nan     |       nan     |
|  28 | all     | moving_avg_28  | 4577 |  28.603 |   0.252 |   0.872 |   nan     |       nan     |
|  28 | all     | croston        | 4577 |  35.564 |   0.313 |   1.065 |   nan     |       nan     |
|  28 | all     | sba            | 4577 |  34.767 |   0.306 |   1.042 |   nan     |       nan     |
|  28 | all     | lgbm_point     | 4577 |  26.094 |   0.23  |   0.827 |   nan     |       nan     |
|  28 | all     | lgbm_q0.5      | 4577 |  25.551 |   0.225 |   0.802 |   nan     |       nan     |
|  28 | all     | emp_quantiles  | 4577 | nan     | nan     | nan     |    11.939 |         0.648 |
|  28 | all     | lgbm_quantiles | 4577 | nan     | nan     | nan     |     8.44  |         0.78  |

## Decision quality (simulated on held-out demand)

| scenario    | policy                 |   total_cost |   holding_cost |   shortage_cost |   fixed_cost |   fill_rate |   cycle_service_level |   order_lines_per_sku_period | conservation_ok   |   viol_budget |   viol_capacity |   solver_mean_s |   solver_non_optimal |
|:------------|:-----------------------|-------------:|---------------:|----------------:|-------------:|------------:|----------------------:|-----------------------------:|:------------------|--------------:|----------------:|----------------:|---------------------:|
| base        | P1_min_max             |      16223.1 |       1123.76  |        8809.36  |         6290 |       0.935 |                 0.846 |                        0.608 | True              |             0 |               0 |         nan     |                    0 |
| base        | P2_base_stock_ss       |      18670   |       1017.96  |        8430.01  |         9222 |       0.943 |                 0.87  |                        0.891 | True              |             0 |               0 |         nan     |                    0 |
| base        | P3_point_newsvendor    |      16812.4 |       1322.13  |        5920.22  |         9570 |       0.962 |                 0.907 |                        0.925 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4s_separable_quantile |      16075.1 |       1243.57  |        5457.51  |         9374 |       0.966 |                 0.919 |                        0.906 | True              |             0 |               0 |         nan     |                    0 |
| base        | P4_saa_milp            |      11030.2 |       1509.82  |        3724.42  |         5796 |       0.959 |                 0.905 |                        0.56  | True              |             0 |               0 |          26.288 |                   11 |
| base        | REF_hindsight          |      10152   |        469.909 |         536.141 |         9146 |       0.996 |                 0.993 |                        0.884 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P1_min_max             |      44037.4 |        458.62  |       34404.8   |         9174 |       0.775 |                 0.496 |                        0.887 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P2_base_stock_ss       |      46995.2 |        462.498 |       37006.7   |         9526 |       0.772 |                 0.507 |                        0.921 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P3_point_newsvendor    |      47434.6 |        582.586 |       36856     |         9996 |       0.771 |                 0.53  |                        0.966 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4s_separable_quantile |      47461.5 |        512.732 |       37096.8   |         9852 |       0.772 |                 0.527 |                        0.952 | True              |             0 |               0 |         nan     |                    0 |
| constrained | P4_saa_milp            |      33818.7 |        613.362 |       26315.3   |         6890 |       0.772 |                 0.555 |                        0.666 | True              |             0 |               0 |          30.307 |                   22 |
| constrained | REF_hindsight          |      41958.4 |        313.001 |       32257.4   |         9388 |       0.791 |                 0.241 |                        0.907 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P1_min_max             |      30511.1 |        973.206 |       23723.9   |         5814 |       0.84  |                 0.701 |                        0.562 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P2_base_stock_ss       |      33182.4 |        877.479 |       23136.9   |         9168 |       0.856 |                 0.722 |                        0.886 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P3_point_newsvendor    |      28444   |       1150.56  |       17729.4   |         9564 |       0.891 |                 0.784 |                        0.924 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4s_separable_quantile |      31572.6 |       1108.22  |       20504.4   |         9960 |       0.877 |                 0.774 |                        0.963 | True              |             0 |               0 |         nan     |                    0 |
| disrupted   | P4_saa_milp            |      16609.2 |       1867.88  |        9375.36  |         5366 |       0.873 |                 0.792 |                        0.519 | True              |             0 |               0 |          26.642 |                   15 |
| disrupted   | REF_hindsight          |      13603.6 |        768.159 |        5211.43  |         7624 |       0.968 |                 0.902 |                        0.737 | True              |             0 |               0 |         nan     |                    0 |

## Paired comparisons (moving-block bootstrap over periods, 95% CI of mean cost a - b)

| scenario    | a                   | b                      |   mean_diff |   ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|:--------------------|:-----------------------|------------:|---------:|----------:|-------------:|------------:|--------:|
| base        | P4_saa_milp         | P2_base_stock_ss       |    -293.836 | -350.845 |  -235.593 |        1     |          26 |       4 |
| base        | P4_saa_milp         | P4s_separable_quantile |    -194.032 | -239.902 |  -157.26  |        1     |          26 |       4 |
| base        | P3_point_newsvendor | P2_base_stock_ss       |     -71.447 | -105.003 |   -41.919 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P2_base_stock_ss       |    -506.786 | -591.137 |  -453.561 |        1     |          26 |       4 |
| constrained | P4_saa_milp         | P4s_separable_quantile |    -524.724 | -619.026 |  -459.258 |        1     |          26 |       4 |
| constrained | P3_point_newsvendor | P2_base_stock_ss       |      16.9   |  -28.528 |    64.579 |        0.202 |          26 |       4 |
| disrupted   | P4_saa_milp         | P2_base_stock_ss       |    -637.428 | -793.402 |  -458.381 |        1     |          26 |       4 |
| disrupted   | P4_saa_milp         | P4s_separable_quantile |    -575.513 | -713.302 |  -444.247 |        1     |          26 |       4 |
| disrupted   | P3_point_newsvendor | P2_base_stock_ss       |    -182.247 | -251.949 |  -108.04  |        1     |          26 |       4 |
