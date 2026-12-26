"""Local models write their own plans for the judge-only study (plan_v2_judge.md, Data sets).

Usage: python3 v2/natural_plans.py MODEL_ID DATA_DIR OUT_DIR [PLANS_PER_SCENARIO]
"""
import glob
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import llm_d2  # pylint: disable=wrong-import-position,import-error
import simulator  # pylint: disable=wrong-import-position,import-error

TEMPERATURE = 0.7

TEMPLATE = """You write a plan for a scheduling puzzle on a grid. The plan
must complete every objective and keep every rule.

Rules:
{rules}
How to complete an objective: a strike objective needs one "strike" by a strike unit on its cell.
An insert objective needs "unload" actions by a transport unit on its cell that add up to its number of teams; the transport loads teams at base
with "load" first. A "recon" unit makes "observe" actions on the objective's cell.

Scenario:
{scenario}

Answer with one JSON object only, in this form:
{{"units": {{"<unit name>": [{{"hour": 0, "pos": [0, 0], "action": null}}, ...]}},
"approvals": [{{"objective": "<id>", "hour": <hour>}}]}}

Give every unit one row for every hour from 0 to {last}. Every unit starts at base at hour 0. "action" is null or one of
{{"type": "observe", "objective": "<id>"}}, {{"type": "strike", "objective": "<id>"}},
{{"type": "load", "teams": <n>}}, {{"type": "unload", "objective": "<id>", "teams": <n>}}.
"""


def rules_text():
    """The version 2 rules as text."""
    with open(os.path.join(HERE, 'rules_v2.txt')) as handle:
        return handle.read()


def parse_plan(reply):
    """The plan in the reply, or None when it holds no JSON object."""
    found = re.search(r'\{.*\}', reply, re.S)
    if not found:
        return None
    try:
        plan = json.loads(found.group(0))
    except ValueError:
        return None
    return plan if isinstance(plan, dict) else None


def status(scenario, plan):
    """The simulator's reading of a plan, or 'unreadable' for one it cannot take."""
    if plan is None:
        return 'unreadable'
    try:
        return simulator.run(scenario, plan)['status']
    except (TypeError, KeyError, AttributeError, ValueError):
        return 'unreadable'


def schema(scenario):
    """The reply format: it fixes the shape of a plan and none of its choices."""
    integer = {'type': 'integer'}
    objective = {'type': 'string', 'enum': list(scenario['objectives'])}

    def obj(**props):
        return {'type': 'object', 'properties': props, 'required': list(props),
                'additionalProperties': False}

    def kind(*names):
        return {'type': 'string', 'enum': list(names)}

    action = {'anyOf': [{'type': 'null'},
                        obj(type=kind('observe', 'strike'), objective=objective),
                        obj(type=kind('load'), teams=integer),
                        obj(type=kind('unload'), objective=objective, teams=integer)]}
    pos = {'type': 'array', 'items': integer, 'minItems': 2, 'maxItems': 2}
    rows = {'type': 'array', 'items': obj(hour=integer, pos=pos, action=action),
            'minItems': scenario['hours'], 'maxItems': scenario['hours']}
    return obj(units=obj(**{name: rows for name in scenario['units']}),
               approvals={'type': 'array', 'items': obj(objective=objective, hour=integer)})


def drop_ill_formed(scenario, plan):
    """Blanks the actions the simulator ignores, so the judge reads the plan the simulator reads."""
    ill = simulator.run(scenario, plan)['ill_formed']
    where = {(i['unit'], i['hour']) for i in ill}
    for unit, rows in plan['units'].items():
        for row in rows:
            if (unit, row['hour']) in where:
                row['action'] = None
    return len(ill)


def ask(model, prompt, seed, shape):
    """One plan request."""
    body = json.dumps({'model': model, 'temperature': TEMPERATURE, 'seed': seed,
                       'max_tokens': 5500, 'reasoning_effort': 'none',
                       'response_format': {'type': 'json_schema', 'json_schema':
                                           {'name': 'plan', 'strict': True, 'schema': shape}},
                       'messages': [{'role': 'user', 'content': prompt}]}).encode()
    request = urllib.request.Request(llm_d2.URL, data=body,
                                     headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)['choices'][0]


def save(plan, target):
    """Write through a temporary file, so a crash never leaves half a plan."""
    with open(f'{target}.tmp', 'w') as handle:
        handle.write(json.dumps(plan) + '\n')
    os.replace(f'{target}.tmp', target)


def attempt(model, scenario, number, out, name):
    """One plan: save it when the simulator can read it, then log the reply."""
    shown = {k: v for k, v in scenario.items() if k not in ('id', 'seed')}
    prompt = TEMPLATE.format(rules=rules_text(), scenario=json.dumps(shown),
                             last=scenario['hours'] - 1)
    choice = ask(model, prompt, number, schema(scenario))
    reply = choice['message']['content']
    plan = parse_plan(reply)
    got = status(scenario, plan)
    blanked = 0
    if got == 'ok':
        for rows in plan['units'].values():
            rows.sort(key=lambda row: row['hour'])
        blanked = drop_ill_formed(scenario, plan)
        plan.update(scenario=scenario['id'], writer=model)
        save(plan, f'{out}/{name}.json')
    with open(f'{out}/attempts.jsonl', 'a') as handle:
        handle.write(json.dumps({'name': name, 'writer': model, 'status': got,
                                 'finish': choice['finish_reason'], 'blanked_actions': blanked,
                                 'reply': reply}) + '\n')
    return got


def attempts(out):
    """The logged attempts, skipping a line cut short by a crash."""
    if not os.path.exists(f'{out}/attempts.jsonl'):
        return []
    entries = []
    with open(f'{out}/attempts.jsonl') as handle:
        for line in handle:
            try:
                entries.append(json.loads(line))
            except ValueError:
                continue
    return entries


def attempted(out):
    """Names already asked for: each gets one try."""
    return {entry['name'] for entry in attempts(out)}


def main(model, data, out, per_scenario=2):
    """Writes readable plans to OUT_DIR and every attempt to OUT_DIR/attempts.jsonl."""
    os.makedirs(out, exist_ok=True)
    slug = re.sub(r'[^a-z0-9]+', '-', model.lower()).strip('-')
    tried = attempted(out)
    if os.path.exists(f'{out}/attempts.jsonl'):
        with open(f'{out}/attempts.jsonl', 'rb+') as handle:
            handle.seek(0, os.SEEK_END)
            if handle.tell():
                handle.seek(-1, os.SEEK_END)
                if handle.read(1) != b'\n':
                    handle.write(b'\n')
    for path in sorted(glob.glob(f'{data}/scenarios/*.json')):
        with open(path) as handle:
            scenario = json.load(handle)
        for number in range(1, per_scenario + 1):
            name = f"{scenario['id']}_{slug}_{number}"
            if name not in tried and not os.path.exists(f'{out}/{name}.json'):
                print(name, attempt(model, scenario, number, out, name), flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:4], *(int(a) for a in sys.argv[4:5]))
