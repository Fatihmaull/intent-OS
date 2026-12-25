"""HTTP boundary cases V09/V10 using a disposable localhost server."""
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from brainhub.__main__ import Handler
from brainhub.control import Hub

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.server.hub = Hub(':memory:')
        self.server.token = 'test-only-token'
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.close)

    def close(self):
        self.server.shutdown()
        self.thread.join(3)
        self.server.server_close()
        self.server.hub.db.close()

    def request(self, body='{}', changes=None, path='/api/input'):
        port = self.server.server_port
        headers = {'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{port}', 'X-Hub-Token': self.server.token}
        headers.update(changes or {})
        conn = http.client.HTTPConnection('127.0.0.1', port, timeout=3)
        try:
            conn.request('POST', path, body, headers)
            response = conn.getresponse()
            data = json.loads(response.read())
            return response.status, data
        finally:
            conn.close()

    def test_rejected_origins_tokens_hosts(self):
        for change in ({'Origin':'https://example.invalid'}, {'X-Hub-Token':''}, {'Host':'example.invalid'}):
            with self.subTest(change=change):
                for endpoint in ('/api/input','/api/reconnect','/api/stream','/api/calibrate'):
                    self.assertEqual(self.request(changes=change,path=endpoint)[0], 403)
        self.assertEqual(len(self.server.hub.snapshot()['sessions']), 1)

    def test_invalid_json_and_size(self):
        for body in ('{', '[]', 'null', '"text"', '{}', 'x' * 4097):
            with self.subTest(body=body[:20]):
                self.assertEqual(self.request(body)[0], 400)
        self.assertEqual(self.request(changes={'Content-Type':'text/plain'})[0], 400)
        self.assertEqual(self.request(path='/api/missing')[0], 404)
        self.assertEqual(len(self.server.hub.snapshot()['sessions']), 1)

    def test_payload_size_boundaries(self):
        for size,expected in ((0,400),(4096,200),(4097,400)):
            body='' if not size else '{}'+' '*(size-2)
            self.assertEqual(self.request(body,path='/api/reconnect')[0],expected)
