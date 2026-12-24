"""Run the existing game-test bot in a fresh Chromium context. No live save is used."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from playwright.sync_api import sync_playwright


def simulate(page, runs, skill, stage):
    rows = []
    while len(rows) < runs:
        batch = min(25, runs - len(rows))
        # bot() restores the initial save at the end of a call. One run per
        # call prevents a win from granting a rank bonus to later samples.
        rows.extend(page.evaluate("""([count, skill, stage]) => {
          const out = [];
          for (let i = 0; i < count; i++) {
            guildGame.Input.clear();
            const r = bot(1, skill, {stage, log:true})[0];
            out.push([r.end, r.room, !!r.stuck, r.log.filter(line => line[0]>=0).map(line => [line[0],line[4]])]);
          }
          return out;
        }""", [batch, skill, stage]))
    return rows


def report(rows, rooms, skill):
    entries = defaultdict(list)
    deaths, stalled, unfinished = Counter(), Counter(), Counter()
    wins = 0
    for end, idx, stuck, visits in rows:
        for i, hp in visits:
            entries[i].append(hp)
        if end == 'won':
            wins += 1
        elif stuck:
            stalled[idx] += 1
        elif end == 'dead':
            deaths[idx] += 1
        else:
            unfinished[idx] += 1
    return dict(runs=len(rows), skill=skill, wins=wins, winRate=wins/len(rows),
                deaths=sum(deaths.values()), timeouts=sum(stalled.values()),
                other=sum(unfinished.values()), rooms=[
                    dict(name=name, entered=len(entries[i]),
                         meanEntryHp=round(mean(entries[i]), 1) if entries[i] else None,
                         deaths=deaths[i], timeouts=stalled[i], other=unfinished[i])
                    for i, name in enumerate(rooms)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=int, default=100)
    parser.add_argument('--skill', type=float, default=.6)
    parser.add_argument('--chapter', type=int, default=1)
    args = parser.parse_args()
    if not (args.runs > 0 and 0 <= args.skill <= 1 and args.chapter > 0):
        parser.error('Expected positive runs and chapter, skill in [0, 1]')
    stage = args.chapter - 1
    build = Path(__file__).resolve().parents[2] / 'game-test.html'
    with sync_playwright() as p:
        browser = p.chromium.launch(args=['--disable-gpu', '--disable-webgl', '--mute-audio'])
        page = browser.new_page()
        page.goto(build.as_uri())
        page.wait_for_function('window.bot && window.guildGame && guildGame.P.spirits.length && !!g')
        rooms = page.evaluate("""k => DATA.stages.stages[k]?.path.map(
          n => n.name || DATA.enemies[n.boss].name)""", stage)
        if not rooms:
            parser.error('Unknown chapter')
        rows = simulate(page, args.runs, args.skill, stage)
        browser.close()
    print(json.dumps(report(rows, rooms, args.skill), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
