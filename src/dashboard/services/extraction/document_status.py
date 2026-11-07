"""Summarize saved content-review progress for every source document."""

from pathlib import Path
import json

from dashboard.services.extraction.extraction_runs import execution_status, work_path
from reconciliation.extraction.pipeline.assembly import current_assembly
from reconciliation.extraction.workflow import load, removal_plan


def snapshot(review):
    """Return document-level stages without starting model work."""
    if review is None:
        return {"prepared": False, "documents": []}
    work = work_path(review)
    if not (work / "index.json").is_file():
        return {"prepared": False, "documents": []}
    index, state = load(work)
    from dashboard.services.extraction.unresolved import snapshot as unresolved_snapshot

    unresolved = unresolved_snapshot(review, (index, state))
    unresolved_ids = {item['id'] for item in unresolved['documents']}
    if Path(index["manifest"]).resolve() != review.manifest_path.resolve():
        raise ValueError("Prepared review belongs to a different manifest")
    documents = index["documents"]
    from dashboard.services.extraction.receipt_review import context

    review_units = context(review, include_banks=False, prepared=(index, state))[2]
    reviewed = {}
    discarded = {unit["document_id"] for unit in review_units.values() if unit.get("trash")}
    for unit in review_units.values():
        reviewed.setdefault(unit["document_id"], []).append(unit["accepted"])
    duplicates = removal_plan(state)
    eligible = {digest for digest, document in documents.items() if document.get("accepted", True)}
    rows = []
    for digest, document in documents.items():
        if digest not in eligible:
            continue
        units = document["units"]
        read = sum(f"{digest}:{number}" in state["units"] for number in range(len(units)))
        if digest in discarded:
            status = "Trash"
        elif document["error"] or any(unit.get("blocked") for unit in units):
            status = "Needs attention"
        elif read < len(units):
            status = "Processing" if read else "Queued"
        elif any(not state["units"][f"{digest}:{number}"].get("readable") for number in range(len(units))):
            status = "Needs attention"
        elif len(units) > 1 and not current_assembly(document, state):
            status = "Processing"
        elif not reviewed.get(digest) or not all(reviewed[digest]):
            status = "Needs review"
        else:
            status = "Complete"
        path = document["paths"][0]
        if digest not in discarded and digest in unresolved_ids and unresolved['acknowledged']:
            status = "Unresolved"
        rows.append(
            {
                "id": digest,
                "name": Path(path).name,
                "path": path,
                "status": status,
                "request_warning": state.get("request_warnings", {}).get(digest, state.get("request_warnings", {}).get('latest_request', "")),
                "paths": list(dict.fromkeys(document.get("original_paths") or document["paths"])),
                "approved_duplicate": digest in duplicates,
                "extracted": bool(units) and status in {"Needs review", "Complete", "Trash"},
                "assembly_total": int(len(units) > 1),
                "assembly_done": int(len(units) > 1 and bool(current_assembly(document, state))),
                "units_read": read,
                "units_total": len(units),
            }
        )
    rows.sort(key=lambda row: (row["name"].casefold(), row["path"].casefold()))
    last_run = work / 'last-extraction.json'
    failure = json.loads(last_run.read_text(encoding='utf-8')).get('error', '') if last_run.exists() else ''
    return {
        "prepared": True,
        "source_root": str(getattr(review, "root", "")),
        "documents": rows,
        "unresolved": unresolved,
        "extraction_failure": failure,
        **execution_status(review),
    }
