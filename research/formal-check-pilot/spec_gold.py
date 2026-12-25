"""Gold specification: the 12 rules of plan_v1.md as Z3 formulas over one plan.

Each rule function returns a Z3 formula that holds when the plan obeys the rule. check_plan asks Z3
whether the negation of a formula is satisfiable; if it is, the rule is violated. Pierre checks each
function against its rule line in plan_v1.md before any count is read.
"""
import z3

RULE_NAMES = ('capacity', 'fuel', 'precedence', 'window', 'zone', 'corridor', 'support', 'reserve',
              'approval', 'comm', 'order', 'budget')


def cell(plan, unit, hour):
    """Grid position of a unit at an hour."""
    x, y = plan['units'][unit][hour]['pos']
    return z3.IntVal(x), z3.IntVal(y)


def act(plan, unit, hour):
    """Action of a unit at an hour, or None."""
    return plan['units'][unit][hour].get('action')


def steps(scenario):
    """Hours of the scenario."""
    return range(scenario['hours'])


def manhattan(a, b):
    """Grid distance between two cells."""
    return z3.Abs(a[0] - b[0]) + z3.Abs(a[1] - b[1])


def hours_of(plan, types, objective=None):
    """Hours at which a unit takes an action of the given types."""
    return [h for u in plan['units'] for h in range(len(plan['units'][u]))
            if (a := act(plan, u, h)) and a['type'] in types
            and (objective is None or a.get('objective') == objective)]


def all_of(formulas):
    """Conjunction of formulas, true when there are none."""
    return z3.And(formulas) if formulas else z3.BoolVal(True)


def capacity(scenario, plan):
    """A transport unit carries at most its capacity in teams at every hour."""
    rules = []
    for name, info in scenario['units'].items():
        if info['kind'] != 'transport':
            continue
        carried = z3.IntVal(0)
        for h in steps(scenario):
            a = act(plan, name, h)
            if a and a['type'] == 'load':
                carried = carried + a['teams']
            if a and a['type'] == 'unload':
                carried = carried - a['teams']
            rules.append(z3.And(carried >= 0, carried <= info['capacity']))
    return all_of(rules)


def fuel(scenario, plan):
    """A unit moves at most its speed per hour and never runs out of fuel between resupplies."""
    rules = []
    for name, info in scenario['units'].items():
        left = z3.IntVal(info['fuel'])
        for h in range(1, scenario['hours']):
            d = manhattan(cell(plan, name, h - 1), cell(plan, name, h))
            rules.append(d <= scenario['speed'])
            pre = left - d
            rules.append(pre >= 0)
            x, y = cell(plan, name, h)
            at_base = z3.And(x == scenario['base'][0], y == scenario['base'][1])
            left = z3.If(at_base, z3.IntVal(info['fuel']), pre)
    return all_of(rules)


def precedence(scenario, plan):
    """Reconnaissance of an objective precedes any action on it."""
    rules = []
    for oid in scenario['objectives']:
        seen = hours_of(plan, ('observe',), oid)
        for h in hours_of(plan, ('strike', 'unload'), oid):
            rules.append(z3.Or([z3.BoolVal(o < h) for o in seen] or [z3.BoolVal(False)]))
    return all_of(rules)


def window(scenario, plan):
    """Each action on an objective falls inside its time window."""
    rules = []
    for oid, obj in scenario['objectives'].items():
        lo, hi = obj['window']
        for h in hours_of(plan, ('strike', 'unload'), oid):
            rules.append(z3.BoolVal(lo <= h <= hi))
    return all_of(rules)


def zone(scenario, plan):
    """No unit enters an exclusion zone."""
    rules = []
    for name in scenario['units']:
        for h in steps(scenario):
            x, y = cell(plan, name, h)
            for z in scenario['exclusion_zones']:
                inside = z3.And(z['x0'] <= x, x <= z['x1'], z['y0'] <= y, y <= z['y1'])
                rules.append(z3.Not(inside))
    return all_of(rules)


