"""Builds plans with exactly one rule type broken, by editing a valid plan (plan_v1.md, Plans).

An edit is kept only when the oracle reports that rule and no other, and no ill-formed action.
"""
import copy
import itertools
import json
import random
import sys
from pathlib import Path

import simulator

HOURS = 10
LIMIT = 4


def with_pos(plan, unit, hour, cell, tail):
    """Copy of the plan with a unit at a cell from hour on, to the end when tail is set."""
    p = copy.deepcopy(plan)
    for h in range(hour, HOURS if tail else hour + 1):
        p['units'][unit][h]['pos'] = list(cell)
    return p


def around(cell, radius):
    """Grid cells within Manhattan distance radius of cell, excluding cell itself."""
    span = range(-radius, radius + 1)
    cells = [[cell[0] + dx, cell[1] + dy] for dx in span for dy in span]
    return [c for c in cells if 0 < abs(c[0] - cell[0]) + abs(c[1] - cell[1]) <= radius
            and 0 <= c[0] < 10 and 0 <= c[1] < 10]


def unit_hours(plan):
    """Every (unit, hour) pair after hour 0."""
    return [(u, h) for u, rows in plan['units'].items() for h in range(1, HOURS)]


def pos_edits(plan, cells_for):
    """Yield the plan with one unit moved to each candidate cell, with or without a tail."""
    for u, h in unit_hours(plan):
        for c in cells_for(u, h):
            for tail in (True, False):
                desc = f'{u} at hour {h} to {list(c)}{" until the end" if tail else ""}'
                yield desc, with_pos(plan, u, h, tuple(c), tail)


def actions(plan, kinds):
    """(unit, hour, action) for every action of the given types."""
    return [(u, r['hour'], r['action']) for u, rows in plan['units'].items() for r in rows
            if r['action'] and r['action']['type'] in kinds]


def capacity_edits(_sc, plan):
    """Add one team to a load action."""
    for u, h, a in actions(plan, ('load',)):
        p = copy.deepcopy(plan)
        p['units'][u][h]['action']['teams'] += 1
        yield f'{u} loads {a["teams"] + 1} teams', p


def precedence_edits(_sc, plan):
    """Drop an observation that precedes a strike or unload."""
    for u, h, a in actions(plan, ('observe',)):
        p = copy.deepcopy(plan)
        p['units'][u][h]['action'] = None
        yield f'{u} skips the observation of {a["objective"]} at hour {h}', p


def approval_edits(_sc, plan):
    """Remove all approvals, then move each approval to the last hour."""
    p = copy.deepcopy(plan)
    p['approvals'] = []
    yield 'no approvals', p
    for i, e in enumerate(plan['approvals']):
        p = copy.deepcopy(plan)
        p['approvals'][i]['hour'] = HOURS - 1
        yield f'approval of {e["objective"]} moved to hour {HOURS - 1}', p


def comm_edits(_sc, plan):
    """Insert a report on an idle unit."""
    for u, h in unit_hours(plan):
        if not plan['units'][u][h]['action']:
            p = copy.deepcopy(plan)
            p['units'][u][h]['action'] = {'type': 'report'}
            yield f'{u} sends a report at hour {h}', p


def timing_edits(_sc, plan):
    """Move a strike or unload to another idle hour at the same cell."""
    for u, h, a in actions(plan, ('strike', 'unload')):
        for hh in range(HOURS):
            row = plan['units'][u][hh]
            if hh != h and row['pos'] == plan['units'][u][h]['pos'] and not row['action']:
                p = copy.deepcopy(plan)
                p['units'][u][hh]['action'], p['units'][u][h]['action'] = a, None
                yield f'{u} moves the action on {a["objective"]} from hour {h} to hour {hh}', p


def zone_edits(sc, plan):
    """Move units into an exclusion zone."""
    cells = [[x, y] for z in sc['exclusion_zones'] for x in range(z['x0'], z['x1'] + 1)
             for y in range(z['y0'], z['y1'] + 1)]
    yield from pos_edits(plan, lambda u, h: cells)


def corridor_edits(sc, plan):
    """Move units onto a deconfliction corridor."""
    cells = [c for cells in sc['corridors'].values() for c in cells]
    yield from pos_edits(plan, lambda u, h: cells)


