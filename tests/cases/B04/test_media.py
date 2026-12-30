"""Loopback media transport and redirect fixtures; no browser acceptance claim."""
import hashlib
import http.client
from pathlib import Path
import runpy
from threading import Thread
import unittest

ROOT=Path(__file__).resolve().parents[3]
FIXTURE=runpy.run_path(str(ROOT/'tests/fixtures/server.py'))

class MediaFixture(unittest.TestCase):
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

    def get(self,path,headers=None):
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        try:
            conn.request('GET',path,headers=headers or {})
            response=conn.getresponse()
            return response.status,dict(response.getheaders()),response.read()
        finally:
            conn.close()

    def test_media_and_exact_bytes(self):
        status,_,body=self.get('/media')
        self.assertEqual(status,200)
        self.assertIn(b'<video',body)
        self.assertIn(b'src="/media/sample.webm"',body)
        status,headers,video=self.get('/media/sample.webm')
        self.assertEqual(status,200)
        self.assertEqual(headers['Content-Type'],'video/webm')
        self.assertEqual(len(video),550)
        self.assertEqual(hashlib.sha256(video).hexdigest(),'19ce562746c4cdb99f2a75db2b23a802f0c6f83ef32adf7f3e6863e3410bcc5e')

    def test_bounded_ranges(self):
        status,_,video=self.get('/media/sample.webm')
        self.assertEqual(status,200)
        status,headers,part=self.get('/media/sample.webm',{'Range':'bytes=0-31'})
        self.assertEqual(status,206)
        self.assertEqual(headers['Content-Range'],'bytes 0-31/550')
        self.assertEqual(part,video[:32])
        status,headers,part=self.get('/media/sample.webm',{'Range':'bytes=512-'})
        self.assertEqual(status,206)
        self.assertEqual(headers['Content-Range'],'bytes 512-549/550')
        self.assertEqual(part,video[512:])
        for value in ('bytes=550-','bytes=10-0','bytes=0-1,5-6'):
            with self.subTest(value=value):
                status,headers,part=self.get('/media/sample.webm',{'Range':value})
                self.assertEqual(status,416)
                self.assertEqual(headers['Content-Range'],'bytes */550')
                self.assertEqual(part,b'')

    def test_redirect_destination(self):
        status,headers,_=self.get('/redirect')
        self.assertEqual(status,302)
        self.assertEqual(headers['Location'],'/article')
        status,_,body=self.get(headers['Location'])
        self.assertEqual(status,200)
        self.assertIn(b'Local field notes',body)

if __name__=='__main__':unittest.main()
