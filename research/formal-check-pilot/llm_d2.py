"""Detector D2: a local language model names the rules that a plan breaks.

The model is reached through LM Studio's OpenAI-compatible server.
The prompt is prompts/d2_v1.txt.
"""
import json
import os
import re
import urllib.request

URL = os.environ.get('LMSTUDIO_URL', 'http://localhost:1234/v1/chat/completions')
MODEL = os.environ.get('LMSTUDIO_MODEL', '')
PROMPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prompts', 'd2_v1.txt')
KNOWN = {'capacity', 'fuel', 'precedence', 'window', 'zone', 'corridor', 'support', 'reserve',
         'approval', 'comm', 'order', 'budget'}


def build_prompt(scenario, plan):
    """The filled prompt for one scenario and plan."""
    with open(PROMPT) as f:
        template = f.read()
    return template.replace('{scenario}', json.dumps(scenario)).replace('{plan}', json.dumps(plan))


def ask(prompt):
    """One chat request at temperature 0; returns the reply text."""
    body = json.dumps({'model': MODEL, 'temperature': 0, 'max_tokens': 300,
                       'reasoning_effort': 'none',
                       'messages': [{'role': 'user', 'content': prompt}]}).encode()
    request = urllib.request.Request(URL, data=body, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)['choices'][0]['message']['content']


def parse(reply):
    """Rule names in the reply, or None when the reply has no readable JSON answer."""
    match = re.search(r'\{.*\}', reply, re.S)
    if not match:
        return None
    try:
        names = json.loads(match.group(0))['violated']
    except (ValueError, KeyError, TypeError):
        return None
    return {n for n in names if n in KNOWN} if isinstance(names, list) else None


def d2_flags(scenario, plan, reply_fn=ask):
    """Rule names the model reports, or None when the reply cannot be read."""
    return parse(reply_fn(build_prompt(scenario, plan)))
