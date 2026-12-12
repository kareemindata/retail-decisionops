# Problem Formulation

## 1. Setting

Periodic review with period $R$ days. At each review epoch $t$, for each SKU $i$ we observe inventory position $x_i = \text{on hand}_i + \text{on order}_i$ and choose an order $q_i$. The order arrives after a random lead time $L_i$ (supplier-specific distribution, delays, shared supplier disruptions). Unmet demand is **lost**.

The order must cover demand over the **protection period** $P_i = L_i + R$: until the *next* order can arrive.

## 2. Single-epoch scenario model (implemented: `optimization/stochastic.py`)

Scenarios $s = 1..S$ give joint draws $(d_{is}, L_{is})$, where $d_{is}$ is demand over $P_{is}$.

$$
\begin{aligned}
\min_{k,y,o,u,\eta,z}\quad & \sum_i f_i y_i + \frac{1}{S}\sum_{s}\sum_i \big(h^R_i o_{is} + p_i u_{is}\big) + \lambda\Big(\eta + \frac{1}{(1-\alpha)S}\sum_s z_s\Big) \\
\text{s.t.}\quad & o_{is} \ge x_i + q_i - d_{is},\quad u_{is} \ge d_{is} - x_i - q_i,\quad o,u \ge 0 \\
& \textstyle\sum_i c_i q_i \le B \quad\text{(budget per period)} \\
& \textstyle\sum_i v_i (x_i + q_i) \le C \quad\text{(storage on inventory position)} \\
& q_i \le M_i y_i,\quad q_i \ge \text{MOQ}_i\, y_i \\
& q_i = \text{pack}_i\, k_i,\quad k_i \in \mathbb{Z}_{\ge 0},\quad y_i \in \{0,1\} \\
& z_s \ge C_s - \eta,\quad z_s \ge 0,\qquad C_s = \textstyle\sum_i f_i y_i + \sum_i (h^R_i o_{is} + p_i u_{is})
\end{aligned}
$$

with $h^R_i = h_i \cdot R$ (holding per unit per day times review period), $M_i = \lceil \max_s (d_{is} - x_i)^+ / \text{pack}_i \rceil \cdot \text{pack}_i$ (ordering more than the worst scenario only adds holding cost).

## 3. Corrections to the initial plan

1. **Purchase cost is not in the objective by default.** The draft objective included $c_i q_i$. That is right for a perishable single-period newsvendor, but in a multi-period lost-sales system leftover units are sold later, so purchase cost is not an overage cost; including it biases orders downward. Cash enters through the budget $B$. (`include_purchase_cost=True` restores the draft form for sensitivity analysis.)
2. **Storage constraint defined on inventory position.** The draft $\sum v_i (I_i + q_i + P_i) \le C$ was ambiguous about $P_i$. We use $\sum_i v_i(x_i + q_i) \le C$: conservative (it assumes all on-order stock is present at once). If the RHS is already negative, no order is placed.
3. **Lead time enters through the protection period**, not as a separate cost: $d_{is}$ is demand over $L_{is} + R$, so lead-time uncertainty is part of the scenario.
4. **SPO+ does not apply directly.** SPO+ (Elmachtoub & Grigas) assumes a **linear objective in the predicted parameter**. The newsvendor cost is piecewise-linear and convex in demand, not linear, so SPO+ cannot be used as-is. P6 will use one of: (a) differentiable optimization through the LP relaxation (e.g., perturbed / implicit differentiation), (b) learning per-SKU quantile levels end-to-end against simulated cost, or (c) a cost-weighted pinball loss. Choice is made in milestone M5 with a written justification.

## 4. Scenario engine (`uncertainty/scenarios.py`)

- Demand marginals: quantile forecasts on a horizon grid $\{7,14,21,28\}$ days, interpolated in probability level (piecewise linear, tails clipped at 0 / linearly extended) and in horizon (linear inside the grid, proportional outside).
- Cross-SKU dependence: one-factor Gaussian copula with correlation $\rho$ (`shocks.demand_copula_rho`).
- Lead times: $\max(1, \text{round}(\mathcal{N}(L, (\text{cv}\,L)^2)))$ + Bernoulli delay + supplier-level disruption shared by all SKUs of that supplier.

## 5. Why decision-focused learning should help only under coupling

For the **unconstrained, separable** problem ($B=C=\infty$, $f=0$, no MOQ), the per-SKU optimum is
$$ S_i^* = F_{D_i}^{-1}\!\left(\tau_i^*\right),\qquad \tau_i^* = \frac{p_i}{p_i + h^R_i}. $$
So a quantile model trained at $\tau_i^*$ is **already** decision-optimal under correct specification; no decision-focused loss can do better asymptotically.

With a binding budget, the KKT conditions of the continuous relaxation give
$$ F_{D_i}(S_i) = \frac{p_i - \mu c_i}{p_i + h^R_i}, $$
where $\mu \ge 0$ is the budget multiplier. The effective quantile level now depends on **all SKUs jointly** (through $\mu$) and on unit costs, which a per-SKU forecast loss cannot see. That is where decision-focused training can add value, and it is what H3 tests.

## 6. What the simulator measures (`simulation/simulator.py`)

Realized holding + shortage + fixed ordering cost on **held-out** demand, with orders arriving per pre-drawn realized lead times (common random numbers across policies). The single-epoch model above is an *approximation* used to choose orders; the simulator is the arbiter.
