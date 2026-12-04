# Space AgroChem VOI — research protocol
## Research question
Can partial-information probabilistic inference and explicit chemical comparability gates improve the selection of terrestrial crop experiments under incomplete geochemical evidence?
## Computational contribution
A proposed auditable decision pipeline: typed measurement provenance, compatible-endpoint gate, empirical conditional probabilities, association rules, partial-information LP bounds, information measures and decision-theoretic EVSI. Novelty requires literature review and empirical comparison.
## Data contracts
Record source DOI, license, sample/plot ID, species, depth, date, treatment, analyte, fraction, extraction, unit, detection limit, missingness and outcome. Join only verified same-unit experimental keys. Never join independent crop and soil rows by species or region alone. Keep bulk oxides, soluble ions, exchangeable ions and fertilizer doses separate. Unknown is not zero. No commercial redistribution of NC data.
## Evaluation
Use grouped holdouts by independent experiment/site when available; fit discretization and Apriori on training only for predictive evaluation. Crop dataset descriptive analysis is not external validation. Compare empirical conditional, marginal/pairwise LP, and LP with Apriori constraints. Report feasibility, bound width, empirical containment, runtime, memory, solver agreement, support and sensitivity to binning/tolerance. For actual labeled predictions report log loss, Brier and macro F1; for measured yield report MAE/RMSE with grouped validation. Do not equate labels with survival. 
## Information and decisions
I(X;Y)=H(Y)-H(Y|X) is descriptive association, not EVSI. EVSI requires an explicit action set, utility, observation model and predictive distribution. Compare experiment-selection policies against random and cheapest-first baselines under a fixed budget; report regret and uncertainty. No chemical treatment dosage without experimental response and safety constraints.
## Planet-specific gates
Mars: Phoenix WCL soluble chemistry, Curiosity bulk chemistry separate. Moon: Apollo bulk oxides, terrestrial bulk chemistry and mineralogy required. No direct conversion of total oxide to plant-available nutrient. Crop labels are terrestrial only. No extraterrestrial cultivation probabilities inferred.
## Current status
Crop CSV 2200 rows, 22 labels; empirical pH overlap and in-sample mutual information computed. Partial LP implementation exists but solver tests pending. Additional agricultural datasets not yet downloaded/audited. Apriori integration, treatment optimization, external validation and deployment pending. Qualification snapshot retained on qualificacao-referencia-2026.
