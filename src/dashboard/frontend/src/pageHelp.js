// Keep help actionable; editing screens also explain each control and when changes are saved.
export const pageHelp = {
  StatementExtraction: ['Bank Statement Extraction', [
    'Upload a supported digital bank PDF, choose Auto-detect or its bank, and enter the statement year and company name. Extract to check transactions and download Excel or CSV.',
    'Files are processed temporarily. This tool does not create or change reconciliation projects. Layout and financial checks must pass. UOB activity exports show inferred balances and completeness warnings.',
  ]],
  Projects: ['Projects', [
    'Resume a saved project or choose New project.',
    'Open the More actions menu for Release editing, Reset and Delete. Release editing keeps saved progress and allows another session to edit. Resume reopens the project.',
    'Reset starts a fresh run. Delete removes the workspace from this list. Both keep originals and archive previous results. Stop running jobs first.',
  ]],
  Source: ['Workspace', [
    'Choose a folder with statement/ and documents/, then Proceed. Resume reopens your last review.',
  ]],
  Bank: ['Bank statement', [
    'Use Auto-detect or choose the bank printed on the PDF, then enter its statement year. Detection uses bank wording and the supported layout; it is not a confidence score. Wrong-bank selections, unsupported layouts, and failed balance checks are rejected. UOB account-activity exports have an inferred opening balance and a visible completeness warning. Extract, then check the rows. Load for final matching before Generate matches.',
    'Calculated balances are derived from transactions where the statement leaves a balance blank. Unidentified parties remain available in the original narration.',
    'Regenerate matches clears saved supporting decisions after confirmation. Retry failed only keeps successful matches and approvals.',
  ]],
  Documents: ['Documents', [
    'Run all documents, then review the extractions. Progress is saved when you stop.',
    'Resume extraction uses the latest saved Settings and keeps completed results. After processing stops, Proceed with unresolved documents lets you continue with available evidence; failed documents remain unresolved and excluded from matching.',
  ]],
  ExactReport: ['Exact duplicates', [
    'Identical files are grouped automatically. Originals stay unchanged; only one copy is processed.',
  ]],
  ExactReview: ['Review duplicates', [
    'Choose one file per group, then validate. Undo selection lets you choose again.',
  ]],
  ExtractionReview: ['Review extraction', [
    'Compare the entries on the left with the original on the right. An entry represents a separate receipt or payee, not each purchase line.',
    'Add entry — add a missing receipt or payee to this document. Fill in its details, then Accept to save.',
    'Merge all — combine every entry in this document into one draft. Use it when one receipt was split into several entries. Check the merged details, currency and total before accepting.',
    'Remove — click an entry to select it, then remove it from the draft. The original file is preserved. Accept saves the removal.',
    'Reset to original — replace your current edits, added entries and merges with the latest original extraction. This resets the whole document, not just the selected entry. Accept to save the restored result.',
    'Edit fields directly. Details contains extra information such as dates and references. Document total sums the displayed entries separately for each currency.',
    'Show document / Show — display the entry’s source page or sheet. Download retrieves the original file. Page / sheet and Zoom change only the preview.',
    'Accept — save the displayed entries and mark this document reviewed, then advance when another document follows. Accepting no entries keeps the document as supporting evidence only.',
    'Reject — exclude this document from supporting evidence and advance. It does not delete the original file.',
    'Undo — reverse a saved acceptance or rejection using the same button. After editing an accepted document, Save changes saves your corrections.',
    'Next and the document arrows navigate without accepting. Unsaved edits are protected by a confirmation before leaving.',
    'Options → Reload results loads saved results. Export reviews downloads saved review data. Accept all accepts ready extractions across the batch, includes your current draft, and reports skipped items that still need attention.',
  ]],
  Matching: ['Review matching', [
    'High- and low-confidence matches need review. No match needs no approval; you can still review it or select supporting documents.',
    'Check the original, select supporting documents, then Accept or Reject. Reset to suggestion restores the proposed selection.',
  ]],
  FinalReport: ['Export', [
    'Use the pencil to edit Description, which becomes PARTICULAR in Excel. Reset to generated restores the supporting-evidence wording. Editing does not change support status. Report numbers identify payment folders in Matched documents. Change decisions in Review Matching.',
  ]],
  Settings: ['Settings', [
    'Settings and the Codex account are shared across this app and available from Home. Files, bank statement year, extraction progress and review decisions stay with each project. Saving settings does not rerun completed work.',
    'Choose processing options, then Save settings. Saving does not start a run.',
    'Allow oversized requests is off by default. Enable it to exceed the recommended 40-image or 100,000-character extraction limits, then Resume extraction. Larger requests may use more tokens or fail; model service limits still apply.',
  ]],
};
