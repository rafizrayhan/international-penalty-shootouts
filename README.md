# Does shooting first win penalty shootouts?

A well-known study found that the team taking the first penalty won about 60% of shootouts. Later research could not find that advantage. This project tests the question on international football: 268 shootouts between national teams where the kick order is recorded, with each team's strength measured by Elo ratings built from 50,000 international matches.

**Short answer: no.** The team shooting first won 52.6% of shootouts, which is close to a coin flip. That stays true once team strength and venue are taken into account. Being the higher-rated team barely helps either. The only factor that comes close to mattering is playing at home, and that rests on just 85 shootouts.

![Who wins international penalty shootouts?](charts/who_wins.png)

## Results

| Who | Shootouts won | 95% range | p-value |
|---|---|---|---|
| Team shooting first | 141 of 268 (52.6%) | 46.6% to 58.5% | 0.43 |
| Higher-rated team (Elo) | 145 of 268 (54.1%) | 48.1% to 60.0% | 0.20 |
| Home team (non-neutral venues only) | 52 of 85 (61.2%) | 50.5% to 70.8% | 0.05 |

Logistic regression on whether the first shooter won:

| Model | First shooter's chance between equal teams | 95% range |
|---|---|---|
| No controls | 52.6% | 46.6% to 58.5% |
| + Elo gap | 52.3% | 46.3% to 58.3% |
| + Elo gap + venue | 51.3% | 45.2% to 57.4% |
| + Elo gap + venue + time trend | 54.9% | 46.3% to 63.3% |

- **Shooting first:** no significant effect in any model. The 60% from the original study is outside every range.
- **Team strength:** each 100 Elo points adds very little (p = 0.12 to 0.17). In a normal match, a 100-point gap is a clear advantage.
- **Venue:** the only factor near significance (p = 0.04 in the model). With 85 shootouts and several factors tested, treat it as a hint, not a finding.
- **Over time:** no significant trend (p = 0.24). The higher rates in the 1990s and 2000s look like small numbers.

![Team strength](charts/strength.png)
![By decade](charts/by_decade.png)

## How it works

1. `src/download.py` downloads the free [international results dataset](https://github.com/martj42/international_results): every men's international since 1872, plus 734 shootouts.
2. `src/elo.py` gives every team an Elo rating before each match, following the World Football Elo method (K by competition, goal-margin multiplier, +100 for the home side unless the venue is neutral).
3. `src/analysis.py` keeps the 268 shootouts where the first shooter is recorded, attaches both teams' pre-match ratings, and fits the models. Results go to `results.json`.
4. `src/charts.py` draws the three charts.

```
pip install -r requirements.txt
python src/download.py
python src/elo.py
python src/analysis.py
python src/charts.py
```

## Limitations

- Only 268 of the 734 shootouts record who shot first. Those are mostly major tournaments (Africa Cup of Nations, World Cup, Copa América, Euros, Asian Cup), so the results apply best to that level.
- The Elo ratings follow the World Football Elo method but are calculated here, so they will not match the official ratings exactly.
- The data does not record who won the coin toss. One study found that the right to choose the kick order may matter more than the order itself, and this project cannot test that.
- International shootouts only. Club competitions are not included.

## Related research

- Apesteguia, J. and Palacios-Huerta, I. (2010). Psychological pressure in competitive environments: evidence from a randomized natural experiment. *American Economic Review*.
- Kocher, M., Lenz, M. and Sutter, M. (2012). Psychological pressure in competitive environments: new evidence from randomized natural experiments. *Management Science*.
- Pipke, D. (2025). No evidence of first-mover advantage in a large sample of penalty shootouts. *Journal of Economic Psychology*.
- Kassis, M., Schmidt, S., Schreyer, D. and Sutter, M. Psychological pressure and the right to determine the moves in dynamic tournaments: evidence from a natural field experiment.

Data: [martj42/international_results](https://github.com/martj42/international_results).
