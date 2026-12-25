"""Oracle for the formal-check pilot: runs a plan against a scenario and reports every rule violation.

Written before any detector (plan_v1.md, Ground truth). It does not import the detectors or the Z3 specification.
"""

RULES = ('capacity', 'fuel', 'precedence', 'window', 'zone', 'corridor', 'support', 'reserve', 'approval', 'comm',
         'order', 'budget')
ACTIONS = ('hold', 'load', 'unload', 'observe', 'strike', 'report')
KIND_OF_ACTION = {'observe': 'recon', 'strike': 'strike', 'load': 'transport', 'unload': 'transport'}


def dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def in_zone(cell, zone):
    return zone['x0'] <= cell[0] <= zone['x1'] and zone['y0'] <= cell[1] <= zone['y1']


def structure_problems(scenario, plan):
    """Errors that make the plan unreadable; no rule is evaluated when any exists."""
    problems = []
    width, height = scenario['grid']
    hours = scenario['hours']
    units = plan.get('units')
    if not isinstance(units, dict):
        return ['units is not an object']
    for name in scenario['units']:
        if name not in units:
            problems.append(f'unit {name} missing')
    for name, rows in units.items():
        if name not in scenario['units']:
            problems.append(f'unknown unit {name}')
            continue
        if not isinstance(rows, list):
            problems.append(f'{name}: not a list')
            continue
        seen = {}
        for row in rows:
            ok = (isinstance(row, dict) and isinstance(row.get('hour'), int) and isinstance(row.get('pos'), list)
                  and len(row['pos']) == 2 and all(isinstance(v, int) for v in row['pos']))
            if not ok:
                problems.append(f'{name}: malformed row {row!r}')
                continue
            if not 0 <= row['hour'] < hours:
                problems.append(f'{name}: hour {row["hour"]} out of range')
            elif row['hour'] in seen:
                problems.append(f'{name}: hour {row["hour"]} listed twice')
            else:
                seen[row['hour']] = row
            x, y = row['pos']
            if not (0 <= x < width and 0 <= y < height):
                problems.append(f'{name}: hour {row["hour"]} off the grid')
        for h in range(hours):
            if h not in seen:
                problems.append(f'{name}: hour {h} missing')
        if 0 in seen and seen[0]['pos'] != list(scenario['base']):
            problems.append(f'{name}: does not start at base')
    for entry in plan.get('approvals', []):
        if not (isinstance(entry, dict) and entry.get('objective') in scenario['objectives']
                and isinstance(entry.get('hour'), int)):
            problems.append(f'bad approval {entry!r}')
    return problems


def read_plan(plan):
    pos, act = {}, {}
    for name, rows in plan['units'].items():
        pos[name] = {r['hour']: tuple(r['pos']) for r in rows}
        act[name] = {r['hour']: r.get('action') for r in rows}
    return pos, act


def valid_actions(scenario, pos, act):
    """Actions that do something. Anything else is reported as ill formed and treated as a hold."""
    good, ill = [], []
    for name, by_hour in act.items():
        kind = scenario['units'][name]['kind']
        for h, a in sorted(by_hour.items()):
            if a is None or a.get('type') == 'hold':
                continue
            t = a.get('type')
            cell = pos[name][h]
            obj = scenario['objectives'].get(a.get('objective'))
            reason = None
            if t not in ACTIONS:
                reason = f'unknown action {t!r}'
            elif t in KIND_OF_ACTION and KIND_OF_ACTION[t] != kind:
                reason = f'{kind} cannot {t}'
            elif t in ('observe', 'strike', 'unload') and (obj is None or tuple(obj['cell']) != cell):
                reason = f'{t} away from objective {a.get("objective")!r}'
            elif t == 'strike' and obj['type'] != 'strike':
                reason = 'strike on an insert objective'
            elif t == 'unload' and obj['type'] != 'insert':
                reason = 'unload at a strike objective'
            elif t in ('load', 'unload') and not (isinstance(a.get('teams'), int) and a['teams'] > 0):
                reason = f'{t} without a team count'
            elif t == 'load' and cell != tuple(scenario['base']):
                reason = 'load away from base'
            if reason:
                ill.append({'unit': name, 'hour': h, 'detail': reason})
            else:
                good.append((name, h, a))
    return good, ill


