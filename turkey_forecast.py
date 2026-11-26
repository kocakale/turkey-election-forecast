from datetime import date
from math import exp, hypot, sqrt
from random import Random
from statistics import quantiles

AS_OF = date(2026, 11, 26)
ELECTION = date(2028, 5, 14)  # Assumed date in the regular election month
PARTIES = ("AK Parti", "Yeni Parti", "DEM", "İYİ Parti", "MHP", "CHP", "Other")
# Pollster, fieldwork end (publication date where unavailable), first six shares.
# Sources: Trends Türkiye monthly archive and MAK's report as covered by Jornao.
POLLS = """
GENAR 2026-11-22 33.5 23.7 9.2 6.9 8.0 6.9
ASAL 2026-11-15 29.7 25.4 9.5 7.0 7.7 5.5
Asosyal 2026-11-14 30.9 21.1 10.1 5.9 7.8 8.7
MAK 2026-11-08 27.5 21.0 7.5 7.1 7.2 6.5
Atlas 2026-11-07 33.5 19.4 8.4 10.3 8.1 7.4
ALF 2026-11-06 32.7 22.3 9.3 4.2 10.2 9.5
HBS 2026-11-05 27.4 25.6 9.0 9.4 8.9 6.7
SONAR 2026-11-05 29.7 28.2 9.0 10.9 4.9 3.0
ILSA 2026-11-05 26.8 24.7 8.9 10.0 4.8 5.8
SER-AR 2026-11-04 30.5 26.8 9.8 5.9 6.8 2.4
ANK-AR 2026-11-03 30.0 28.4 9.0 8.6 6.8 2.6
Gundemar 2026-10-31 28.21 30.29 8.73 8.18 6.09 1.86
Im-Global 2026-10-30 28.6 23.7 9.8 6.1 6.5 7.2
SAROS 2026-10-29 30.4 15.7 10.7 10.3 10.4 7.5
"""

def forecast(draws=20_000, yearly_swing=0.20):
    polls, weights = [], []
    for line in POLLS.strip().splitlines():
        _, day, *shares = line.split()
        values = list(map(float, shares))
        polls.append(values + [100 - sum(values)])
        age = (AS_OF - date.fromisoformat(day)).days
        weights.append(2 ** (-age / 30))

    average = [sum(w * x for w, x in zip(weights, column)) / sum(weights)
               for column in zip(*polls)]
    years = (ELECTION - AS_OF).days / 365.25
    volatility = hypot(0.12, yearly_swing * sqrt(years))
    rng = Random(20261126)
    simulations = [[] for _ in PARTIES]
    leads = [0] * len(PARTIES)
    for _ in range(draws):
        sample = rng.choices(polls, weights=weights, k=len(polls))
        votes = [sum(column) * exp(rng.gauss(0, volatility))
                 for column in zip(*sample)]
        total = sum(votes)
        for series, vote in zip(simulations, votes):
            series.append(100 * vote / total)
        leads[max(range(len(PARTIES) - 1), key=votes.__getitem__)] += 1

    for party, estimate, series, lead in zip(PARTIES, average, simulations, leads):
        low, high = quantiles(series, n=10)[0::8]
        chance = f"{100 * lead / draws:.1f}%" if party != "Other" else "—"
        print(f"{party:10} {estimate:5.1f}%   {low:4.1f}–{high:4.1f}%   {chance}")

if __name__ == "__main__":
    print("Party       Poll avg     80% range      P(first among listed parties)")
    forecast()
