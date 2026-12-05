# Independent review — bank descriptions in final exports

Review commit `fd612470b9afee942bca77ca8924347c83e524de` against its parent `c6a8324`. The user wants every exported bank transaction to have meaningful details even if matching failed or no document was required. Nobody should need to type a description to export. This is a deterministic export change. Use synthetic fixtures and inspect the actual CSV and XLSX bytes. No model calls or live review decisions are needed.

## Where to look

From the repository root, read `AGENTS.md` and `docs/workflow/FINAL_COMPARISON.md`. Inspect the exact diff with `git diff c6a8324 fd61247`.

- `src/dashboard/services/matching/particulars.py` adds `export_particular`. It calls the existing manual/approved formatter, then tries narration, description, raw details, raw counterparty and counterparty. Last resort is direction, parties or transaction ID, currency and amount.
- `src/dashboard/services/matching/final_review.py` writes CSV and `final_export.py` writes XLSX in the same directory. Both call the new helper. The preview uses a separate path. The request concerns downloaded reports.
- Trace both live piece matching and frozen snapshot bank records into the export. In particular, inspect `piece_matching.py` and the workbook's legacy `statement_banks` lookup. Verify original narration follows the correct transaction even when dates or amounts repeat.
- The implementation commit updated `test_final_export.py` and `test_final_review.py`. Read the changed assertions before relying on their results.

## Reproduce

Use a checkout at the specified revision. In a clean checkout with Docker available, the README describes the build. These PowerShell commands use a one-off container with no dashboard port published. Run the same broad suite on the parent in a separate checkout to establish the baseline.

~~~powershell
docker compose --project-directory . -f docker/compose.yaml build dashboard
docker compose --project-directory . -f docker/compose.yaml run --rm --no-deps dashboard python -m unittest tests.unit.dashboard.matching.test_final_export tests.unit.dashboard.matching.test_final_review tests.unit.dashboard.matching.test_particulars
docker compose --project-directory . -f docker/compose.yaml run --rm --no-deps dashboard python -m unittest discover -s tests/unit/dashboard/matching -t .
~~~

The implementation run passed **25 targeted tests**. An earlier broader run found an obsolete blank-description assertion (subsequently updated and passed) and a separate failure in `test_snapshot_performance.SnapshotPerformanceTests.test_summary_skips_ranking_and_keeps_approval_and_stale_checks`: actual summary rows included `review_optional: False`, which the expected rows omitted. The final broad suite and a parent comparison were not recorded. Verify both before classifying that failure.

## Cases to challenge

| Scenario | Check in the downloaded files |
|---|---|
| Pending, denied, no candidates, or no supporting document required | Original statement details appear on the correct row. REMARK and evidence paths do not imply support. |
| Current approved evidence, partial support, stale evidence | Current evidence text survives when applicable. Stale evidence never supplies the description. Compare OK and path behavior against the parent independently of the new text. |
| Manual overrides | Preserve nonblank manual text. Try an empty or whitespace-only override on an approved transaction and report which source wins. In the implementation, an empty override bypasses approved wording and falls through to the bank fields. |
| Incomplete source fields | Use distinct values for each fallback field. Remove them one at a time, then all together. Test incoming and outgoing rows. Flag generic placeholders or blank values masking more informative bank details. |
| Format fidelity | Test Unicode, commas, quotes, multiline narration, and a literal cell value beginning with an equals sign. Read CSV with a CSV reader and XLSX with openpyxl in formula-visible mode. Check text, cell type, row ordering, amounts and balances. |
| Both export options | Compare descriptions with paths on and off. Check that each row appears once, no evidence path is invented, and no saved decision is changed by export. |

Return a pass/fail verdict, commands and counts for each revision, and any untested cases. For each finding include a minimal synthetic bank row, expected and actual exported values, format, path option and file/line. Separate confirmed regressions from existing behavior and policy questions.
