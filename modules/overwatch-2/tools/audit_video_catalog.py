#!/usr/bin/env python3
"""Read-only audit of the canonical OW2 video catalog. No network or media access."""
import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROW = re.compile(r'^\|\s*(OWV-\d{3,})\s*\|')
URL = re.compile(r'https?://[^\s|<>]+')
YOUTUBE = re.compile(r'^[A-Za-z0-9_-]{11}$')
REPLAY = re.compile(r'^[A-Za-z0-9]{6}$')


def key_for(raw):
    """Return source platform plus canonical artifact ID, or a recorded error."""
    try:
        p = urlsplit(raw.rstrip('.,;'))
        host = (p.hostname or '').lower()
    except ValueError:
        return None, 'URL_INVALID'
    path = p.path.strip('/')
    if host in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
        vid = parse_qs(p.query).get('v', [None])[0] if path == 'watch' else (path.split('/')[1] if path.startswith(('shorts/', 'live/', 'embed/')) and len(path.split('/')) == 2 else None)
        if vid and YOUTUBE.fullmatch(vid):
            return 'youtube:' + vid, None
        return None, 'YOUTUBE_ID_UNRESOLVED'
    if host in ('youtu.be', 'www.youtu.be'):
        if YOUTUBE.fullmatch(path):
            return 'youtube:' + path, None
        return None, 'YOUTUBE_ID_UNRESOLVED'
    if host in ('owreplays.tv', 'www.owreplays.tv'):
        if REPLAY.fullmatch(path):
            return 'owreplays:' + path.upper(), None
        return None, 'REPLAY_PAGE_ID_UNRESOLVED'
    return None, 'UNSUPPORTED_HOST'


def audit(text, candidate_replay_ids=(), reported_uncounted_source_count=None):
    normalized_text = text.replace('\r\n', '\n').replace('\r', '\n')
    by_key = collections.defaultdict(list)
    by_id = collections.defaultdict(list)
    errors = []
    records = []
    for lineno, line in enumerate(text.splitlines(), 1):
        m = ROW.match(line)
        if not m:
            continue
        ident = m.group(1)
        by_id[ident]
        hits = URL.findall(line)
        supported = []
        for raw in hits:
            key, error = key_for(raw)
            if key:
                supported.append((key, raw))
        if len(supported) != 1:
            errors.append({'line': lineno, 'candidate_id': ident, 'reason': 'EXPECTED_ONE_CANONICAL_SOURCE', 'source_matches': len(supported)})
            continue
        key, raw = supported[0]
        rec = {'candidate_id': ident, 'source_key': key, 'source_url': raw, 'line': lineno}
        records.append(rec)
        by_key[key].append(ident)
        by_id[ident].append(key)
    ids = {int(x.split('-')[1]) for x in by_id}
    max_id = max(ids) if ids else 0
    replay_proposals = []
    for raw_id in candidate_replay_ids:
        replay_id = raw_id.upper()
        if not REPLAY.fullmatch(replay_id):
            replay_proposals.append({'replay_id': raw_id, 'error': 'REPLAY_PAGE_ID_INVALID'})
            continue
        replay_proposals.append({
            'replay_id': replay_id,
            'present_in_numbered_catalog': ('owreplays:' + replay_id) in by_key,
        })
    return {
        'catalog_text_sha256': hashlib.sha256(normalized_text.encode('utf-8')).hexdigest(),
        'numbered_source_rows': len(records),
        'distinct_source_keys': len(by_key),
        'duplicate_source_keys': [{'source_key': k, 'candidate_ids': v} for k, v in sorted(by_key.items()) if len(v) > 1],
        'repeated_ids': [{'candidate_id': k, 'source_keys': v} for k, v in sorted(by_id.items()) if len(v) > 1],
        'missing_ids_in_1_to_max': ['OWV-%03d' % i for i in range(1, max_id + 1) if i not in ids],
        'next_id_proposal': 'OWV-%03d' % (max_id + 1),
        'proposed_replay_keys': replay_proposals,
        'record_errors': errors,
        'cross_platform_same_media': 'NOT_CHECKED',
        'content_hash_duplicates': 'NOT_CHECKED',
        'playback_verification': 'NOT_CHECKED',
        'acquisition_authority': 'NOT_CHECKED',
        'reported_uncounted_source_count': reported_uncounted_source_count,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', required=True, type=Path)
    parser.add_argument('--output', type=Path, help='Optional report JSON file, never modifies catalog')
    parser.add_argument('--expect-sha256',
                        help='Optional SHA-256 pin for UTF-8 text with normalized line endings')
    parser.add_argument('--candidate-replay-id', action='append', default=[],
                        help='Replay ID to check; may be supplied more than once')
    parser.add_argument('--reported-uncounted-source-count', type=int,
                        help='Optional separately reported count; never inferred from catalog')
    args = parser.parse_args()
    source_bytes = args.catalog.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    if args.expect_sha256 and source_sha256.lower() != args.expect_sha256.lower():
        print('CATALOG_DIGEST_MISMATCH', file=sys.stderr)
        return 2
    text = source_bytes.decode('utf-8-sig')
    report = audit(text, args.candidate_replay_id, args.reported_uncounted_source_count)
    report['source_file_sha256'] = source_sha256
    if args.expect_sha256 and report['catalog_text_sha256'].lower() != args.expect_sha256.lower():
        print(
            'CATALOG_DIGEST_MISMATCH expected={} actual={}'.format(
                args.expect_sha256, report['catalog_text_sha256']),
            file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.output:
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    return 1 if report['record_errors'] or report['duplicate_source_keys'] or report['repeated_ids'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
