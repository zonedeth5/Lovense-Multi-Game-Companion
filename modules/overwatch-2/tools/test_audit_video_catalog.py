import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from audit_video_catalog import audit, key_for, main


class VideoCatalogAuditTests(unittest.TestCase):
    def test_video_url_variants_share_canonical_identity(self):
        urls = (
            'https://www.youtube.com/watch?v=abcdefghijk&t=42',
            'https://youtu.be/abcdefghijk',
            'https://youtube.com/shorts/abcdefghijk',
        )

        self.assertEqual([key_for(url)[0] for url in urls],
                         ['youtube:abcdefghijk'] * len(urls))

    def test_replay_page_identity_is_case_normalized(self):
        self.assertEqual(key_for('https://owreplays.tv/p5082k'),
                         ('owreplays:P5082K', None))

    def test_malformed_url_and_unknown_host_are_reported(self):
        self.assertEqual(key_for('https://[invalid'), (None, 'URL_INVALID'))
        self.assertEqual(key_for('https://example.org/video'),
                         (None, 'UNSUPPORTED_HOST'))

    def test_duplicate_sources_and_repeated_ids_are_reported_separately(self):
        catalog = '\n'.join((
            '| OWV-001 | One | https://youtu.be/abcdefghijk |',
            '| OWV-002 | Same video | https://youtube.com/watch?v=abcdefghijk |',
            '| OWV-002 | Different video | https://owreplays.tv/ABC123 |',
        ))

        result = audit(catalog)

        self.assertEqual(result['numbered_source_rows'], 3)
        self.assertEqual(result['distinct_source_keys'], 2)
        self.assertEqual(result['duplicate_source_keys'], [{
            'source_key': 'youtube:abcdefghijk',
            'candidate_ids': ['OWV-001', 'OWV-002'],
        }])
        self.assertEqual(result['repeated_ids'], [{
            'candidate_id': 'OWV-002',
            'source_keys': ['youtube:abcdefghijk', 'owreplays:ABC123'],
        }])

    def test_invalid_source_rows_still_reserve_their_candidate_ids(self):
        result = audit('| OWV-001 | No canonical source | https://example.org/1 |')

        self.assertEqual(result['numbered_source_rows'], 0)
        self.assertEqual(result['next_id_proposal'], 'OWV-002')
        self.assertEqual(result['record_errors'][0]['candidate_id'], 'OWV-001')

    def test_proposal_and_unlisted_source_counts_are_only_reported_when_supplied(self):
        default = audit('')
        supplied = audit('', ['p5082k', 'invalid'], 8)

        self.assertEqual(default['proposed_replay_keys'], [])
        self.assertIsNone(default['reported_uncounted_source_count'])
        self.assertEqual(supplied['proposed_replay_keys'], [
            {'replay_id': 'P5082K', 'present_in_numbered_catalog': False},
            {'replay_id': 'invalid', 'error': 'REPLAY_PAGE_ID_INVALID'},
        ])
        self.assertEqual(supplied['reported_uncounted_source_count'], 8)

    def test_catalog_text_hash_is_stable_across_line_endings(self):
        lf = audit('| OWV-001 | One | https://youtu.be/abcdefghijk |\n')
        crlf = audit('| OWV-001 | One | https://youtu.be/abcdefghijk |\r\n')

        self.assertEqual(lf['catalog_text_sha256'], crlf['catalog_text_sha256'])

    def test_cli_pinned_hash_accepts_crlf_checkout_and_reports_raw_hash(self):
        content = '| OWV-001 | One | https://youtu.be/abcdefghijk |\r\n'.encode()
        normalized_hash = hashlib.sha256(content.decode().replace('\r\n', '\n').encode()).hexdigest()
        raw_hash = hashlib.sha256(content).hexdigest()

        with tempfile.TemporaryDirectory() as directory:
            catalog = Path(directory) / 'catalog.md'
            catalog.write_bytes(content)
            stdout = io.StringIO()
            with patch.object(sys, 'argv', [
                    'audit_video_catalog.py', '--catalog', str(catalog),
                    '--expect-sha256', normalized_hash]), contextlib.redirect_stdout(stdout):
                result = main()

        self.assertEqual(result, 0)
        report = json.loads(stdout.getvalue())
        self.assertEqual(report['catalog_text_sha256'], normalized_hash)
        self.assertEqual(report['source_file_sha256'], raw_hash)


if __name__ == '__main__':
    unittest.main()
