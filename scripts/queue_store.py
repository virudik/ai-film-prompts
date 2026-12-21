#!/usr/bin/env python3
"""Load and save the shared launch queue without dropping live launch fields.

Radist items keep a short live stub in ops/topview-launch-queue.json so the
service-file size check stays meaningful. Bulky launch fields (references,
dependency chains, authorization, blockers) live losslessly in
ops/topview-launch-queue-payload.json and are merged back on every launch read.
A stub without its payload is never a launchable item.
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


class QueuePayloadError(ValueError):
    """Raised when a Radist stub cannot be joined to its stored launch fields."""


def _read(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _read_required(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise QueuePayloadError("radist launch payload unreadable:" + str(path)) from error


def is_radist_stub(item):
    """A live Radist row whose launch fields were split into the payload file."""
    return isinstance(item, dict) and item.get("project") == "radist" and "references" not in item


def radist_stubs(queue):
    if not isinstance(queue, dict):
        return []
    return [item for item in queue.get("items") or [] if is_radist_stub(item)]


def _payload_items(payload):
    stored = (payload or {}).get("items") if isinstance(payload, dict) else None
    return stored if isinstance(stored, dict) else None


def require_payload(queue, payload):
    """Fail closed when any live Radist stub has no stored launch fields."""
    stubs = radist_stubs(queue)
    if not stubs:
        return
    stored = _payload_items(payload)
    if not stored:
        raise QueuePayloadError("radist launch payload missing")
    for item in stubs:
        item_id = item.get("id")
        extra = stored.get(item_id)
        if not isinstance(extra, dict) or "references" not in extra:
            raise QueuePayloadError("radist launch payload incomplete:" + str(item_id))


def hydrate_queue(queue, payload):
    """Return a queue whose items again contain the stored launch fields."""
    if not isinstance(queue, dict):
        return queue
    require_payload(queue, payload)
    stored = _payload_items(payload)
    if not stored:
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


def _existing_payload_item(existing_payload, item_id):
    stored = _payload_items(existing_payload)
    extra = stored.get(item_id) if stored else None
    return extra if isinstance(extra, dict) else None


def dehydrate_queue(queue, existing_payload=None):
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
        extra = {k: v for k, v in item.items() if k not in LIVE_KEYS}
        if "references" not in extra:
            extra = _existing_payload_item(existing_payload, item_id)
            if not isinstance(extra, dict) or "references" not in extra:
                raise QueuePayloadError("refusing to write unhydrated radist stub:" + str(item_id))
        payload_items[item_id] = extra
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
    if radist_stubs(queue):
        payload = _read_required(root / PAYLOAD)
    else:
        payload = _read(root / PAYLOAD, {})
    return hydrate_queue(queue, payload)


def save_queue(root, queue):
    root = Path(root)
    payload_path = root / PAYLOAD
    existing = _read(payload_path, None) if payload_path.is_file() else None
    live, payload = dehydrate_queue(queue, existing)
    (root / QUEUE).write_text(json.dumps(live, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if payload["items"] or payload_path.exists():
        payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return live, payload
