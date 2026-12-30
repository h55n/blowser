import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
SCRIPT=ROOT/'tools'/'review_scope.py'
ENV={**os.environ,'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull}

class ScopeGit(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo=Path(self.temp.name)
        self.git('init','-q','--template=')
        self.git('config','user.name','Local fixture')
        self.git('config','user.email','fixture@example.invalid')
        self.git('config','core.filemode','true')
        self.git('config','core.symlinks','true')
        self.path=self.repo/'ui/theme/palette'
        self.path.parent.mkdir(parents=True)
        (self.path.parent/'existing').write_text('ink\n')
        self.base=self.commit()

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.repo,text=True,env=ENV).strip()

    def commit(self):
        self.git('add','-A')
        self.git('commit','-qm','fixture')
        return self.git('rev-parse','HEAD')

    def check(self,expected):
        head=self.commit()
        run=subprocess.run([sys.executable,'-B',str(SCRIPT),'B10',self.base,head],cwd=self.repo,env=ENV,capture_output=True,text=True)
        self.assertEqual(run.returncode,expected,run.stdout+run.stderr)
        self.assertIn('REVIEW_REQUIRED' if expected==0 else 'HOLD',run.stdout)

    def test_regular_add(self):
        self.path.write_text('ink\n')
        self.check(0)

    def test_executable_add(self):
        self.path.write_text('ink\n')
        self.path.chmod(0o755)
        self.check(1)

    def test_symlink_add(self):
        self.path.symlink_to('existing')
        self.check(1)

    def test_mode_change(self):
        (self.path.parent/'existing').chmod(0o755)
        self.check(1)

    def test_normalizing_executable_mode_requires_review(self):
        path=self.path.parent/'existing'
        path.chmod(0o755)
        self.base=self.commit()
        path.chmod(0o644)
        self.check(1)

    def test_regular_modify(self):
        (self.path.parent/'existing').write_text('ink updated\n')
        self.check(0)

    def test_malformed_metadata_fails_closed(self):
        spec=importlib.util.spec_from_file_location('trusted_scope_test',SCRIPT)
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with patch.object(mod.sys,'argv',[str(SCRIPT),'B10','a'*40,'b'*40]), patch.object(mod.subprocess,'check_output',side_effect=[b'',b':000000 100644 malformed malformed A\0ui/theme/palette\0',b'+ink\n']),contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                mod.main()

if __name__=='__main__':unittest.main()
