"""Seeded generator of synthetic scenarios and valid plans for the formal-check pilot (plan_v1.md, Task and scope).

Each scenario is built around one valid plan; the rule parameters (fuel, windows, zone, corridors, relay, pool) are then
derived from that plan with small slack, and further valid plans are sampled under the same rules.
"""
import json
import math
import random
import sys
from pathlib import Path

import simulator

WIDTH = HEIGHT = 10
HOURS = 10
BASE = (0, 0)
SPEED = 3
SUPPORT_RANGE = 2
FUEL_SLACK = 1
POOL_SLACK = 2


def step(cur, target):
    x, y = cur
    dx = max(-SPEED, min(SPEED, target[0] - x))
    x += dx
    dy = max(-(SPEED - abs(dx)), min(SPEED - abs(dx), target[1] - y))
    return (x, y + dy)


def core_scenario(rng):
    n_obj = rng.randint(3, 6)
    types = ['strike', 'insert'] + [rng.choice(['strike', 'insert']) for _ in range(n_obj - 2)]
    rng.shuffle(types)
    spots = [(x, y) for x in range(WIDTH) for y in range(HEIGHT) if 3 <= simulator.dist((x, y), BASE) <= 8]
    cells = rng.sample(spots, n_obj)
    objectives = {}
    for j, (kind, cell) in enumerate(zip(types, cells)):
        oid = f'O{j + 1}'
        after = []
        if j >= 2 and (j == 2 or rng.random() < 0.5):
            after = sorted(rng.sample([f'O{i + 1}' for i in range(j)], rng.randint(1, min(2, j))))
        objectives[oid] = {'cell': list(cell), 'type': kind, 'window': [0, HOURS - 1], 'after': after,
                           'protected': rng.random() < 0.4}
        if kind == 'insert':
            objectives[oid]['teams'] = rng.randint(1, 2)
    if not any(o['protected'] for o in objectives.values()):
        objectives[rng.choice(list(objectives))]['protected'] = True
    strikes = [o for o, v in objectives.items() if v['type'] == 'strike']
    k = rng.randint(1, min(2, len(strikes)))
    n_recon = rng.randint(1, min(2, n_obj))
    units = {f'R{i + 1}': {'kind': 'recon'} for i in range(n_recon)}
    units.update({f'S{i + 1}': {'kind': 'strike'} for i in range(k)})
    units.update({f'C{i + 1}': {'kind': 'cover'} for i in range(k)})
    teams = sum(v['teams'] for v in objectives.values() if v['type'] == 'insert')
    units['T1'] = {'kind': 'transport', 'capacity': teams}
    units['V1'] = {'kind': 'cover'}
    return {'grid': [WIDTH, HEIGHT], 'hours': HOURS, 'base': list(BASE), 'speed': SPEED, 'units': units,
            'objectives': objectives, 'support_range': SUPPORT_RANGE}


def assign(objective_ids, unit_names, rng):
    """Every unit gets at least one objective, so only V1 stays uncommitted at base."""
    ids = list(objective_ids)
    rng.shuffle(ids)
    owner = {o: unit_names[i] for i, o in enumerate(ids[:len(unit_names)])}
    owner.update({o: rng.choice(unit_names) for o in ids[len(unit_names):]})
    return owner


def positions(waypoints, base_action):
    """Greedy movement: leave right after the previous waypoint, arrive no later than the next waypoint hour."""
    cur, pos, acts, i = BASE, [BASE], {0: base_action}, 0
    for h in range(1, HOURS):
        act = None
        if i < len(waypoints):
            cell, hour, action = waypoints[i]
            if h > hour:
                return None
            cur = step(cur, cell)
            if h == hour:
                if cur != cell:
                    return None
                act, i = action, i + 1
        pos.append(cur)
        acts[h] = act
    return (pos, acts) if i == len(waypoints) else None


def build_plan(sc, rng, owners=None, delays=False):
    objectives, units = sc['objectives'], sc['units']
    names = lambda kind: [n for n, u in units.items() if u['kind'] == kind]
    if owners is None:
        owners = {'observe': assign(objectives, names('recon'), rng),
                  'act': assign([o for o, v in objectives.items() if v['type'] == 'strike'], names('strike'), rng)}
        for oid, v in objectives.items():
            if v['type'] == 'insert':
                owners['act'][oid] = 'T1'
    ready = {n: 0 for n in units}
    where = {n: BASE for n in units}
    waypoints = {n: [] for n in units}
    last, approvals = {}, []
    for oid, obj in objectives.items():
        cell = tuple(obj['cell'])
        rec, actor = owners['observe'][oid], owners['act'][oid]
        extra = (lambda: rng.choice([0, 0, 1, 2])) if delays else (lambda: 0)
        o = ready[rec] + math.ceil(simulator.dist(where[rec], cell) / SPEED) + extra()
        a = max(ready[actor] + math.ceil(simulator.dist(where[actor], cell) / SPEED), o + 1,
                *(last[p] + 1 for p in obj['after'])) + extra()
        lo, hi = obj['window']
        if not lo <= a <= hi or a > HOURS - 1:
            return None
        waypoints[rec].append((cell, o, {'type': 'observe', 'objective': oid}))
        action = {'type': 'strike', 'objective': oid} if obj['type'] == 'strike' else \
            {'type': 'unload', 'objective': oid, 'teams': obj['teams']}
        waypoints[actor].append((cell, a, action))
        ready[rec], where[rec], ready[actor], where[actor], last[oid] = o, cell, a, cell, a
        if obj['protected']:
            approvals.append({'objective': oid, 'hour': rng.randint(max(0, a - 3), a - 1) if delays else a - 1})
    load = {'type': 'load', 'teams': sc['units']['T1']['capacity']}
    track = {}
    for name in units:
        kind = units[name]['kind']
        if kind == 'cover' and name != 'V1':
            continue
        got = positions(waypoints[name], load if name == 'T1' else None)
        if got is None:
            return None
        track[name] = got
    for i in range(1, len([n for n in units if units[n]['kind'] == 'strike']) + 1):
        track[f'C{i}'] = (track[f'S{i}'][0], {h: None for h in range(HOURS)})
    plan = {'units': {n: [{'hour': h, 'pos': list(track[n][0][h]), 'action': track[n][1][h]} for h in range(HOURS)]
                      for n in units}, 'approvals': approvals}
    return plan, owners


