"""Does shooting first win international penalty shootouts? Builds the model table and fits the models."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import binomtest
from statsmodels.stats.proportion import proportion_confint

ROOT = Path(__file__).resolve().parents[1]

def build():
    res = pd.read_csv(ROOT / "data/results_elo.csv", parse_dates=["date"])
    sh = pd.read_csv(ROOT / "data/shootouts.csv", parse_dates=["date"])
    print(f"{len(sh)} shootouts, {sh.first_shooter.notna().sum()} with the first shooter recorded")
    m = sh.dropna(subset=["first_shooter"]).merge(res, on=["date", "home_team", "away_team"], how="inner")
    first_home = m.first_shooter == m.home_team
    m["elo_first"] = np.where(first_home, m.elo_home, m.elo_away)
    m["elo_second"] = np.where(first_home, m.elo_away, m.elo_home)
    m["ediff"] = (m.elo_first - m.elo_second) / 100          # per 100 Elo points
    m["venue"] = np.where(m.neutral, 0, np.where(first_home, 1, -1))  # +1 = first shooter at home
    m["decades"] = (m.date.dt.year - 2000) / 10
    m["won"] = (m.first_shooter == m.winner).astype(int)
    return m

def rate(k, n):
    lo, hi = proportion_confint(k, n, method="wilson")
    return {"won": int(k), "n": int(n), "rate": k / n, "ci": [lo, hi], "p": binomtest(int(k), int(n)).pvalue}

def main():
    m = build()
    out = {"n": len(m)}
    out["first_shooter"] = rate(m.won.sum(), len(m))
    out["stronger_team"] = rate(np.where(m.ediff > 0, m.won, 1 - m.won).sum(), len(m))
    home = m[m.venue != 0]
    out["home_team"] = rate(np.where(home.venue == 1, home.won, 1 - home.won).sum(), len(home))
    out["models"] = {}
    inv = lambda x: 1 / (1 + np.exp(-x))
    for name, f in [("raw", "won ~ 1"), ("strength", "won ~ ediff"), ("strength_venue", "won ~ ediff + venue"),
                    ("strength_venue_time", "won ~ ediff + venue + decades")]:
        fit = smf.logit(f, m).fit(disp=0)
        ci = fit.conf_int()
        out["models"][name] = {
            "formula": f,
            "first_shooter_equal_teams": inv(fit.params["Intercept"]),
            "ci": [inv(ci.loc["Intercept", 0]), inv(ci.loc["Intercept", 1])],
            "coef": fit.params.round(4).to_dict(), "p": fit.pvalues.round(4).to_dict()}
    m["decade"] = (m.date.dt.year // 10 * 10).clip(lower=1990)
    out["by_decade"] = {int(d): rate(g.won.sum(), len(g)) for d, g in m.groupby("decade")}
    out["elo_gap_5_95"] = (m.ediff * 100).quantile([.05, .95]).round(0).tolist()
    (ROOT / "results.json").write_text(json.dumps(out, indent=2, default=float))
    m.to_csv(ROOT / "data/model_table.csv", index=False)
    fs, st, hm = out["first_shooter"], out["stronger_team"], out["home_team"]
    print(f"first shooter won {fs['won']}/{fs['n']} = {fs['rate']:.1%} (95% {fs['ci'][0]:.1%} to {fs['ci'][1]:.1%}, p={fs['p']:.2f})")
    print(f"higher-rated team won {st['rate']:.1%}; home team won {hm['won']}/{hm['n']} = {hm['rate']:.1%} (p={hm['p']:.2f})")
    for k, v in out["models"].items():
        print(f"{v['formula']:32s} first shooter, equal teams: {v['first_shooter_equal_teams']:.1%} "
              f"({v['ci'][0]:.1%} to {v['ci'][1]:.1%})  p={v['p']}")

if __name__ == "__main__":
    main()
