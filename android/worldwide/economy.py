#!/usr/bin/env python3
"""How fast Duelist Points come in, by economy.toml and expanded.toml.   usage: economy.py [weeks] [--old: without events and weekly tasks]
Assumed, not measured: how often a player wins (by how strong the opponent is), and that the map's opponents are met evenly."""
import os, random, sys, tomllib
HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda f: tomllib.load(open(os.path.join(HERE, f), "rb"))
E, X, V = read("economy.toml"), read("expanded.toml"), read("events.toml")
D, TIERS = E["dp"], E["tier"]
WEEKLY = {k: [e for e in V["event"] if e.get("weekly") == k] for k in range(4)}; TASKS = sum(sum(t["dp"] for t in V["task"] if t["part"] == k) / sum(t["part"] == k for t in V["task"]) for k in range(3))
DONE = {"beginner": .6, "average": .85, "expert": 1}                 # how much of the weekly tasks
KIND = [("major" if n in E["opponents"]["major"] else "strong" if n in E["opponents"]["strong"] else "win") for n in X["strength"]]
PLAYERS = {"beginner": (.55, .40, .25), "average": (.75, .60, .45), "expert": (.95, .85, .75)}       # against: everybody else, strong, major (also bosses and champions)


def play(chances, wager, weeks, rng, done=0):
    """-> DP earned by the end of each week, days without the money for any wager"""
    p = dict(zip(("win", "strong", "major"), chances)); total = 0; dp, wins, pending, beaten, earned, broke, won = 0, 0, 0, 0, [], 0, 0
    for week in range(1, weeks + 1):
        there = 1 if wager == "none" else 3                         # days of a week spent at the Underground's place, if anything is wagered there
        dp += TASKS * done; e = rng.choice(WEEKLY[week % 4])         # weekly tasks; the event takes a day (of a duel on the map), one attempt
        entered = done and total >= e["wins"]
        if entered and rng.random() < p["strong"] ** len(e["duel"]): dp += e["dp"]
        for day in range(1 if entered else 0, 7):
            if day == 6:                                            # Saturday: best of three
                q = p["strong"]; q = q * q * (3 - 2 * q); dp += (rng.random() < q) * (D["match"] + D["saturday"]); continue
            if pending:
                if rng.random() < p["major"]:
                    first = beaten < len(X["boss"]); dp += D["boss_first" if first else "boss_again"]; beaten += 1; pending = wins = 0
                continue
            if wager != "none" and day < there:
                top = [t for t in TIERS[:3] if t["stake"] <= dp / (1 if wager == "bold" else 5)]
                if not top: broke += 1
                else:
                    t = top[-1]; q = p[("win", "strong", "major")[TIERS.index(t)]]
                    dp += t["stake"] if rng.random() < q else -t["stake"]; continue
            k = rng.choice(KIND)
            if rng.random() < p[k]:
                dp += D[k]; wins += 1; total += 1
                pending = wins >= X["wins"]
        if week % X["weeks"] == 0:                                  # the Grand Championship; its duels take one day together
            n = sum(rng.random() < p["strong"] for _ in range(3)); dp += n * D["championship_match"]
            if n >= 2 and rng.random() < p["strong"]:
                dp += D["championship_match"]
                if rng.random() < p["major"]: dp += 2 * D["championship_match"] + D["championship"]
        earned.append(dp)
    return earned, broke


if __name__ == "__main__":
    weeks, rounds = int(([a for a in sys.argv[1:] if a.isdigit()] or [52])[0]), 1500
    print(f"{'player':10}{'wagers':9}{'DP/week':>8}{'after 4':>9}{'after 12':>10}{f'after {weeks}':>10}{'worst 10%':>11}   weeks to 1,500 / 6,000")
    for name, chances in PLAYERS.items():
        for wager in ("none", "careful", "bold"):
            rng = random.Random(1); runs = [play(chances, wager, weeks, rng, "--old" not in sys.argv and DONE[name]) for _ in range(rounds)]
            mean = lambda w: sum(r[0][w - 1] for r in runs) / rounds
            until = lambda n: sorted(next((i + 1 for i, v in enumerate(r[0]) if v >= n), 999) for r in runs)[rounds // 2]
            print(f"{name:10}{wager:9}{mean(weeks) / weeks:8.0f}{mean(4):9.0f}{mean(12):10.0f}{mean(weeks):10.0f}{sorted(r[0][-1] for r in runs)[rounds // 10]:11.0f}   {until(1500)} / {until(6000)}")
    print(f"One Convergence Monster by packs: 1,500 DP; all 41: {41 * 1500:,} DP. careful: at most a fifth of the DP at stake; bold: the highest tier they can pay, three days a week.")