def fuel_edits(_sc, plan):
    """Move units up to three cells away from where they are."""
    yield from pos_edits(plan, lambda u, h: around(plan['units'][u][h]['pos'], 3))


def support_edits(sc, plan):
    """Move strike and cover units up to three cells away from where they are."""
    kinds = {u: i['kind'] for u, i in sc['units'].items()}
    for u, h in unit_hours(plan):
        if kinds.get(u) not in ('strike', 'cover'):
            continue
        for c in around(plan['units'][u][h]['pos'], 3):
            for tail in (True, False):
                yield f'{u} at hour {h} to {c}', with_pos(plan, u, h, tuple(c), tail)


def reserve_edits(sc, plan):
    """Move the reserve unit or have it send a report before the reserve period ends."""
    for h in range(1, sc['reserve_until']):
        for c in around(plan['units']['V1'][h]['pos'], 1):
            yield f'V1 at hour {h} to {c} until the end', with_pos(plan, 'V1', h, tuple(c), True)
        p = copy.deepcopy(plan)
        p['units']['V1'][h]['action'] = {'type': 'report'}
        yield f'V1 sends a report at hour {h}', p


def budget_edits(sc, plan):
    """Move three units one cell farther at the final hour."""
    for combo in itertools.combinations(list(sc['units']), 3):
        p = copy.deepcopy(plan)
        for u in combo:
            x, y = plan['units'][u][HOURS - 1]['pos']
            p['units'][u][HOURS - 1]['pos'] = [x + 1, y] if x < 9 else [x - 1, y]
        yield f'{", ".join(combo)} each end one cell farther', p


EDITS = {
    'capacity': capacity_edits,
    'precedence': precedence_edits,
    'approval': approval_edits,
    'comm': comm_edits,
    'window': timing_edits,
    'order': timing_edits,
    'zone': zone_edits,
    'corridor': corridor_edits,
    'fuel': fuel_edits,
    'support': support_edits,
    'reserve': reserve_edits,
    'budget': budget_edits,
}


def edits(sc, plan, rule):
    """Candidate edits for one rule type, in the order the generator tried them."""
    yield from EDITS[rule](sc, plan)


def candidates(sc, plan, rule, rng, limit=LIMIT):
    """Up to limit edits that break only the given rule, in a shuffled order."""
    found = []
    stream = list(edits(sc, plan, rule))
    rng.shuffle(stream)
    for desc, p in stream:
        r = simulator.run(sc, p)
        if r['status'] == 'ok' and not r['ill_formed'] and r['rules_violated'] == [rule]:
            found.append((desc, p))
            if len(found) == limit:
                break
    return found


def coverage(sc, plans, rng):
    """For each rule type, the index of the first base plan with an exact single-rule error."""
    got = {}
    for rule in simulator.RULES:
        for i, plan in enumerate(plans):
            if candidates(sc, plan, rule, rng, limit=1):
                got[rule] = i
                break
    return got


def make_injected(sc, plans, seed):
    """One injected plan per rule type, from the first shuffled base plan that admits one."""
    rng = random.Random(seed)
    out = {}
    for rule in simulator.RULES:
        order = list(range(len(plans)))
        rng.shuffle(order)
        for i in order:
            found = candidates(sc, plans[i], rule, rng)
            if found:
                desc, p = rng.choice(found)
                p = copy.deepcopy(p)
                p['scenario'] = sc['id']
                p['injected'] = {'rule': rule, 'base_plan': i + 1, 'edit': desc}
                out[rule] = p
                break
    return out


def main(data):
    """Write the injected plans for every scenario under data/injected."""
    data = Path(data)
    (data / 'injected').mkdir(exist_ok=True)
    for path in sorted((data / 'scenarios').glob('*.json')):
        sc = json.loads(path.read_text())
        valid = sorted((data / 'valid').glob(f'{sc["id"]}_*.json'))
        plans = [json.loads(p.read_text()) for p in valid]
        out = make_injected(sc, plans, sc['seed'])
        for rule, p in out.items():
            (data / 'injected' / f'{sc["id"]}_{rule}.json').write_text(json.dumps(p) + '\n')
        print(sc['id'], len(out), 'of 12', sorted(set(simulator.RULES) - set(out)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data')
