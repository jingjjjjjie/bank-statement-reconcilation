"""Regression checks for oversized retries and explicitly incomplete workflows."""

import json
from types import SimpleNamespace
from unittest.mock import patch

from dashboard.services.extraction import unresolved
from dashboard.services.review import workflow_guide
from reconciliation.core.settings import DEFAULTS, validate
from reconciliation.extraction import workflow
from reconciliation.extraction.request_limits import allowed
from tests.fixtures.pdf_groups import PdfGroupsFixture, Reviewer


class OversizedReleaseTests(PdfGroupsFixture):
    def test_legacy_default_and_explicit_boolean(self):
        """Older configurations stay bounded and strings cannot enable the override."""
        legacy = {k: v for k, v in DEFAULTS.items() if k != 'allow_oversized_requests'}
        self.assertFalse(validate(legacy, check_models=False)['allow_oversized_requests'])
        with self.assertRaises(ValueError):
            validate({**DEFAULTS, 'allow_oversized_requests': 'false'}, check_models=False)
        self.assertFalse(allowed('x' * 100001, [], legacy))
        self.assertFalse(allowed('', ['page'] * 41, legacy))
        self.assertTrue(allowed('x' * 100001, ['page'] * 97, {'allow_oversized_requests': True}))

    def test_retry_reloads_limit_without_repeating_completed_pages(self):
        """Saved toggle changes allow failed assembly to resume with existing batch results."""
        work, index, state = self.prepare_pdf(6)
        reviewer = Reviewer(6)
        with patch('reconciliation.extraction.request_limits.MAX_IMAGES', 5):
            with self.assertRaisesRegex(workflow.ReviewPending, '6 images'):
                workflow.run(work, index, state, reviewer)
            self.assertEqual(len(state['units']), 6)
            calls = len(reviewer.calls)
            config_path = work.parent / 'config.json'
            config = json.loads(config_path.read_text())
            config['allow_oversized_requests'] = True
            config_path.write_text(json.dumps(config))
            workflow.run(work, index, state, reviewer)
            self.assertEqual(len(reviewer.calls), calls + 1)
            self.assertEqual(len(reviewer.calls[-1]['images']), 6)
            self.assertEqual(workflow.gate(index, state), [])

    def test_acknowledgement_stays_incomplete_and_expires_on_progress(self):
        """Continuation is revision-bound and cannot be mistaken for extraction completion."""
        work, index, state = self.prepare_pdf(2)
        review = SimpleNamespace(manifest_path=work.parent / 'manifest.json')
        initial = unresolved.snapshot(review)
        self.assertTrue(initial['documents'])
        with patch('dashboard.services.extraction.extraction_runs.execution_status', return_value={'running': False}), patch('dashboard.services.extraction.extraction_runs.exact_problems', return_value=[]):
            with self.assertRaisesRegex(ValueError, 'changed'):
                unresolved.acknowledge(review, 'old-revision')
            self.assertTrue(unresolved.acknowledge(review, initial['revision'])['acknowledged'])
        self.assertTrue(workflow.gate(index, state))
        state['units']['progress'] = {'readable': True}
        workflow.save(work / 'state.json', state)
        self.assertFalse(unresolved.snapshot(review)['acknowledged'])

    def test_partial_access_still_requires_bank_and_does_not_check_completion(self):
        """Explicit continuation opens review routes, preserving pending completion indicators."""
        for bank, acknowledged, running in [(False, True, False), (True, False, False), (True, True, False), (True, True, True)]:
            review = SimpleNamespace(manifest={}, workflow_checks=lambda: (True, False, bank))
            status = {'documents': [{'extracted': False, 'status': 'Unresolved', 'approved_duplicate': False}],
                      'unresolved': {'acknowledged': acknowledged}, 'running': running}
            with patch('dashboard.services.extraction.document_status.snapshot', return_value=status):
                steps = {s['href']: s for s in workflow_guide(review)['steps']}
            self.assertEqual(steps['/matching']['available'], bank and acknowledged and not running)
            self.assertFalse(steps['/documents']['checked'])
            self.assertFalse(steps['/final-report']['checked'])