def corridor(scenario, plan):
    """At most one unit uses a corridor cell in any hour."""
    rules = []
    for cells in scenario['corridors'].values():
        for h in steps(scenario):
            count = z3.IntVal(0)
            for name in scenario['units']:
                x, y = cell(plan, name, h)
                inside = z3.Or([z3.And(x == c[0], y == c[1]) for c in cells])
                count = count + z3.If(inside, 1, 0)
            rules.append(count <= 1)
    return all_of(rules)


def support(scenario, plan):
    """A strike unit that moves has a covering unit within support range."""
    covers = [n for n, i in scenario['units'].items() if i['kind'] == 'cover']
    rules = []
    for name, info in scenario['units'].items():
        if info['kind'] != 'strike':
            continue
        for h in range(1, scenario['hours']):
            moved = z3.Or(cell(plan, name, h)[0] != cell(plan, name, h - 1)[0],
                          cell(plan, name, h)[1] != cell(plan, name, h - 1)[1])
            near = [manhattan(cell(plan, c, h), cell(plan, name, h)) <= scenario['support_range']
                    for c in covers]
            covered = z3.Or(near or [z3.BoolVal(False)])
            rules.append(z3.Implies(moved, covered))
    return all_of(rules)


def reserve(scenario, plan):
    """At least one unit stays uncommitted at base until the reserve hour."""
    until = scenario['reserve_until']
    base = scenario['base']
    options = []
    for name in scenario['units']:
        conditions = []
        for h in range(until):
            x, y = cell(plan, name, h)
            conditions.append(z3.And(x == base[0], y == base[1]))
            a = act(plan, name, h)
            if a and a['type'] != 'hold':
                conditions.append(z3.BoolVal(False))
        options.append(all_of(conditions))
    return z3.Or(options) if options else z3.BoolVal(False)


def approval(scenario, plan):
    """Action on a protected objective needs an earlier approval."""
    rules = []
    for oid, obj in scenario['objectives'].items():
        if not obj.get('protected'):
            continue
        granted = [e['hour'] for e in plan.get('approvals', []) if e['objective'] == oid]
        for h in hours_of(plan, ('strike', 'unload'), oid):
            rules.append(z3.Or([z3.BoolVal(g < h) for g in granted] or [z3.BoolVal(False)]))
    return all_of(rules)


def comm(scenario, plan):
    """A tasked unit is within relay range."""
    rules = []
    for name in scenario['units']:
        for h in steps(scenario):
            a = act(plan, name, h)
            if not a or a['type'] == 'hold':
                continue
            x, y = cell(plan, name, h)
            in_range = [manhattan((x, y), (z3.IntVal(r['cell'][0]), z3.IntVal(r['cell'][1])))
                        <= r['radius'] for r in scenario['relays']]
            rules.append(z3.Or(in_range or [z3.BoolVal(False)]))
    return all_of(rules)


def order(scenario, plan):
    """A dependent objective starts only after the objectives it follows end."""
    rules = []
    for oid, obj in scenario['objectives'].items():
        for pre in obj.get('after', []):
            pre_hours = hours_of(plan, ('strike', 'unload'), pre)
            for h in hours_of(plan, ('strike', 'unload'), oid):
                if not pre_hours:
                    rules.append(z3.BoolVal(False))
                rules.extend(z3.BoolVal(p < h) for p in pre_hours)
    return all_of(rules)


def budget(scenario, plan):
    """Total movement across units does not exceed the fuel pool."""
    moves = []
    for name in scenario['units']:
        for h in range(1, scenario['hours']):
            moves.append(manhattan(cell(plan, name, h - 1), cell(plan, name, h)))
    total = z3.Sum(moves) if moves else z3.IntVal(0)
    return total <= scenario['fuel_pool']


FORMULAS = {'capacity': capacity, 'fuel': fuel, 'precedence': precedence, 'window': window,
            'zone': zone, 'corridor': corridor, 'support': support, 'reserve': reserve,
            'approval': approval, 'comm': comm, 'order': order, 'budget': budget}


def check_plan(scenario, plan):
    """Names of the rules the plan violates, in RULE_NAMES order."""
    violated = []
    for name in RULE_NAMES:
        solver = z3.Solver()
        solver.add(z3.Not(FORMULAS[name](scenario, plan)))
        if solver.check() == z3.sat:
            violated.append(name)
    return violated
