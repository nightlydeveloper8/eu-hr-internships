import copy
import io
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import wd3_reprobe as reprobe
import wd3_propose_readmission as proposal


class Response:
    status = 200
    headers = {}
    def __enter__(self): return self
    def __exit__(self, *args): pass


class Opener:
    def __init__(self, statuses):
        self.statuses = iter(statuses)
        self.requests = []
    def open(self, request, timeout):
        self.requests.append((request.full_url, request.get_header('User-agent'), timeout))
        status = next(self.statuses)
        if status != 200:
            raise HTTPError(request.full_url, status, 'error', {'Retry-After': '120'}, io.BytesIO())
        return Response()


class ReprobeTest(unittest.TestCase):
    def test_stop_second_429_and_save_partial(self):
        opener = Opener([429, 200, 429, 200])
        pauses = []
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'result.json'
            result = reprobe.probe(path, opener, pauses.append)
            self.assertEqual(__import__('json').loads(path.read_text()), result)
        self.assertEqual([row['status'] for row in result['results']], [429, 200, 429])
        self.assertEqual(result['results'][0]['retry_after'], '120')
        self.assertFalse(result['complete'])
        self.assertEqual(pauses, [60, 60])
        self.assertEqual([x[0] for x in opener.requests], [f'https://{h}/robots.txt' for h in reprobe.TENANTS[:3]])
        self.assertTrue(all(x[1] == reprobe.AGENT for x in opener.requests))
        with self.assertRaises(ValueError): proposal.propose(result)

    def test_stop_repeated_403(self):
        opener = Opener([403, 200, 403, 200])
        with tempfile.TemporaryDirectory() as directory:
            result = reprobe.probe(Path(directory) / "result.json", opener, lambda _: None)
        self.assertFalse(result["complete"])
        self.assertEqual(len(opener.requests), 3)

    def test_full_success_and_fail_closed(self):
        opener = Opener([200] * 25)
        pauses = []
        with tempfile.TemporaryDirectory() as directory:
            result = reprobe.probe(Path(directory) / 'result.json', opener, pauses.append)
        self.assertEqual(len(pauses), 24)
        batches = proposal.propose(result)
        self.assertEqual([len(batch) for batch in batches], [3] * 8 + [1])
        self.assertEqual(sum(batches, []), list(reprobe.TENANTS))
        for mutate in ('error', 'missing', 'duplicate', 'incomplete', 'empty'):
            bad = copy.deepcopy(result)
            if mutate == 'error': bad['results'][0]['status'] = 403
            if mutate == 'missing': bad['results'].pop()
            if mutate == 'duplicate': bad['results'][1]['host'] = bad['results'][0]['host']
            if mutate == 'incomplete': bad['complete'] = False
            if mutate == 'empty': bad = []
            with self.subTest(mutate=mutate), self.assertRaises(ValueError): proposal.propose(bad)


if __name__ == '__main__': unittest.main()
