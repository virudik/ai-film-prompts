"""Launch inputs moved to Yandex: readiness checks the ORIGINAL SHA via ops/github-heavy-files.json.

The tree holds only a ~200 KB preview (owner t1042u-t1047u, 30.11.2026). The preview never counts as
the input by itself; the index entry must carry the same original SHA, verified size/Yandex copy and
the preview byte size. Nothing heavy is restored into the repository."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import queue_readiness as qr  # noqa: E402

ORIGINAL = b'\x89PNG original bytes ' * 1000
PREVIEW = b'\xff\xd8 preview jpeg-in-png ' * 50
SHA = hashlib.sha256(ORIGINAL).hexdigest()
REL = 'projects/p/references/a.png'


class HeavyReferenceShaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'ops').mkdir()
        (self.root / 'projects/p/references').mkdir(parents=True)
        (self.root / REL).write_bytes(PREVIEW)
        self.entry = {'sha256': SHA, 'size_bytes': len(ORIGINAL), 'preview_bytes': len(PREVIEW),
                      'yandex_path': 'GitHub/P/' + REL, 'size_verified_at': '2026-11-30T17:41:07Z',
                      'yandex_verified_at': '2026-11-30T17:51:19Z', 'yandex_public_key': 'https://yadi.sk/i/x'}
        self.item = {'id': 'X1', 'scene_id': 1, 'canonical_block_label': 'X', 'state': 'waiting_for_slot',
                     'references': [{'slot': '@Image1', 'path': REL, 'sha256': SHA, 'required': True}]}

    def write(self, entry=None):
        items = {REL: entry} if entry is not None else {}
        (self.root / qr.HEAVY_INDEX).write_text(json.dumps({'schema_version': 1, 'items': items}))
        for path, data in [('ops/topview-launch-queue.json', {'items': [self.item]}),
                           ('topview-task-map.json', {'processed_tasks': []}), ('topview-status.json', {})]:
            (self.root / path).write_text(json.dumps(data))
        return {r['id']: r for r in qr.derive(self.root)['items']}['X1']['code']

    def test_preview_with_matching_index_entry_is_ready(self):
        self.assertEqual(self.write(self.entry), 'ready')
        self.assertTrue(qr.reference_sha_ok(self.root, REL, SHA))

    def test_preview_without_index_entry_is_missing(self):
        self.assertEqual(self.write(), 'missing_reference')

    def test_index_sha_mismatch_is_missing(self):
        self.assertEqual(self.write(dict(self.entry, sha256='0' * 64)), 'missing_reference')

    def test_unverified_yandex_copy_is_missing(self):
        self.assertEqual(self.write(dict(self.entry, yandex_verified_at=None)), 'missing_reference')
        self.assertEqual(self.write(dict(self.entry, size_verified_at=None)), 'missing_reference')

    def test_replaced_preview_bytes_are_missing(self):
        self.assertEqual(self.write(dict(self.entry, preview_bytes=len(PREVIEW) + 1)), 'missing_reference')

    def test_missing_preview_file_is_missing(self):
        (self.root / REL).unlink()
        self.assertEqual(self.write(self.entry), 'missing_reference')

    def test_exact_original_in_tree_still_ready_without_index(self):
        (self.root / REL).write_bytes(ORIGINAL)
        self.assertEqual(self.write(), 'ready')

    def test_continuity_excerpt_uses_same_rule(self):
        self.write(self.entry)
        ref = {'slot': '@Video1', 'path': REL, 'sha256': SHA, 'source_kind': 'actual_topview_result_trim'}
        self.assertTrue(qr.excerpt_materialized(ref, self.root))
        ref['sha256'] = '1' * 64
        self.assertFalse(qr.excerpt_materialized(ref, self.root))


class RealQueueTests(unittest.TestCase):
    def test_real_queue_has_no_preview_only_missing_references(self):
        """Every waiting input that moved to Yandex resolves through the index (no false missing_reference)."""
        queue = json.loads((ROOT / 'ops/topview-launch-queue.json').read_text(encoding='utf-8'))
        index = json.loads((ROOT / qr.HEAVY_INDEX).read_text(encoding='utf-8'))['items']
        for item in queue.get('items', []):
            if item.get('state') in qr.FINAL:
                continue
            for ref in item.get('references', []):
                path, sha = ref.get('path'), ref.get('sha256')
                if path in index and sha and index[path].get('sha256') == sha:
                    self.assertTrue(qr.reference_sha_ok(ROOT, path, sha), (item['id'], path))

    def test_snapshot_copies_heavy_index(self):
        text = (ROOT / 'scripts/launcher_entry.py').read_text(encoding='utf-8')
        self.assertIn('queue_readiness.HEAVY_INDEX', text)


if __name__ == '__main__':
    unittest.main()
