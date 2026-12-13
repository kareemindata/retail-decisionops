# m5_budget_sweep

- version 0.1.0, 200 SKUs, 26 review periods of 7 days (2015-11-23 to 2016-05-22)
- capacity fraction held at 1.0; budget pressure = unconstrained separable spend / budget (median over periods; >1 means binding)
- config hashes: `{'forecasting': '22973ee1f47b', 'optimizer': 'f48d46d6a33b', 'sweep': '430b96951e81', 'base': '9d1dc37a1b9f'}`

## Total cost by budget level

|   budget_fraction |   P2_base_stock_ss |   P3_point_newsvendor |   P4_saa_milp |   P4s_separable_quantile |   P6_dfl_recalibrated |   P6p_pinball_recalibrated |
|------------------:|-------------------:|----------------------:|--------------:|-------------------------:|----------------------:|---------------------------:|
|              0.4  |           134332   |              135925   |      112173   |                 135065   |              112173   |                   112337   |
|              0.5  |            94732.1 |               96568.7 |       79678.2 |                  95430.2 |               79678.2 |                    80071.5 |
|              0.6  |            55703.6 |               57871.1 |       48010.7 |                  56660.5 |               48010.7 |                    48164.7 |
|              0.7  |            31388.4 |               27165   |       17339.2 |                  23761.5 |               17339.2 |                    17620.4 |
|              0.8  |            28255.7 |               23126.5 |       14426.6 |                  19374.4 |               14426.6 |                    14768.3 |
|              1    |            28169.1 |               22467.5 |       14256.8 |                  19099.4 |               14256.8 |                    14427.2 |
|              1.25 |            28169.1 |               22342.4 |       14135.1 |                  19059.9 |               14828.2 |                    14346.2 |
|              1.5  |            28169.1 |               22342.4 |       14118   |                  19059.9 |               14118   |                    14358.1 |
|              2    |            28169.1 |               22342.4 |       14118   |                  19059.9 |               14118   |                    14358.1 |

## Fill rate by budget level

|   budget_fraction |   P2_base_stock_ss |   P3_point_newsvendor |   P4_saa_milp |   P4s_separable_quantile |   P6_dfl_recalibrated |   P6p_pinball_recalibrated |
|------------------:|-------------------:|----------------------:|--------------:|-------------------------:|----------------------:|---------------------------:|
|              0.4  |              0.592 |                 0.592 |         0.571 |                    0.589 |                 0.571 |                      0.569 |
|              0.5  |              0.724 |                 0.725 |         0.7   |                    0.722 |                 0.7   |                      0.699 |
|              0.6  |              0.851 |                 0.853 |         0.842 |                    0.851 |                 0.842 |                      0.842 |
|              0.7  |              0.932 |                 0.953 |         0.967 |                    0.96  |                 0.967 |                      0.965 |
|              0.8  |              0.942 |                 0.966 |         0.974 |                    0.975 |                 0.974 |                      0.972 |
|              1    |              0.943 |                 0.968 |         0.974 |                    0.976 |                 0.974 |                      0.973 |
|              1.25 |              0.943 |                 0.969 |         0.974 |                    0.976 |                 0.976 |                      0.974 |
|              1.5  |              0.943 |                 0.969 |         0.974 |                    0.976 |                 0.974 |                      0.973 |
|              2    |              0.943 |                 0.969 |         0.974 |                    0.976 |                 0.974 |                      0.973 |

## Budget pressure

|   budget_fraction |   budget_pressure_median |   budget_binding_share |
|------------------:|-------------------------:|-----------------------:|
|              0.4  |                    4.934 |                  1     |
|              0.5  |                    3.637 |                  1     |
|              0.6  |                    2.651 |                  1     |
|              0.7  |                    1.797 |                  1     |
|              0.8  |                    1.497 |                  1     |
|              1    |                    1.183 |                  0.923 |
|              1.25 |                    0.946 |                  0.385 |
|              1.5  |                    0.789 |                  0     |
|              2    |                    0.592 |                  0     |

## Paired comparisons (moving-block bootstrap, 95% CI of mean per-period cost a - b)

