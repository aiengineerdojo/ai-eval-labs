import runpy
import unittest
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs'
def load(name):
    return runpy.run_path(str(LABS / name))

class LabTests(unittest.TestCase):
    def test_wilson_boundaries_and_reference(self):
        interval = load('01_confidence_intervals.py')['wilson_interval']
        for successes in range(21):
            low, high = interval(successes, 20)
            self.assertTrue(0 <= low < high <= 1)
        low, high = interval(19, 20)
        self.assertAlmostEqual(low, .7639, places=3)
        self.assertAlmostEqual(high, .9911, places=3)
        self.assertGreater(interval(0, 20)[1], 0)
        self.assertLess(interval(20, 20)[0], 1)

    def test_eval_harness_finds_refund_pattern(self):
        m = load('02_eval_harness.py')
        rows = m['run_eval'](m['make_tickets']())
        self.assertGreater(m['rate'](rows), 0.9)             # the average looks fine
        monthly = [r for r in rows if r['kind'] == 'cancel_monthly']
        self.assertLess(m['rate'](monthly), 0.6)             # the costly slice is not
        bad = {m['pattern'](r) for r in rows if not r['ok']}
        self.assertEqual(bad, {'cancel_monthly, used <= 14 days'})
        # ground truth comes from the policy, e.g. 5 of 30 days used on $29
        t = {'intent': 'refund', 'kind': 'cancel_monthly', 'plan': 'monthly', 'days_used': 5}
        self.assertEqual(m['correct_answer'](t), '$24.17')

    def test_judge_labels_and_order(self):
        compare = load('05_llm_judge_position_bias.py')['robust_compare']
        for invalid in ('invalid', '', None, 'Tie'):
            compare.__globals__['compare'] = lambda *args: invalid
            with self.assertRaises(ValueError):
                compare('q', 'x', 'y')
        compare.__globals__['compare'] = lambda *args: 'A'
        self.assertEqual(compare('q', 'x', 'y'), 'disagreement')
        compare.__globals__['compare'] = lambda q, a, b: 'A' if a == 'correct' else 'B'
        self.assertEqual(compare('q', 'correct', 'wrong'), 'x')
        self.assertEqual(compare('q', 'wrong', 'correct'), 'y')

    def test_shared_environment_requires_recovery(self):
        m = load('agent_01_loop_and_stopping.py')
        task = {'solve_steps': 2, 'stall_at': 1}
        env = m['Environment'](task)
        self.assertEqual([env.act('advance') for _ in range(3)], [0, 0, 0])
        self.assertEqual(env.act('recover'), 0)
        self.assertEqual(env.act('advance'), 1)
        self.assertEqual(env.act('advance'), 2)
        self.assertTrue(env.done)
        self.assertFalse(m['run_naive'](task)['done'])
        self.assertEqual(m['run_hardened'](task), {'done': True, 'steps': 4})
        runner = m['run_hardened']
        runner.__globals__['BUDGET'] = 3
        self.assertEqual(runner(task), {'done': False, 'steps': 3})

    def test_identifier_punctuation_and_ranking_depth(self):
        m = load('rag_01_retrieval_recall.py')
        for identifier, doc in [('vault.export', 'd2'), ('ERR_4021', 'd3'), ('rotate_keys', 'd4')]:
            self.assertEqual(m['tokens'](identifier + '.'), m['tokens'](identifier))
            self.assertEqual(m['lexical_rank'](identifier + '.')[0], doc)
        for name in ('dense_rank', 'lexical_rank', 'hybrid_rank'):
            ranker = m[name]
            self.assertGreater(m['recall_at_k'](ranker, 3), m['recall_at_k'](ranker, 1))

if __name__ == '__main__':
    unittest.main()
