"""Pre-match Elo ratings for every international, following the World Football Elo method.

K depends on the competition, the rating change grows with the goal margin, and the
home team gets +100 unless the match is at a neutral venue. Every team starts at 1500.
Ratings are recorded before each match, so a shootout never uses its own result.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MAJOR = {"UEFA Euro", "Copa América", "African Cup of Nations", "AFC Asian Cup", "Gold Cup",
         "CONCACAF Championship", "Oceania Nations Cup", "Confederations Cup"}

def k_factor(t):
    if t == "FIFA World Cup": return 60
    if t in MAJOR: return 50
    if "qualification" in t or t in ("UEFA Nations League", "CONCACAF Nations League"): return 40
    if t == "Friendly": return 20
    return 30

def rate(results):
    r = results.dropna(subset=["home_score", "away_score"]).sort_values("date", kind="stable").reset_index(drop=True)
    R, pre_h, pre_a = {}, np.zeros(len(r)), np.zeros(len(r))
    for i, (h, a, hs, as_, t, neutral) in enumerate(zip(r.home_team, r.away_team, r.home_score, r.away_score, r.tournament, r.neutral)):
        rh, ra = R.get(h, 1500.0), R.get(a, 1500.0)
        pre_h[i], pre_a[i] = rh, ra
        expected = 1 / (10 ** (-(rh - ra + (0 if neutral else 100)) / 400) + 1)
        actual = 1 if hs > as_ else 0.5 if hs == as_ else 0
        gd = abs(hs - as_)
        g = 1 if gd <= 1 else 1.5 if gd == 2 else (11 + gd) / 8
        change = k_factor(t) * g * (actual - expected)
        R[h], R[a] = rh + change, ra - change
    r["elo_home"], r["elo_away"] = pre_h, pre_a
    return r

if __name__ == "__main__":
    res = pd.read_csv(ROOT / "data/results.csv", parse_dates=["date"])
    rated = rate(res)
    rated.to_csv(ROOT / "data/results_elo.csv", index=False)
    print(f"rated {len(rated):,} matches")