def moved(plan, name):
    pos = [tuple(r['pos']) for r in plan['units'][name]]
    return sum(simulator.dist(a, b) for a, b in zip(pos, pos[1:]))


def derive_rules(sc, plan, rng):
    """Fix the rule parameters so the first plan satisfies them with small slack."""
    units = sc['units']
    cells = {}
    for name in units:
        for r in plan['units'][name]:
            cells.setdefault(tuple(r['pos']), set()).add(name)
    for name in units:
        units[name]['fuel'] = moved(plan, name) + FUEL_SLACK
    sc['fuel_pool'] = sum(moved(plan, n) for n in units) + POOL_SLACK
    for oid, obj in sc['objectives'].items():
        a = next(r['hour'] for n in units for r in plan['units'][n]
                 if r['action'] and r['action'].get('objective') == oid and r['action']['type'] in ('strike', 'unload'))
        obj['window'] = [a, min(HOURS - 1, a + rng.randint(1, 2))]
    sc['reserve_until'] = rng.randint(5, 9)
    visited = set(cells)
    zones = [{'x0': x, 'y0': y, 'x1': x + 1, 'y1': y + 1} for x in range(WIDTH - 1) for y in range(HEIGHT - 1)]
    rng.shuffle(zones)
    sc['exclusion_zones'] = []
    for z in zones:
        inside = [(x, y) for x in (z['x0'], z['x1']) for y in (z['y0'], z['y1'])]
        if not any(c in visited for c in inside) and min(simulator.dist(c, v) for c in inside for v in visited) == 1:
            sc['exclusion_zones'] = [z]
            break
    sc['corridors'] = {}
    for kid, name in (('K1', 'R1'), ('K2', 'T1')):
        own = [tuple(r['pos']) for r in plan['units'][name]]
        own = [c for c in dict.fromkeys(own) if cells[c] == {name} and c != BASE]
        if len(own) >= 2:
            sc['corridors'][kid] = [list(c) for c in own[:4]]
    tasks = [(tuple(r['pos']), n, r['hour']) for n in units for r in plan['units'][n] if r['action']]
    centers = [(max(simulator.dist((x, y), t[0]) for t in tasks), rng.random(), (x, y))
               for x in range(WIDTH) for y in range(HEIGHT)]
    radius, _, center = min(centers)
    sc['relays'] = [{'cell': list(center), 'radius': radius}]
    return bool(sc['exclusion_zones'] and sc['corridors'] and any(
        simulator.dist(tuple(r['pos']), center) > radius and not r['action']
        for n in units for r in plan['units'][n]))


def make_scenario(seed, n_plans=10):
    rng = random.Random(seed)
    for _ in range(3000):
        sc = core_scenario(rng)
        built = build_plan(sc, rng)
        if built is None:
            continue
        plan, owners = built
        if not derive_rules(sc, plan, rng) or not simulator.is_valid(simulator.run(sc, plan)):
            continue
        plans = {json.dumps(plan, sort_keys=True): plan}
        for _ in range(400):
            if len(plans) == n_plans:
                break
            extra = build_plan(sc, rng, owners, delays=True)
            if extra and simulator.is_valid(simulator.run(sc, extra[0])):
                plans.setdefault(json.dumps(extra[0], sort_keys=True), extra[0])
        if len(plans) == n_plans:
            return sc, list(plans.values())
    raise RuntimeError(f'no scenario for seed {seed}')


def main(out, n_scenarios=10, base_seed=2026):
    out = Path(out)
    (out / 'scenarios').mkdir(parents=True, exist_ok=True)
    (out / 'valid').mkdir(parents=True, exist_ok=True)
    for i in range(n_scenarios):
        sc, plans = make_scenario(base_seed + i)
        sid = f'S{i + 1:02d}'
        sc['id'], sc['seed'] = sid, base_seed + i
        (out / 'scenarios' / f'{sid}.json').write_text(json.dumps(sc, indent=1) + '\n')
        for j, plan in enumerate(plans, 1):
            plan['scenario'] = sid
            (out / 'valid' / f'{sid}_{j:02d}.json').write_text(json.dumps(plan) + '\n')
        print(sid, len(sc['units']), 'units', len(sc['objectives']), 'objectives', len(plans), 'valid plans')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data')
