# analyze.py
# Key finding: load_factor and avg_daily_km are the strongest predictors of breakdown —
# cars that work harder (higher utilisation and more daily km) break down more often.
# Total mileage and age show almost no separation between the two groups.
#
# KM-Waechter breakdown-risk analysis
# Uses fleet_history.csv (120 cars, labelled broke_down=1/0) to rank cars by risk
# so the fleet team can act BEFORE the 80 % service rule would ever flag them.

import pandas as pd

# ── 1. Load the data ──────────────────────────────────────────────────────────
df = pd.read_csv("fleet_history.csv")
print("Loaded", len(df), "cars.", df["broke_down"].sum(), "broke down.\n")

# ── 2. Compare the two groups column by column ───────────────────────────────
# For each numeric feature, compute:
#   • mean for cars that DID break down
#   • mean for cars that did NOT break down
#   • effect size = (diff of means) / overall std
# A large absolute effect size means the column genuinely separates the groups.
# A small one means it is not useful for prediction.

features = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]

broke     = df[df["broke_down"] == 1]
no_broke  = df[df["broke_down"] == 0]

print(f"{'Column':<20}  {'Mean (broke)':>13}  {'Mean (ok)':>10}  {'Effect size':>12}")
print("-" * 62)

effect_sizes: dict[str, float] = {}
for col in features:
    mean_b  = broke[col].mean()
    mean_ok = no_broke[col].mean()
    std     = df[col].std()
    effect  = (mean_b - mean_ok) / std if std > 0 else 0.0
    effect_sizes[col] = effect
    print(f"{col:<20}  {mean_b:>13.2f}  {mean_ok:>10.2f}  {effect:>+12.3f}")

print()
print("Interpretation: effect size > +0.3 means higher value raises risk.")
print("               effect size near 0  means column does not separate the groups.\n")

# ── 3. Choose predictors ─────────────────────────────────────────────────────
# Keep only columns whose absolute effect size exceeds 0.3.
THRESHOLD = 0.3
predictors = [col for col, es in effect_sizes.items() if abs(es) > THRESHOLD]
print("Predictors selected (|effect| > 0.3):", predictors, "\n")

# ── 4. Build a risk score 0–100 ──────────────────────────────────────────────
# For each selected predictor:
#   • if the effect is positive (higher = more risk) → scale so max = 100
#   • if the effect is negative (higher = less risk) → invert before scaling
# Then average across all predictors.

scored = df[["car_id", "broke_down"]].copy()

component_scores = []
for col in predictors:
    col_min = df[col].min()
    col_max = df[col].max()
    rng = col_max - col_min
    if rng == 0:
        scaled = pd.Series([50.0] * len(df), index=df.index)
    else:
        scaled = (df[col] - col_min) / rng * 100
    # Flip if the effect says higher value = lower risk.
    if effect_sizes[col] < 0:
        scaled = 100 - scaled
    component_scores.append(scaled)

scored["risk_score"] = pd.concat(component_scores, axis=1).mean(axis=1).round(1)

# ── 5. Rank and print top 10 ─────────────────────────────────────────────────
ranked = scored.sort_values("risk_score", ascending=False).reset_index(drop=True)
ranked.index += 1   # 1-based rank

print("Top 10 cars by breakdown risk (fix these BEFORE the 80 % rule flags them):\n")
print(f"{'Rank':<6}  {'Car ID':<12}  {'Risk (0-100)':>12}  {'Broke down?':>12}")
print("-" * 48)
for rank, row in ranked.head(10).iterrows():
    flag = "YES" if row["broke_down"] == 1 else "no"
    print(f"{rank:<6}  {row['car_id']:<12}  {row['risk_score']:>12.1f}  {flag:>12}")

print()
print("Full ranking saved to risk_ranking.csv")
ranked.to_csv("risk_ranking.csv", index_label="rank")
