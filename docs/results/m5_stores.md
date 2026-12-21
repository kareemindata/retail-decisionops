# M5 replication across stores

Same item rule (top 200 by volume per store), same configs, same 26 held-out weeks.
Cell: mean cost difference a - b per period as % of b's cost, with the 95% block-bootstrap CI.
Negative means a is cheaper.

## P4_saa_milp vs P2_base_stock_ss

| run              | base            | constrained     | disrupted       |
|:-----------------|:----------------|:----------------|:----------------|
| CA_1             | -49% [-59, -37] | -32% [-41, -26] | -49% [-59, -39] |
| CA_1 de-censored | -49% [-59, -39] | -31% [-41, -24] | -50% [-58, -41] |
| CA_2             | -36% [-42, -29] | -20% [-22, -18] | -39% [-51, -27] |
| CA_3             | -58% [-78, -46] | -32% [-41, -25] | -57% [-75, -47] |
| CA_4             | -41% [-49, -33] | -28% [-33, -25] | -50% [-62, -36] |
| TX_1             | -45% [-54, -37] | -14% [-25, +4]  | -41% [-48, -36] |
| TX_2             | -41% [-54, -31] | -14% [-22, +2]  | -40% [-47, -35] |
| TX_3             | -39% [-51, -26] | -18% [-20, -17] | -44% [-58, -35] |
| WI_1             | -36% [-42, -30] | -21% [-25, -18] | -39% [-46, -35] |
| WI_2             | -43% [-51, -33] | -19% [-21, -16] | -46% [-56, -37] |
| WI_3             | -33% [-40, -26] | -20% [-22, -18] | -36% [-46, -29] |

- a cheaper with CI excluding zero: 28 of 30 store-scenarios
- b cheaper with CI excluding zero: 0 of 30
- median across store-scenarios: -38.9%

## P4_saa_milp vs P4s_separable_quantile

| run              | base            | constrained     | disrupted       |
|:-----------------|:----------------|:----------------|:----------------|
| CA_1             | -24% [-29, -19] | -36% [-47, -27] | -42% [-51, -32] |
| CA_1 de-censored | -21% [-26, -17] | -34% [-45, -26] | -36% [-44, -28] |
| CA_2             | -38% [-44, -31] | -20% [-23, -18] | -44% [-55, -33] |
| CA_3             | -21% [-27, -15] | -35% [-46, -28] | -36% [-52, -27] |
| CA_4             | -31% [-39, -25] | -29% [-34, -25] | -47% [-59, -37] |
| TX_1             | -33% [-41, -26] | -19% [-31, -2]  | -41% [-53, -32] |
| TX_2             | -34% [-44, -28] | -17% [-27, -5]  | -44% [-62, -32] |
| TX_3             | -32% [-41, -21] | -19% [-22, -17] | -49% [-67, -37] |
| WI_1             | -31% [-36, -28] | -22% [-26, -18] | -44% [-52, -39] |
| WI_2             | -46% [-61, -29] | -20% [-22, -18] | -50% [-66, -37] |
| WI_3             | -44% [-52, -36] | -21% [-24, -19] | -46% [-55, -38] |

- a cheaper with CI excluding zero: 30 of 30 store-scenarios
- b cheaper with CI excluding zero: 0 of 30
- median across store-scenarios: -34.4%

## P3_point_newsvendor vs P2_base_stock_ss

| run              | base            | constrained     | disrupted       |
|:-----------------|:----------------|:----------------|:----------------|
| CA_1             | -20% [-30, -9]  | +14% [+11, +18] | -17% [-25, -8]  |
| CA_1 de-censored | -25% [-33, -16] | +14% [+11, +19] | -21% [-28, -12] |
| CA_2             | +22% [+18, +29] | +1% [-1, +3]    | +10% [+7, +15]  |
| CA_3             | -41% [-56, -32] | +21% [+13, +32] | -33% [-43, -28] |
| CA_4             | -10% [-15, -6]  | +1% [-2, +4]    | -14% [-20, -8]  |
| TX_1             | -8% [-16, -2]   | +13% [+8, +20]  | -7% [-13, -3]   |
| TX_2             | +6% [-6, +17]   | +11% [+5, +18]  | +2% [-5, +6]    |
| TX_3             | +7% [+1, +16]   | +2% [+0, +5]    | +2% [-3, +9]    |
| WI_1             | +9% [+2, +17]   | +3% [+0, +7]    | +7% [+4, +11]   |
| WI_2             | +17% [+8, +26]  | +4% [+0, +9]    | +3% [-2, +8]    |
| WI_3             | +32% [+28, +39] | +6% [+2, +11]   | +13% [+11, +17] |

- a cheaper with CI excluding zero: 8 of 30 store-scenarios
- b cheaper with CI excluding zero: 16 of 30
- median across store-scenarios: +3.8%

## Integrity

- conservation holds in every run: True
- budget or capacity violations: 0
