"""HTTP fixture tests; browser DOM and engine evidence remain independent."""
import http.client
import runpy
from pathlib import Path
from threading import Thread
from time import monotonic, sleep
import unittest

ROOT=Path(__file__).resolve().parents[3]
FIXTURE=runpy.run_path(str(ROOT/'tests/fixtures/server.py'))

class Fixture(unittest.TestCase):
    def setUp(self):
        self.server=FIXTURE['make_server']()
        self.worker=Thread(target=self.server.serve_forever,daemon=True)
        self.worker.start()
        self.addCleanup(self.stop)
    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join(3)
        self.assertFalse(self.worker.is_alive())
    def get(self, path):
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        try:
            conn.request('GET',path); response=conn.getresponse()
            return response.status,response.getheaders(),response.read()
        finally: conn.close()
    def test_replay(self):
        outcomes=[]
        for _ in range(2):
            before=len(self.server.events)
            content=[]
            for path in ('/article','/table','/grid','/form','/rtl','/gallery','/image/amber.svg','/app','/frame','/svg','/redirect','/download'):
                status,headers,body=self.get(path)
                self.assertEqual(status,302 if path=='/redirect' else 200)
                if path=='/redirect': self.assertIn(('Location','/article'),headers)
                if path=='/download': self.assertIn(('Content-Disposition','attachment; filename="fixture.txt"'),headers)
                content.append(body)
            deadline=monotonic()+1
            while len(self.server.events)<before+len(content) and monotonic()<deadline:sleep(.01)
            outcomes.append((content,list(self.server.events)[before:]))
        self.assertEqual(outcomes[0],outcomes[1])
        self.assertEqual(len(outcomes[0][1]),12)
        self.assertEqual(outcomes[0][0][0].count(b'<section '),40)
        self.assertEqual(outcomes[0][0][1].count(b'<tr>'),101)
    def test_cancel_slow_stream(self):
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        try:
            conn.request('GET','/slow'); resp=conn.getresponse()
            self.assertEqual(resp.status,200); self.assertGreater(len(resp.read(128)),0)
            resp.close()
        finally: conn.close()
        deadline=monotonic()+4
        while ('/slow','connection_closed') not in self.server.events and monotonic()<deadline:sleep(.02)
        self.assertIn(('/slow','connection_closed'),self.server.events)
        self.assertNotIn(('/slow','complete'),self.server.events)
        self.assertEqual(self.get('/article')[0],200)
    def test_unknown_path(self):
        self.assertEqual(self.get('/missing')[0],404)

if __name__=='__main__':unittest.main()
