"""Disposable TLS fixture; local-only and no system trust changes."""
from collections import deque
from http.server import HTTPServer
from pathlib import Path
import runpy
import ssl
import subprocess

HTTP=runpy.run_path(str(Path(__file__).with_name('server.py')))

def make_certificate(directory):
    folder=Path(directory)
    cert=folder/'fixture-cert.pem'
    key=folder/'fixture-key.pem'
    if cert.exists() or key.exists():
        raise FileExistsError('fixture paths must be fresh')
    subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-sha256','-noenc','-days','1','-subj','/CN=127.0.0.1','-addext','subjectAltName=IP:127.0.0.1','-addext','basicConstraints=critical,CA:TRUE','-keyout',str(key),'-out',str(cert)],check=True,capture_output=True,timeout=30)
    key.chmod(0o600)
    return cert,key

class TLSFixtureServer(HTTPServer):
    def get_request(self):
        conn,addr=super().get_request()
        try:
            conn.settimeout(2.0)
            return self.tls_context.wrap_socket(conn,server_side=True),addr
        except OSError:
            conn.close()
            raise

def make_tls_server(cert,key,port=0):
    context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version=ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certfile=str(cert),keyfile=str(key))
    server=TLSFixtureServer(('127.0.0.1',port),HTTP['Handler'])
    server.tls_context=context
    server.events=deque(maxlen=256)
    return server