| scenario    |   budget_fraction | a                        | b                        |   mean_diff |    ci_low |   ci_high |   p_a_better |   n_periods |   block |
|:------------|------------------:|:-------------------------|:-------------------------|------------:|----------:|----------:|-------------:|------------:|--------:|
| budget_0.4  |              0.4  | P4_saa_milp              | P4s_separable_quantile   |    -880.459 | -1004.69  |  -784.159 |        1     |          26 |       4 |
| budget_0.4  |              0.4  | P4_saa_milp              | P3_point_newsvendor      |    -913.534 | -1016.44  |  -795.714 |        1     |          26 |       4 |
| budget_0.4  |              0.4  | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_0.4  |              0.4  | P6_dfl_recalibrated      | P6p_pinball_recalibrated |      -6.317 |   -22.843 |     7.821 |        0.835 |          26 |       4 |
| budget_0.4  |              0.4  | P6p_pinball_recalibrated | P4_saa_milp              |       6.317 |    -7.821 |    22.843 |        0.165 |          26 |       4 |
| budget_0.5  |              0.5  | P4_saa_milp              | P4s_separable_quantile   |    -605.847 |  -678.513 |  -522.602 |        1     |          26 |       4 |
| budget_0.5  |              0.5  | P4_saa_milp              | P3_point_newsvendor      |    -649.635 |  -753.476 |  -511.081 |        1     |          26 |       4 |
| budget_0.5  |              0.5  | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_0.5  |              0.5  | P6_dfl_recalibrated      | P6p_pinball_recalibrated |     -15.128 |   -30.047 |    -2.651 |        0.992 |          26 |       4 |
| budget_0.5  |              0.5  | P6p_pinball_recalibrated | P4_saa_milp              |      15.128 |     2.651 |    30.047 |        0.008 |          26 |       4 |
| budget_0.6  |              0.6  | P4_saa_milp              | P4s_separable_quantile   |    -332.685 |  -430.235 |  -244.723 |        1     |          26 |       4 |
| budget_0.6  |              0.6  | P4_saa_milp              | P3_point_newsvendor      |    -379.244 |  -529.736 |  -203.129 |        1     |          26 |       4 |
| budget_0.6  |              0.6  | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_0.6  |              0.6  | P6_dfl_recalibrated      | P6p_pinball_recalibrated |      -5.924 |   -16.626 |     4.567 |        0.866 |          26 |       4 |
| budget_0.6  |              0.6  | P6p_pinball_recalibrated | P4_saa_milp              |       5.924 |    -4.567 |    16.626 |        0.134 |          26 |       4 |
| budget_0.7  |              0.7  | P4_saa_milp              | P4s_separable_quantile   |    -247.009 |  -325.564 |  -160.736 |        1     |          26 |       4 |
| budget_0.7  |              0.7  | P4_saa_milp              | P3_point_newsvendor      |    -377.914 |  -476.469 |  -257.895 |        1     |          26 |       4 |
| budget_0.7  |              0.7  | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_0.7  |              0.7  | P6_dfl_recalibrated      | P6p_pinball_recalibrated |     -10.814 |   -23.593 |     0.474 |        0.969 |          26 |       4 |
| budget_0.7  |              0.7  | P6p_pinball_recalibrated | P4_saa_milp              |      10.814 |    -0.474 |    23.593 |        0.031 |          26 |       4 |
| budget_0.8  |              0.8  | P4_saa_milp              | P4s_separable_quantile   |    -190.301 |  -220.96  |  -157.054 |        1     |          26 |       4 |
| budget_0.8  |              0.8  | P4_saa_milp              | P3_point_newsvendor      |    -334.611 |  -385.056 |  -270.215 |        1     |          26 |       4 |
| budget_0.8  |              0.8  | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_0.8  |              0.8  | P6_dfl_recalibrated      | P6p_pinball_recalibrated |     -13.144 |   -23.802 |    -0.461 |        0.98  |          26 |       4 |
| budget_0.8  |              0.8  | P6p_pinball_recalibrated | P4_saa_milp              |      13.144 |     0.461 |    23.802 |        0.02  |          26 |       4 |
| budget_1    |              1    | P4_saa_milp              | P4s_separable_quantile   |    -186.257 |  -223.91  |  -148.856 |        1     |          26 |       4 |
| budget_1    |              1    | P4_saa_milp              | P3_point_newsvendor      |    -315.795 |  -355.159 |  -268.092 |        1     |          26 |       4 |
| budget_1    |              1    | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_1    |              1    | P6_dfl_recalibrated      | P6p_pinball_recalibrated |      -6.554 |   -17.233 |     0.419 |        0.968 |          26 |       4 |
| budget_1    |              1    | P6p_pinball_recalibrated | P4_saa_milp              |       6.554 |    -0.419 |    17.233 |        0.032 |          26 |       4 |
| budget_1.25 |              1.25 | P4_saa_milp              | P4s_separable_quantile   |    -189.415 |  -224.448 |  -154.908 |        1     |          26 |       4 |
| budget_1.25 |              1.25 | P4_saa_milp              | P3_point_newsvendor      |    -315.665 |  -356.388 |  -270.75  |        1     |          26 |       4 |
| budget_1.25 |              1.25 | P6_dfl_recalibrated      | P4_saa_milp              |      26.66  |    14.579 |    48.203 |        0     |          26 |       4 |
| budget_1.25 |              1.25 | P6_dfl_recalibrated      | P6p_pinball_recalibrated |      18.539 |     6.026 |    35.164 |        0.001 |          26 |       4 |
| budget_1.25 |              1.25 | P6p_pinball_recalibrated | P4_saa_milp              |       8.12  |     0.973 |    18.387 |        0.014 |          26 |       4 |
| budget_1.5  |              1.5  | P4_saa_milp              | P4s_separable_quantile   |    -190.073 |  -224.557 |  -157.106 |        1     |          26 |       4 |
| budget_1.5  |              1.5  | P4_saa_milp              | P3_point_newsvendor      |    -316.323 |  -356.096 |  -272.462 |        1     |          26 |       4 |
| budget_1.5  |              1.5  | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_1.5  |              1.5  | P6_dfl_recalibrated      | P6p_pinball_recalibrated |      -9.234 |   -21.499 |    -0.685 |        0.983 |          26 |       4 |
| budget_1.5  |              1.5  | P6p_pinball_recalibrated | P4_saa_milp              |       9.234 |     0.685 |    21.499 |        0.017 |          26 |       4 |
| budget_2    |              2    | P4_saa_milp              | P4s_separable_quantile   |    -190.073 |  -224.557 |  -157.106 |        1     |          26 |       4 |
| budget_2    |              2    | P4_saa_milp              | P3_point_newsvendor      |    -316.323 |  -356.096 |  -272.462 |        1     |          26 |       4 |
| budget_2    |              2    | P6_dfl_recalibrated      | P4_saa_milp              |       0     |     0     |     0     |        0     |          26 |       4 |
| budget_2    |              2    | P6_dfl_recalibrated      | P6p_pinball_recalibrated |      -9.234 |   -21.499 |    -0.685 |        0.983 |          26 |       4 |
| budget_2    |              2    | P6p_pinball_recalibrated | P4_saa_milp              |       9.234 |     0.685 |    21.499 |        0.017 |          26 |       4 |

