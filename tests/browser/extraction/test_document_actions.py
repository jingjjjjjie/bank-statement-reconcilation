"""Verify one responsive action group across extraction outcomes without model calls."""

import threading
import unittest

from playwright.sync_api import expect, sync_playwright

from dashboard.routes import create_app
from tests.browser import browser_options
from tests.http_server import TestServer


class DocumentActionsTests(unittest.TestCase):
    def test_actions_and_responsive_priority(self):
        """Queued documents cannot be skipped; failure, retry and completion have clear actions."""
        server = TestServer(('127.0.0.1', 0), create_app(token='fixture'))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        state = {'running': False, 'run_error': '', 'execution_status': 'idle'}
        row = {'id': 'one', 'name': 'Payroll.pdf', 'path': '/fixture/Payroll.pdf', 'paths': ['/fixture/Payroll.pdf'],
               'status': 'Queued', 'extracted': False, 'units_read': 0, 'units_total': 97, 'assembly_done': 0,
               'assembly_total': 1, 'request_warning': '97 images; recommended limit: 40.'}
        unresolved = {'documents': [{'id': 'one', 'name': 'Payroll.pdf'}], 'acknowledged': False, 'revision': 'fixture'}
        config = {'allow_oversized_requests': False}

        def respond(route):
            """Keep UI scenarios independent of the user's files, settings and Codex account."""
            path = route.request.url.split('/api/')[1]
            if path == 'content/proceed-unresolved':
                unresolved['acknowledged'] = True
            data = {'session': {'active': True, 'review_id': 'fixture', 'token': 'fixture'},
                    'workflow-checks': {'steps': []}, 'config': {'config': config},
                    'document-status': {'prepared': True, 'documents': [row], 'unresolved': unresolved, **state},
                    'content/execution': state}.get(path, {})
            route.fulfill(json=data)

        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(**browser_options())
                page = browser.new_page(viewport={'width': 1440, 'height': 900})
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.route('**/api/**', respond)
                page.goto(f'http://127.0.0.1:{server.server_port}/documents')
                expect(page.locator('#run-documents')).to_have_text('Extract documents')
                expect(page.locator('#proceed-unresolved')).to_be_hidden()
                expect(page.locator('#stop-documents')).to_be_hidden()
                state['run_error'] = 'Oversized request: 97 images and 1,200 characters.'
                page.reload()
                expect(page.locator('#document-settings')).to_be_visible()
                expect(page.locator('#run-documents')).to_be_hidden()
                expect(page.locator('#unresolved-files')).to_contain_text('Payroll.pdf')
                for width in (1440, 390):
                    page.set_viewport_size({'width': width, 'height': 900})
                    primary = page.locator('#document-settings').bounding_box()
                    secondary = page.locator('#proceed-unresolved').bounding_box()
                    self.assertTrue(primary['x'] > secondary['x'] if width == 1440 else primary['y'] < secondary['y'])
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                    expect(page.get_by_role('button', name='How to use this page')).to_have_count(1)
                config['allow_oversized_requests'] = True
                page.reload()
                expect(page.locator('#run-documents')).to_have_text('Retry extraction')
                expect(page.locator('#document-settings')).to_be_hidden()
                state.update(extraction_failure=state['run_error'], run_error='')
                page.reload()
                expect(page.locator('#run-documents')).to_have_text('Retry extraction')
                state['run_error'] = 'Model service unavailable'
                page.reload()
                expect(page.locator('#document-run-status')).to_contain_text('Model service unavailable')
                expect(page.locator('#oversized-request-warning')).to_be_hidden()
                page.locator('#proceed-unresolved').click()
                expect(page.locator('#review-available')).to_be_visible()
                expect(page.locator('#run-documents')).to_have_text('Retry unresolved documents')
                expect(page.locator('#run-documents')).to_have_class('button secondary')
                state.update(running=True, execution_status='running', run_error='')
                page.reload()
                expect(page.locator('#stop-documents')).to_be_visible()
                expect(page.locator('#run-documents')).to_be_hidden()
                expect(page.locator('#review-available')).to_be_hidden()
                state.update(running=False, execution_status='idle', extraction_failure='')
                row.update(extracted=True, status='Needs review', units_read=97, assembly_done=1)
                unresolved['documents'] = []
                page.reload()
                expect(page.locator('#review-available')).to_have_text('Review extraction')
                expect(page.locator('#run-documents')).to_be_hidden()
                self.assertEqual(errors, [])
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
