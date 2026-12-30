"""Fixture trust and refusal; not a claim about Blood's TLS implementation."""
import http.client
from pathlib import Path
import runpy
import socket
import ssl
import tempfile
from threading import Thread
import unittest

ROOT=Path(__file__).resolve().parents[3]
FIXTURE=runpy.run_path(str(ROOT/'tests/fixtures/tls.py'))

class TLSFixture(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='blowser-b04-tls-')
        self.addCleanup(self.temp.cleanup)
        cert,key=FIXTURE['make_certificate'](self.temp.name)
        self.trust=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.trust.minimum_version=ssl.TLSVersion.TLSv1_2
        self.trust.load_verify_locations(cafile=str(cert))
        self.server=FIXTURE['make_tls_server'](cert,key)
        self.worker=Thread(target=self.server.serve_forever,daemon=True)
        self.worker.start()
        self.addCleanup(self.stop)

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join(3)
        self.assertFalse(self.worker.is_alive())

    def article(self,context):
        conn=http.client.HTTPSConnection('127.0.0.1',self.server.server_port,context=context,timeout=3)
        try:
            conn.request('GET','/article')
            response=conn.getresponse()
            return response.status,response.read()
        finally:
            conn.close()

    def test_scoped_trust(self):
        self.assertTrue(self.trust.check_hostname)
        self.assertEqual(self.trust.verify_mode,ssl.CERT_REQUIRED)
        status,body=self.article(self.trust)
        self.assertEqual(status,200)
        self.assertEqual(body,FIXTURE['HTTP']['paths']['/article'])

    def test_refuse_untrusted_and_wrong_hostname_then_recover(self):
        unrelated=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        unrelated.minimum_version=ssl.TLSVersion.TLSv1_2
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.article(unrelated)
        with socket.create_connection(('127.0.0.1',self.server.server_port),timeout=3) as raw:
            with self.assertRaises(ssl.SSLCertVerificationError):
                with self.trust.wrap_socket(raw,server_hostname='wrong.invalid'):
                    self.fail('mismatched identity unexpectedly accepted')
        status,body=self.article(self.trust)
        self.assertEqual(status,200)
        self.assertEqual(body,FIXTURE['HTTP']['paths']['/article'])

if __name__=='__main__':unittest.main()