## P6 training (validation window before the test period)

Objective is the training loss relative to the identity transform (theta = 0, i.e. plain P4).

L2 is chosen on the last third of the validation window. The model is kept only if its holdout
gain over the identity is positive at 90% one-sided confidence (bootstrap over SKUs);
otherwise it falls back to the identity, i.e. plain P4.

| scenario | model | loss | selected L2 | identity fallback | objective start | objective end |
|---|---|---|---:|---|---:|---:|
| budget_0.4 | P6 | decision | 1 | True | 0.45929 | 0.45929 |
| budget_0.4 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_0.5 | P6 | decision | 0.1 | True | 0.33269 | 0.33269 |
| budget_0.5 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_0.6 | P6 | decision | 0.1 | True | 0.20676 | 0.20676 |
| budget_0.6 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_0.7 | P6 | decision | 1 | True | 0.09214 | 0.09214 |
| budget_0.7 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_0.8 | P6 | decision | 1 | True | 0.03599 | 0.03599 |
| budget_0.8 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_1 | P6 | decision | 0.001 | True | 0.01812 | 0.01812 |
| budget_1 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_1.25 | P6 | decision | 0.001 | False | 0.01361 | 0.01230 |
| budget_1.25 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_1.5 | P6 | decision | 0.001 | True | 0.01108 | 0.01108 |
| budget_1.5 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |
| budget_2 | P6 | decision | 0.1 | True | 0.01072 | 0.01072 |
| budget_2 | P6p | pinball | 0.001 | False | 0.08830 | 0.08747 |

## Integrity

- conservation_ok for all runs: True
- budget violations: 0, capacity violations: 0
