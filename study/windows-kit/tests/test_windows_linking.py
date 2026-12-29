"""Verify the actual runner's library paths with Clang's Windows driver."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
import runner


class LinkCommands(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='BloodBench path test ')
        self.addCleanup(temp.cleanup)
        self.work=Path(temp.name).resolve()
        (self.work/'bin').mkdir()
        for name in ['measure.c','screen.c']:
            shutil.copyfile(HERE/'suite'/name,self.work/name)
        # Empty files are sufficient for the driver's input path checks (-###).
        for name in ['SDL2.lib','SDL2.dll']:
            (self.work/name).touch()

    def test_missing_local_sdl_diagnosed_before_compilation(self):
        (self.work/'SDL2.lib').unlink()
        with self.assertRaisesRegex(RuntimeError,'SDL2.lib'):
            runner.compile_helpers(self.work,lambda cmd:self.fail('Unexpected compiler launch'))

    def test_kernel32_and_local_imports(self):
        calls=[]
        def capture(cmd):
            calls.append(cmd)
            # Model the expected compiler outputs for file staging.
            for name in (['measure.exe'] if 'measure.c' in cmd else ['screen.lib','screen.dll']):
                (self.work/name).touch()
        runner.compile_helpers(self.work,capture)
        measure,graphics=calls
        self.assertIn('-lkernel32',measure)
        self.assertFalse(any(x.lower().endswith('.lib') for x in measure))
        self.assertIn(str(self.work/'SDL2.lib'),graphics)
        self.assertIn('#define PSAPI_VERSION 2',(self.work/'measure.c').read_text())
        driver=shutil.which('clang.exe' if os.name=='nt' else 'clang')
        if not driver:self.skipTest('Clang not on PATH')
        for cmd in calls:
            probe=subprocess.run([driver,*cmd[1:],'-###'],cwd=self.work,stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,encoding='utf8',errors='replace')
            out=probe.stdout.lower()
            self.assertEqual(probe.returncode,0,out)
            self.assertNotIn('error:',out)
            self.assertIn('lld-link',out)
            if 'measure.c' in cmd:
                self.assertIn('kernel32.lib',out)
                self.assertNotIn('psapi.lib',out)
            else:
                self.assertIn('implib:screen.lib',out)


if __name__=='__main__':unittest.main()
