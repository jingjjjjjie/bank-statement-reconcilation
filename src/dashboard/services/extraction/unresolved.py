"""Explicit continuation with unresolved documents, never an extraction approval."""

import json
from datetime import datetime, timezone
from pathlib import Path

from reconciliation.core.revision import revision
from reconciliation.extraction.workflow import document_problems, load_index, current_inventory, removal_plan


def snapshot(review, prepared=None):
    """Bind continuation to the current source index and extraction checkpoints."""
    work = review.manifest_path.parent / 'review'
    if not (work / 'index.json').exists():
        return {'documents': [], 'revision': '', 'acknowledged': False}
    index, state = prepared if prepared is not None else load_index(work)
    removed = removal_plan(state)
    pending = [
        {'id': digest, 'name': Path(doc['paths'][0]).name, 'problems': problems}
        for digest, doc in index['documents'].items()
        if digest not in removed and doc.get('accepted', True)
        and (problems := document_problems(digest, doc, state))
    ]
    binding = revision([state.get('index_sha256') or revision(index), pending, state['units'], state.get('assemblies', {})])
    path = work / 'unresolved-continuation.json'
    saved = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    return {'documents': pending, 'revision': binding,
            'acknowledged': bool(pending) and saved.get('revision') == binding}


def acknowledge(review, expected):
    """Record a user's current unresolved scope without accepting or deleting evidence."""
    from dashboard.services.extraction.extraction_runs import execution_status, exact_problems
    from dashboard.services.review import write_json

    if execution_status(review)['running']:
        raise ValueError('Wait for extraction to stop before proceeding with unresolved documents')
    if exact_problems(review):
        raise ValueError('Resolve exact-duplicate and source integrity problems first')
    prepared = load_index(review.manifest_path.parent / 'review')
    current_inventory(*prepared)
    status = snapshot(review, prepared)
    if expected != status['revision']:
        raise ValueError('Extraction changed. Refresh before proceeding.')
    if not status['documents']:
        raise ValueError('There are no unresolved documents')
    path = review.manifest_path.parent / 'review/unresolved-continuation.json'
    previous = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    entry = {**status, 'at': datetime.now(timezone.utc).isoformat(), 'action': 'proceed_unresolved'}
    write_json(path, {**entry, 'history': [*previous.get('history', []), *([previous | {'history': []}] if previous else [])]})
    return snapshot(review, prepared)
