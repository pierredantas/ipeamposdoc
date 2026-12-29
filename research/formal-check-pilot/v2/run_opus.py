"""The hosted judge of the 2026-12-29 amendment, run through the Claude Code command line.

Usage: python3 v2/run_opus.py OUT_CSV
"""
import json
import subprocess
import sys
import tempfile

import run_judge

MODEL = 'claude-opus-5-6'
SYSTEM = 'You check plans against rules. Follow the instructions in the message exactly.'
COMMAND = ['claude', '-p', '--model', MODEL, '--tools', '', '--setting-sources', '', '--strict-mcp-config',
           '--disable-slash-commands', '--no-session-persistence', '--system-prompt', SYSTEM, '--output-format', 'json']
BLOCKED = ("can't respond to this message", 'safety classifier')
IN_A_ROW, IN_TOTAL = 10, 60


def reply_of(answer):
    """Text and finish reason; a blocked reply or one served by another model is a refusal."""
    text = answer.get('result', '')
    others = [m for m in answer.get('modelUsage', {}) if not m.startswith(MODEL)]
    if others or any(mark in text for mark in BLOCKED):
        return text, 'refused'
    if answer.get('is_error'):
        raise RuntimeError(text[-500:])
    return text, 'stop'


def make_ask():
    """An ask function for run_judge that stops the run when refusals pile up."""
    seen = {'row': 0, 'total': 0}

    def ask(_model, _mode, prompt):
        if seen['row'] >= IN_A_ROW or seen['total'] >= IN_TOTAL:
            sys.exit(f"stopped: {seen['row']} refusals in a row, {seen['total']} in total")
        with tempfile.TemporaryDirectory() as empty:
            done = subprocess.run(COMMAND, input=prompt, capture_output=True, text=True, cwd=empty,
                                  timeout=900, check=False)
        try:
            answer = json.loads(done.stdout)
        except json.JSONDecodeError as error:
            raise RuntimeError((done.stdout + done.stderr)[-500:]) from error
        text, finish = reply_of(answer)
        seen['row'] = seen['row'] + 1 if finish == 'refused' else 0
        seen['total'] += finish == 'refused'
        return {'message': {'content': text}, 'finish_reason': finish}

    return ask


if __name__ == '__main__':
    run_judge.main(MODEL, 'working', 'data_v2', 'no-natural-plans', sys.argv[1], make_ask())
