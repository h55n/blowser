import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[3]
TOOL = runpy.run_path(str(ROOT / 'vendor' / 'validate_pins.py'))
parse = TOOL['parse_manifest']
validate = TOOL['validate']
PinError = TOOL['PinError']


class PinManifest(unittest.TestCase):
    def setUp(self):
        self.record = parse((ROOT / 'vendor' / 'pins.json').read_bytes())

    def test_current_manifest_never_accepts_b02(self):
        result = validate(self.record)
        self.assertEqual(result['metadata'], 'valid')
        self.assertEqual(result['engineArchiveDigest'], 'missing')
        self.assertEqual(result['engineArchiveBytes'], 'not checked')
        self.assertEqual(result['compilerArchiveBytes'], 'not checked')
        self.assertEqual(result['engineBuild'], 'unverified')
        self.assertEqual(result['b02'], 'held')

    def test_recorded_digest_is_not_verified(self):
        changed = copy.deepcopy(self.record)
        changed['engine']['archiveSha256'] = 'f' * 64
        result = validate(changed)
        self.assertEqual(result['engineArchiveDigest'], 'recorded')
        self.assertEqual(result['engineArchiveBytes'], 'not checked')
        self.assertEqual(result['engineBuild'], 'unverified')
        self.assertEqual(result['b02'], 'held')

    def test_invalid_fields_fail(self):
        for path, value in [
            (('schema',), True), (('schema',), 2),
            (('engine', 'commit'), 'main'), (('engine', 'commit'), '0' * 40),
            (('engine', 'archiveSha256'), 'abc'),
            (('engine', 'repo'), 'https://github.com/other/engine'),
            (('engine', 'validation'), 'verified'),
            (('compiler', 'tag'), 'latest'),
            (('compiler', 'installerSha256'), 'F' * 64),
            (('compiler', 'releaseArchiveSha256'), {'linux-x86_64': 'f' * 64}),
            (('compiler', 'validation'), 'engine production-ready'),
        ]:
            with self.subTest(path=path):
                changed = copy.deepcopy(self.record)
                parent = changed
                for key in path[:-1]:
                    parent = parent[key]
                parent[path[-1]] = value
                with self.assertRaises(PinError):
                    validate(changed)

    def test_missing_fields_fail(self):
        for section, key in [('engine', 'noticeBlob'), ('compiler', 'tag')]:
            with self.subTest(section=section, key=key):
                changed = copy.deepcopy(self.record)
                del changed[section][key]
                with self.assertRaises(PinError):
                    validate(changed)

    def test_cli_holds_and_refuses_invalid_input(self):
        command = [sys.executable, '-I', str(ROOT / 'vendor' / 'validate_pins.py')]
        valid = subprocess.run(command, capture_output=True, text=True, check=True, timeout=5)
        self.assertEqual(json.loads(valid.stdout)['b02'], 'held')
        with tempfile.TemporaryDirectory() as directory:
            invalid = Path(directory) / 'bad.json'
            invalid.write_bytes(b'{"schema":NaN}')
            run = subprocess.run(command + [str(invalid)], capture_output=True, text=True, timeout=5)
            self.assertEqual(run.returncode, 1)
            self.assertEqual(run.stdout, '')
            self.assertIn('Invalid pin metadata', run.stderr)

    def test_invalid_json_fails(self):
        for index, raw in enumerate([b'{"schema":1,"schema":1}', b'{', b' ' * 65537, b'\xff',
            b'{"schema":NaN}', b'{"schema":Infinity}', b'{"schema":-Infinity}',
            b'{"engine":{"commit":"x","commit":"y"}}', b'{"schema":'+b'1'*5000+b'}']):
            with self.subTest(index=index):
                with self.assertRaises(PinError):
                    parse(raw)


if __name__ == '__main__':
    unittest.main()
