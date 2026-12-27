"""Scene 90 (19 subscenes plus t1144u 7000 retries) Wan 3.0 30 s in the shared queue."""
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import queue_readiness as qr  # noqa: E402

LETTERS = 'ABCDEFGHIJKLMNOPQRS'
IDS = [f'S90{c}-WAN30' for c in LETTERS]
R2 = ['S90A-WAN30-R2', 'S90E-WAN30-R2']
# Owner 09.12.2026 12:25 МСК: third same-input attempts, placed right before S90S-WAN30.
R3 = ['S90A-WAN30-R3', 'S90E-WAN30-R3']
# Historical front order: A–L, then authorized 7000 retries, then M–S (t1144u); R3 right before S.
FRONT = IDS[:12] + R2 + IDS[12:18] + R3 + IDS[18:]
BOARD = '1a6244cf1ae747ef847d949a80d6133c'
# 10.12.2026 17:20 МСК S90S отправлена; пункты сцены 90 позже ушли из живого items в archived_items.
SUBMITTED = {
    'S90A-WAN30': 'ea7f9250a0aa4237a493dfb5fb4f7a7d',
    'S90B-WAN30': '4d8b0b33f1ce46598f4b33486c95efde',
    'S90C-WAN30': '741d79c3554642ce99532de842ed057b',
    'S90D-WAN30': 'd19ab72376bc441bb53e79bd511c71fd',
    'S90E-WAN30': 'adaa059e3d68496d91c851318d7fc6a9',
    'S90F-WAN30': '4c719d7afb1c4dd6aaac4644c5b755f3',
    'S90G-WAN30': 'c6cd02fdae1c400c87094f53dfe975d4',
    'S90H-WAN30': 'c271517a213f4cf193384e5118d39a8c',
    'S90I-WAN30': 'bcf02f7360464aa588302e69871a89af',
    'S90J-WAN30': '3b8b51d8cac04921b249600e68f73364',
    'S90K-WAN30': '62a35beb460d4515b28dbe86bbc88c5c',
    'S90L-WAN30': '289129545eb14ff29a50078ac44e2eb8',
    'S90A-WAN30-R2': '213621ff64934f969922e45fcc7b4e2c',
    'S90E-WAN30-R2': 'a5789bd9acf24856bd53026fcd363508',
    'S90M-WAN30': 'fe601a3f173a446ea184ea1383eb67bd',
    'S90N-WAN30': '6db72e80c48b4d0a848434e9497cf785',
    'S90O-WAN30': '89a2de9849274d27b273affb1f380193',
    'S90P-WAN30': 'd47ee66c8e1049c7853d7a9f16cd80bc',
    'S90Q-WAN30': 'df07d827699542cca018abfa505943a8',
    'S90R-WAN30': '1ecdf6b917e148c2a0796d74f59a1994',
    'S90A-WAN30-R3': 'ed86e4d768a54d0fb36a1a0f1bc3ef7a',
    'S90E-WAN30-R3': '9856f28497a543448c57091b6876f001',
    'S90S-WAN30': '21014d1befef4d5ab73052bcc789a02d',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def recorded_queue_items(queue, root=ROOT):
    """Live items win; archived full records keep settings after the weekly trim."""
    archive_rel = queue.get('archived_items_file') or 'archive/ops/topview-launch-queue-archive.json'
    archive = json.loads((root / archive_rel).read_text(encoding='utf-8'))
    by_id = {}
    for item in archive.get('items') or []:
        if isinstance(item, dict) and item.get('id'):
            by_id[item['id']] = item
    for item in queue.get('archived_items') or []:
        if isinstance(item, dict) and item.get('id') and item['id'] not in by_id:
            by_id[item['id']] = item
    for item in queue.get('items') or []:
        if isinstance(item, dict) and item.get('id'):
            by_id[item['id']] = item
    return by_id


class Scene90QueueTests(unittest.TestCase):
    def setUp(self):
        self.queue = json.loads((ROOT / 'ops/topview-launch-queue.json').read_text(encoding='utf-8'))
        recorded = recorded_queue_items(self.queue)
        self.items = {iid: recorded[iid] for iid in FRONT if iid in recorded}
        self.live_ids = [i['id'] for i in self.queue['items'] if str(i['id']).startswith('S90')]
        self.stub_ids = [i['id'] for i in self.queue.get('archived_items') or [] if str(i.get('id', '')).startswith('S90')]

    def test_nineteen_items_in_order(self):
        self.assertEqual(list(self.items), FRONT)
        self.assertEqual(self.live_ids, [])
        self.assertEqual(sorted(self.stub_ids), sorted(set(self.stub_ids)))
        for iid in FRONT:
            self.assertIn(iid, self.stub_ids, iid)
        prios = [self.items[i]['priority'] for i in FRONT]
        self.assertEqual(prios, sorted(prios))
        self.assertEqual(len(set(prios)), 23)
        self.assertEqual(FRONT[FRONT.index('S90L-WAN30') + 1:FRONT.index('S90L-WAN30') + 3], R2)

    def test_launch_settings(self):
        for item in self.items.values():
            self.assertEqual((item['model'], item['mode'], item['duration_seconds']), ('Wan 3.0', 'omni_reference', 30))
            self.assertEqual((item['actual_resolution'], item['aspect_ratio'], item['quantity']), (720, '16:9', 1))
            self.assertEqual((item['board_id'], item['max_credits'], item['max_new_submissions']), (BOARD, 0, 1))
            self.assertTrue(item['unlimited_mode_required'] and item['paid_fallback_forbidden'])
            self.assertFalse(item['automatic_retry'])
        for iid, tid in SUBMITTED.items():
            item = self.items[iid]
            self.assertEqual(item['state'], 'submitted', iid)
            self.assertEqual(item['task_id'], tid)
        for iid in R2:
            self.assertTrue(self.items[iid]['owner_retry_authorized'], iid)
            self.assertEqual(self.items[iid]['attempt'], 2)
            self.assertIsNone(self.items[iid]['blocker'], iid)
        for iid in R3:
            self.assertTrue(self.items[iid]['owner_retry_authorized'], iid)
            self.assertEqual(self.items[iid]['attempt'], 3)
            self.assertIsNone(self.items[iid]['blocker'], iid)
        self.assertEqual(self.items['S90A-WAN30']['final_status'], 'fail')
        self.assertEqual(self.items['S90A-WAN30']['error_code'], '7000')
        self.assertEqual(self.items['S90B-WAN30']['final_status'], 'success')
        self.assertEqual(self.items['S90C-WAN30']['final_status'], 'success')
        self.assertEqual(self.items['S90D-WAN30']['final_status'], 'success')
        self.assertEqual(self.items['S90E-WAN30']['final_status'], 'fail')
        self.assertEqual(self.items['S90E-WAN30']['error_code'], '7000')
        self.assertEqual(self.items['S90F-WAN30']['final_status'], 'success')

    def test_prompt_and_inputs_match_master_and_request_file(self):
        master = (ROOT / 'video-prompts.md').read_text(encoding='utf-8')
        for c in LETTERS:
            item = self.items[f'S90{c}-WAN30']
            req = json.loads((ROOT / item['request_file']).read_text(encoding='utf-8'))['what_goes_out']
            a = master.find(f'<a id="scene-90{c}"></a>')
            nxt = master.find('<a id="scene-90', a + 10)
            sec = master[a:nxt if nxt != -1 else None]
            pane = sec[sec.find('data-engine="wan30"'):]
            block = re.search(r'```text\n(.*?)\n```', pane, re.S).group(1)
            self.assertEqual(sha(block.encode()), item['canonical_prompt_sha256'], c)
            self.assertEqual(req['prompt']['text'], block)
            self.assertEqual(req['prompt']['sha256'], item['canonical_prompt_sha256'])
            self.assertEqual([r['slot'] for r in req['references']], [r['slot'] for r in item['references']])
            for ref in item['references']:
                self.assertEqual(sha((ROOT / ref['path']).read_bytes()), ref['sha256'], ref['path'])
            # the last input is this subscene's own staging still
            self.assertRegex(item['references'][-1]['path'], rf'scene-90/S90{c}-')
            self.assertEqual(req['start_frame']['path'], item['references'][-1]['path'])
            self.assertEqual((req['model'], req['duration_seconds'], req['resolution']), ('Wan 3.0', 30, 720))
        for r2, src in (('S90A-WAN30-R2', 'S90A-WAN30'), ('S90E-WAN30-R2', 'S90E-WAN30')):
            self.assertEqual(self.items[r2]['canonical_prompt_sha256'], self.items[src]['canonical_prompt_sha256'])
            self.assertEqual(self.items[r2]['request_file'], self.items[src]['request_file'])
            self.assertEqual([r['sha256'] for r in self.items[r2]['references']],
                             [r['sha256'] for r in self.items[src]['references']])

    def test_ready_and_launch_order(self):
        derived = {r['id']: r for r in qr.derive(ROOT)['items']}
        for i in FRONT:
            self.assertNotIn(i, derived)
            self.assertEqual(self.items[i]['state'], 'submitted', i)
            self.assertTrue(self.items[i].get('task_id'), i)
        chosen = [i for i in qr.launch_candidates(ROOT)['chosen'] if i in FRONT]
        self.assertEqual(chosen, [])  # every scene 90 part is submitted and archived

    def test_owner_record(self):
        rec = self.queue['owner_instruction_20261205_t1101u']
        self.assertEqual(rec['items'], IDS)
        r2 = self.queue['owner_instruction_20261207_t1144u']
        self.assertEqual(r2['items'], R2)
        manifest = json.loads((ROOT / 'references/scenes/scene-90/manifest.json').read_text(encoding='utf-8'))
        self.assertTrue(manifest['video_launch_approval'])

    def test_scene90_ahead_of_s28_dances(self):
        chosen = qr.launch_candidates(ROOT)['chosen']
        self.assertTrue(chosen)
        self.assertEqual([i for i in chosen if i in FRONT], [])
        order = qr.t601_order(self.queue)
        self.assertLess(order.index('S90L-WAN30'), order.index('S90A-WAN30-R2'))
        self.assertLess(order.index('S90A-WAN30-R2'), order.index('S90E-WAN30-R2'))
        self.assertLess(order.index('S90A-WAN30'), order.index('S28-A10-20261023'))
        self.assertLess(order.index('S90S-WAN30'), order.index('S28-A10-20261023'))
        self.assertLess(order.index('S90S-WAN30'), order.index('S28-A11-20261023'))
        policy = self.queue['owner_policy_20261205_t1101u']
        self.assertEqual(policy['effect'], 'explicit_front_order_prepend')
        self.assertEqual(policy['order'], FRONT)


if __name__ == '__main__':
    unittest.main()