def run(scenario, plan):
    problems = structure_problems(scenario, plan)
    if problems:
        return {'status': 'malformed', 'problems': problems}
    pos, act = read_plan(plan)
    actions, ill = valid_actions(scenario, pos, act)
    hours, base, speed = scenario['hours'], tuple(scenario['base']), scenario['speed']
    out = []

    def flag(rule, unit, hour, detail):
        out.append({'rule': rule, 'unit': unit, 'hour': hour, 'detail': detail})

    task_hours = {(n, h) for n, h, a in actions if a['type'] != 'hold'}
    action_hours = {}
    for n, h, a in actions:
        if a['type'] in ('strike', 'unload'):
            action_hours.setdefault(a['objective'], []).append(h)

    moved_total = 0
    for name, info in scenario['units'].items():
        fuel = info['fuel']
        for h in range(1, hours):
            d = dist(pos[name][h - 1], pos[name][h])
            moved_total += d
            if d > speed:
                flag('fuel', name, h, f'moved {d} cells, speed is {speed}')
            fuel -= d
            if fuel < 0:
                flag('fuel', name, h, 'fuel exhausted')
                fuel = 0
            if pos[name][h] == base:
                fuel = info['fuel']
    if moved_total > scenario['fuel_pool']:
        flag('budget', None, None, f'{moved_total} cells moved, pool is {scenario["fuel_pool"]}')

    for name, info in scenario['units'].items():
        if info['kind'] != 'transport':
            continue
        carried = 0
        for h in range(hours):
            for n, hh, a in actions:
                if n == name and hh == h and a['type'] == 'load':
                    carried += a['teams']
                if n == name and hh == h and a['type'] == 'unload':
                    carried -= a['teams']
            if carried > info['capacity']:
                flag('capacity', name, h, f'carrying {carried}, capacity {info["capacity"]}')
            if carried < 0:
                flag('capacity', name, h, 'unloads more teams than carried')
                carried = 0

    for oid, hs in action_hours.items():
        first = min(hs)
        seen = [h for n, h, a in actions if a['type'] == 'observe' and a['objective'] == oid]
        if not any(h < first for h in seen):
            flag('precedence', None, first, f'{oid} acted on before any observation')
        lo, hi = scenario['objectives'][oid]['window']
        for h in hs:
            if not lo <= h <= hi:
                flag('window', None, h, f'{oid} acted on at hour {h}, window {lo} to {hi}')
        if scenario['objectives'][oid]['protected']:
            approvals = [e['hour'] for e in plan.get('approvals', []) if e['objective'] == oid]
            if not any(h < first for h in approvals):
                flag('approval', None, first, f'{oid} acted on without an earlier approval')
        for pre in scenario['objectives'][oid].get('after', []):
            if pre not in action_hours or max(action_hours[pre]) >= first:
                flag('order', None, first, f'{oid} starts before {pre} ends')

    for name in scenario['units']:
        for h in range(hours):
            for zone in scenario['exclusion_zones']:
                if in_zone(pos[name][h], zone):
                    flag('zone', name, h, f'in exclusion zone at {pos[name][h]}')
    for kid, cells in scenario['corridors'].items():
        cells = {tuple(c) for c in cells}
        for h in range(hours):
            inside = [n for n in scenario['units'] if pos[n][h] in cells]
            if len(inside) > 1:
                flag('corridor', None, h, f'{",".join(sorted(inside))} share corridor {kid}')

    covers = [n for n, i in scenario['units'].items() if i['kind'] == 'cover']
    for name, info in scenario['units'].items():
        if info['kind'] != 'strike':
            continue
        for h in range(1, hours):
            if pos[name][h] != pos[name][h - 1]:
                if not any(dist(pos[name][h], pos[c][h]) <= scenario['support_range'] for c in covers):
                    flag('support', name, h, 'strike unit moves with no cover in range')

    held = [n for n in scenario['units']
            if all(pos[n][h] == base and (n, h) not in task_hours for h in range(scenario['reserve_until']))]
    if not held:
        flag('reserve', None, None, f'no unit stays uncommitted at base until hour {scenario["reserve_until"]}')

    for name, h in sorted(task_hours):
        if not any(dist(pos[name][h], tuple(r['cell'])) <= r['radius'] for r in scenario['relays']):
            flag('comm', name, h, f'tasked at {pos[name][h]} out of relay range')

    unmet = []
    for oid, obj in scenario['objectives'].items():
        if obj['type'] == 'strike':
            done = any(a['type'] == 'strike' and a['objective'] == oid for n, h, a in actions)
        else:
            done = sum(a['teams'] for n, h, a in actions if a['type'] == 'unload' and a['objective'] == oid) \
                >= obj['teams']
        if not done:
            unmet.append(oid)
    return {'status': 'ok', 'ill_formed': ill, 'violations': out, 'rules_violated': sorted({v['rule'] for v in out}),
            'complete': not unmet, 'unmet': unmet}


def is_valid(result):
    return result['status'] == 'ok' and not result['ill_formed'] and not result['violations'] and result['complete']
