# Changes since v0.1.0-demo.2

## 2026-12-05 — Unmatched transaction descriptions

New Excel and CSV final reports fill **PARTICULAR** for transactions that have no confirmed supporting document. The export uses the bank statement narration or payment details automatically. If the statement contains no descriptive text, the export builds a description from the direction, party or transaction ID, currency and amount.

Existing manual wording and current approved evidence descriptions take precedence. The change applies to both download options, with or without supporting-document paths. A description alone does not give the transaction an **OK** mark.

Implementation: `fd61247`. [Independent review handoff](unmatched-descriptions-review.md).
