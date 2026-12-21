"""Radist launch stubs stay unusable until their payload is present and complete."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import queue_store  # noqa: E402


STUB = {
    "id": "R1",
    "scene_id": 2,
    "project": "radist",
    "state": "waiting_for_slot",
    "priority": 1,
}
PAYLOAD_ITEM = {
    "references": [{"slot": "@Image1", "path": "projects/radist/references/a.png"}],
    "authorization": {"source": "owner"},
    "blocker": None,
}


class QueueStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "ops").mkdir()

    def write(self, queue, payload=None):
        (self.root / queue_store.QUEUE).write_text(json.dumps(queue), encoding="utf-8")
        path = self.root / queue_store.PAYLOAD
        if payload is None:
            if path.exists():
                path.unlink()
        else:
            path.write_text(json.dumps(payload), encoding="utf-8")

    def test_load_hydrates_radist_stub(self):
        self.write({"items": [STUB], "payload_file": queue_store.PAYLOAD},
                   {"items": {"R1": PAYLOAD_ITEM}})
        item = queue_store.load_queue(self.root)["items"][0]
        self.assertEqual(item["references"], PAYLOAD_ITEM["references"])
        self.assertEqual(item["authorization"], PAYLOAD_ITEM["authorization"])
        self.assertEqual(item["state"], "waiting_for_slot")

    def test_load_fails_when_payload_missing(self):
        self.write({"items": [STUB], "payload_file": queue_store.PAYLOAD})
        with self.assertRaises(queue_store.QueuePayloadError):
            queue_store.load_queue(self.root)

    def test_load_fails_when_payload_unreadable(self):
        self.write({"items": [STUB], "payload_file": queue_store.PAYLOAD})
        (self.root / queue_store.PAYLOAD).write_text("{", encoding="utf-8")
        with self.assertRaises(queue_store.QueuePayloadError):
            queue_store.load_queue(self.root)

    def test_save_refuses_unhydrated_stub_without_existing_payload(self):
        self.write({"items": [STUB]})
        with self.assertRaises(queue_store.QueuePayloadError):
            queue_store.save_queue(self.root, {"items": [STUB]})
        self.assertFalse((self.root / queue_store.PAYLOAD).exists())

    def test_save_keeps_existing_payload_for_unhydrated_stub(self):
        payload = {"schema_version": 1, "items": {"R1": PAYLOAD_ITEM}}
        self.write({"items": [STUB]}, payload)
        queue_store.save_queue(self.root, {"items": [dict(STUB, state="blocked_inputs")]})
        saved = json.loads((self.root / queue_store.PAYLOAD).read_text(encoding="utf-8"))
        self.assertEqual(saved["items"]["R1"]["references"], PAYLOAD_ITEM["references"])
        live = json.loads((self.root / queue_store.QUEUE).read_text(encoding="utf-8"))
        self.assertEqual(live["items"][0]["state"], "blocked_inputs")
        self.assertNotIn("references", live["items"][0])

    def test_inline_radist_item_does_not_require_payload(self):
        item = dict(STUB, references=PAYLOAD_ITEM["references"])
        self.write({"items": [item]})
        loaded = queue_store.load_queue(self.root)["items"][0]
        self.assertEqual(loaded["references"], PAYLOAD_ITEM["references"])
        live, payload = queue_store.save_queue(self.root, {"items": [item]})
        self.assertNotIn("references", live["items"][0])
        self.assertEqual(payload["items"]["R1"]["references"], PAYLOAD_ITEM["references"])


if __name__ == "__main__":
    unittest.main()
