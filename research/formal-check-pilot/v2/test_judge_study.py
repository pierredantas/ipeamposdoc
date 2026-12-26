"""Tests for the judge-only study scripts, run on the version 1 data with a stand-in judge."""
import csv
import os
import tempfile
import unittest

import analyze_judge
import natural_plans
import run_judge

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')


def silent(_model, _mode, _prompt):
    """A judge that never flags."""
    return {'message': {'content': '{"violated": false}'}, 'finish_reason': 'stop'}


class JudgeStudyTest(unittest.TestCase):
    """Case selection, prompt, scoring and resume."""
    def test_verdict_takes_the_last_answer(self):
        """Verdict takes the last answer."""
        self.assertEqual(run_judge.verdict('{"violated": true} no, {"violated": false}'), 'false')
        self.assertEqual(run_judge.verdict('cut off'), 'unreadable')

    def test_rule_text_has_twelve_rules(self):
        """Rule text has twelve rules."""
        self.assertEqual(len(run_judge.rules()), 12)

    def test_prompt_hides_labels(self):
        """Prompt hides labels."""
        plan = {'units': {}, 'injected': {'rule': 'zone'}, 'writer': 'some-model'}
        prompt = run_judge.build_prompt('working', 'zone', 'text', {}, plan)
        self.assertNotIn('injected', prompt)
        self.assertNotIn('some-model', prompt)
        self.assertIn('hour by hour', prompt)

    def test_run_resumes_and_scores(self):
        """Run resumes and scores."""
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'run.csv')
            run_judge.main('m', 'direct', DATA, tmp + '/none', out, ask_fn=silent)
            run_judge.main('m', 'direct', DATA, tmp + '/none', out, ask_fn=silent)
            with open(out, newline='') as handle:
                rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 105 + 40 * 12)
        self.assertEqual(analyze_judge.misses(rows, 'injected'), (105, 105))
        self.assertEqual(analyze_judge.rejected(rows, 'valid'), (0, 40))
        self.assertEqual(analyze_judge.h2(rows), 'rejected')
        self.assertEqual(analyze_judge.h1(rows, rows), 'rejected')

    def test_unreadable_counts_as_wrong(self):
        """Unreadable counts as wrong."""
        for truth in ('violated', 'valid'):
            self.assertTrue(analyze_judge.wrong({'truth': truth, 'verdict': 'unreadable'}))

    def test_bad_plan_replies(self):
        """Bad plan replies."""
        self.assertIsNone(natural_plans.parse_plan('no plan here'))
        self.assertEqual(natural_plans.status({}, None), 'unreadable')


    def test_ill_formed_actions_are_blanked(self):
        """A strike by a recon unit is removed, and the simulator then finds nothing ill formed."""
        scenario = analyze_judge.analyze.load(f'{DATA}/scenarios/S01.json')
        plan = analyze_judge.analyze.load(f'{DATA}/valid/S01_01.json')
        plan['units']['R1'][1]['action'] = {'type': 'strike', 'objective': 'O1'}
        self.assertEqual(natural_plans.drop_ill_formed(scenario, plan), 1)
        self.assertIsNone(plan['units']['R1'][1]['action'])
        self.assertEqual(natural_plans.drop_ill_formed(scenario, plan), 0)


    def test_attempts_are_not_retried(self):
        """An unreadable reply still counts as the one try."""
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(natural_plans.attempted(tmp), set())
            with open(os.path.join(tmp, 'attempts.jsonl'), 'w') as handle:
                handle.write('{"name": "S01_m_1", "status": "unreadable"}\n')
            self.assertEqual(natural_plans.attempted(tmp), {'S01_m_1'})


    def test_cut_off_reply_has_no_verdict(self):
        """A reply that hit the length limit is unreadable even if it echoes the answer form."""
        self.assertEqual(run_judge.verdict('{"violated": false}', 'length'), 'unreadable')

    def test_cut_row_is_redone_and_analysis_needs_every_check(self):
        """Resume drops a half row; the analysis refuses a run with a check missing."""
        with tempfile.TemporaryDirectory() as tmp:
            out, none = os.path.join(tmp, 'run.csv'), tmp + '/none'
            run_judge.main('m', 'direct', DATA, none, out, ask_fn=silent)
            with open(out, 'rb+') as handle:
                handle.truncate(os.path.getsize(out) - 20)
            with self.assertRaises(SystemExit):
                analyze_judge.report(DATA, none, [out])
            run_judge.main('m', 'direct', DATA + '/.', none, out, ask_fn=silent)
            self.assertIn('## Hypotheses', analyze_judge.report(DATA, none, [out]))
            with self.assertRaises(SystemExit):
                run_judge.main('m', 'working', DATA, none, out, ask_fn=silent)

    def test_rules_state_what_the_simulator_checks(self):
        """Corridor is per corridor, and capacity covers unloading what is not carried."""
        text = run_judge.rules()
        self.assertIn('all the cells of that corridor', text['corridor'])
        self.assertIn('never unloads more', text['capacity'])


if __name__ == '__main__':
    unittest.main()
