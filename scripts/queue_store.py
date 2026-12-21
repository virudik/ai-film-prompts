#!/usr/bin/env python3
"""Load and save the shared launch queue without dropping live launch fields.

Radist items keep a short live stub in ops/topview-launch-queue.json so the
service-file size check stays meaningful. Bulky launch fields (references,
dependency chains, authorization, blockers) live losslessly in
ops/topview-launch-queue-payload.json and are merged back on every launch read.
"""
from __future__ import annotations

import json
from pathlib import Path

QUEUE = "ops/topview-launch-queue.json"
PAYLOAD = "ops/topview-launch-queue-payload.json"
LIVE_KEYS = (
    "id", "scene_id", "prompt_id", "part", "canonical_block_label",
    "canonical_prompt_sha256", "priority", "state", "launch_readiness",
    "model", "model_id", "project", "board_id", "task_id",
    "claim", "submitted_at", "completed_at", "depends_on_submitted",
)


def _read(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def hydrate_queue(queue, payload):
    """Return a queue whose items again contain the stored launch fields."""
    if not isinstance(queue, dict):
        return queue
    stored = (payload or {}).get("items") if isinstance(payload, dict) else None
    if not isinstance(stored, dict) or not stored:
        return queue
    items = []
    for item in queue.get("items") or []:
        if not isinstance(item, dict):
            items.append(item)
            continue
        extra = stored.get(item.get("id"))
        if not isinstance(extra, dict):
            items.append(item)
            continue
        merged = dict(extra)
        merged.update(item)  # live stub wins for state, claim, task_id, scene_id
        items.append(merged)
    out = dict(queue)
    out["items"] = items
    return out


def dehydrate_queue(queue):
    """Split bulky Radist fields out of the live queue. Other projects stay inline."""
    if not isinstance(queue, dict):
        raise ValueError("invalid launch queue")
    payload_items = {}
    live_items = []
    for item in queue.get("items") or []:
        if not isinstance(item, dict) or item.get("project") != "radist":
            live_items.append(item)
            continue
        item_id = item.get("id")
        if not item_id:
            live_items.append(item)
            continue
        payload_items[item_id] = {k: v for k, v in item.items() if k not in LIVE_KEYS}
        live_items.append({k: item[k] for k in LIVE_KEYS if k in item})
    live = dict(queue)
    live["items"] = live_items
    if payload_items:
        live["payload_file"] = PAYLOAD
    payload = {
        "schema_version": 1,
        "description": "Lossless launch fields for live Radist queue items. History only together with the live stub; never launch from a stub alone.",
        "queue_file": QUEUE,
        "items": payload_items,
    }
    return live, payload


def load_queue(root, default=None):
    root = Path(root)
    queue = _read(root / QUEUE, default)
    if not isinstance(queue, dict):
        return queue
    return hydrate_queue(queue, _read(root / PAYLOAD, {}))


def save_queue(root, queue):
    root = Path(root)
    live, payload = dehydrate_queue(queue)
    (root / QUEUE).write_text(json.dumps(live, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    payload_path = root / PAYLOAD
    if payload["items"]:
        payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif payload_path.exists() and not payload["items"]:
        payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return live, payload
