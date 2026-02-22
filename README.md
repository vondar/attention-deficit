# The Attention Decay Engine: A Dynamical Systems Approach to Content Lifecycles

## 1. Abstract
This framework formalizes the trajectory of cultural attention using Netflix Top 10 data as a proxy. By transforming discrete ranks into continuous scores and fitting them to decay models, we categorize content into four distinct archetypes based on velocity, persistence, and regional diffusion.

## 2. The Attention Score ($S_t$)
To eliminate boundary issues at Rank 1 and Rank 10, we map the discrete rank $R_t$ to a linear score:
$$S_t = 11 - R_t, \quad \text{for } R_t \in [1, 10]$$
$$S_t = 0, \quad \text{for } R_t > 10 \text{ (The Absorbing State)}$$

## 3. Lifecycle Phases & Metrics

### A. Growth: Peak Velocity ($V_p$)
Measures the rate of ascent toward peak saturation.
$$V_p = 
\begin{cases} 
10 & \text{if } T_{peak} = 0 \\
\frac{S_{peak} - S_{initial}}{T_{peak}} & \text{if } T_{peak} > 0 
\end{cases}$$
*Note: $T_{peak}=0$ denotes a "Day-1 Dominator" with maximal instantaneous velocity.*

### B. Saturation: The Persistence Index ($I_p$)
A non-linear measure of dominance intensity using the sum of inverse ranks:
$$I_p = \sum_{t=1}^{n} \frac{1}{R_t}$$
*This ensures Rank 1 (1.0) is weighted 10x more heavily than Rank 10 (0.1).*

### C. Decay: Half-Life ($\tau$) and Plateau Detection
We fit the post-peak scores to an exponential decay: $S(t) = S_{peak} \cdot e^{-\lambda t}$.
1. **The Half-Life**: $\tau = \ln(2) / \lambda$.
2. **Model Integrity**: If $R^2 < 0.7$, we check for a **Saturation Plateau**.
3. **Plateau Detection**: If $|dS/dt| < \epsilon$ for $> 14$ days, the title is reclassified from "Decaying" to "Stationary Anchor."

## 4. Cross-Regional Normalization
To compare regions with varying competitiveness, we Z-score the Persistence ($I_p$) and Velocity ($V_p$) metrics within each regional dataset:
$$Z(M) = \frac{M - \mu_{region}}{\sigma_{region}}$$
This allows for a mathematically fair comparison of a "Hit" in the US versus a "Hit" in India.

## 5. Diffusion Lag ($\Delta L$)
Measures cultural transmission speed relative to the Global baseline:
$$\Delta L_{region} = T_{peak}^{region} - T_{peak}^{global}$$
*   **$\Delta L > 0$**: Regional Adoption Delay.
*   **$\Delta L < 0$**: Regional Origin (The "Export" effect).

## 6. The Deterministic Quadrant
Classification is driven by $P_{75}$ and $P_{25}$ thresholds of the Z-scored metrics.

| Archetype | Velocity ($V_p$) | Persistence ($I_p$) | Dynamic Profile |
| :--- | :--- | :--- | :--- |
| **Supernova** | $> P_{75}$ | $< P_{75}$ | High-energy, low-retention. |
| **Slow Burn** | $< P_{25}$ | $> P_{75}$ | Organic growth, high-retention. |
| **Cultural Anchor**| $> P_{75}$ | $> P_{75}$ | High-energy, high-retention. |
| **Ghost** | $< P_{25}$ | $< P_{25}$ | Low-energy, low-retention. |

## 7. Operational Constraints & Disclaimers
*   **Temporal Smoothing**: Data is sourced from weekly Netflix TSVs. This aggregation may smooth intra-week volatility or short-lived viral spikes.
*   **Rank as Proxy**: We assume Rank is a proxy for Attention Volume. The model does not account for absolute viewership hours, as these are not published with daily/regional granularity.
*   **Truncation**: The model ignores all activity outside the Top 10. Rank 11 is mathematically equivalent to 0.