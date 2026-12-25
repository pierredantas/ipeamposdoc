"""Detector D1: ad hoc checks in the style of the literature.

Covers the schema, grid bounds, and three rule types (window,
precedence, budget). The rule types are a proposal until Pierre approves them.
"""
from simulator import dist
from spec_gold import check_plan

COVERED = ('window', 'precedence', 'budget')
ACTING = ('strike', 'unload')


def schema_ok(scenario, plan):
    """Units, hours, and grid bounds match the scenario."""
    units = plan.get('units', {})
    if set(units) != set(scenario['units']):
        return False
    width, height = scenario['grid']
    for rows in units.values():
        if len(rows) != scenario['hours']:
            return False
        for row in rows:
            x, y = row['pos']
            if not (0 <= x < width and 0 <= y < height):
                return False
    return True


def actions(plan):
    """Yield (hour, action) for every unit action in the plan."""
    for rows in plan['units'].values():
        for row in rows:
            if row.get('action'):
                yield row['hour'], row['action']


def over_budget(scenario, plan):
    """Total movement exceeds the fuel pool."""
    moved = 0
    for rows in plan['units'].values():
        for prev, cur in zip(rows, rows[1:]):
            moved += dist(tuple(prev['pos']), tuple(cur['pos']))
    return moved > scenario['fuel_pool']


def d1_flags(scenario, plan):
    """Rule types D1 checks that the plan violates."""
    if not schema_ok(scenario, plan):
        return {'schema'}
    flags = set()
    acted, seen = {}, {}
    for hour, action in actions(plan):
        oid = action.get('objective')
        if action['type'] in ACTING:
            acted.setdefault(oid, []).append(hour)
        elif action['type'] == 'observe':
            seen.setdefault(oid, []).append(hour)
    for oid, hours in acted.items():
        first = min(hours)
        if not any(h < first for h in seen.get(oid, [])):
            flags.add('precedence')
        lo, hi = scenario['objectives'][oid]['window']
        if any(not lo <= h <= hi for h in hours):
            flags.add('window')
    if over_budget(scenario, plan):
        flags.add('budget')
    return flags


def d3_flags(scenario, plan):
    """Rule types the gold specification finds violated."""
    return set(check_plan(scenario, plan))
