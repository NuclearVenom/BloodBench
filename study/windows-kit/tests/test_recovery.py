"""Offline regression tests. Run with a normal Python 3.12 interpreter."""
import hashlib
import io
from pathlib import Path
import socket
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from urllib.error import HTTPError, URLError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import portable as p
import windows_tools as wt
from console_ui import Progress, SaveSetup, pause_setup, format_bar


URL='https://example.invalid/archive'
DATA=bytes(range(256))*1200
KEY='package.zip'
DIGEST=hashlib.sha256(DATA).hexdigest()


class Reply(io.BytesIO):
    def __init__(self,data,start=None,total=len(DATA),error=None):
        super().__init__(data)
        self.url=URL
        self.status=200 if start is None else 206
        self.headers={'Content-Length':str(total-(start or 0))}
        if start is not None:
            self.headers['Content-Range']=f'bytes {start}-{total-1}/{total}'
        self.error=error

    def read(self,n=-1):
        if self.error and self.tell()>=p.CHUNK:
            raise self.error
        return super().read(n)


class Recovery(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cache=Path(folder.name)
        self.dest=self.cache/KEY
        self.console=io.StringIO()
        self.enterContext(redirect_stdout(self.console))
        self.enterContext(patch.object(p,'files',{KEY:[URL,DIGEST]}))
        self.enterContext(patch.object(p,'sizes',{KEY:len(DATA)}))
        self.part=p.partial(self.cache,KEY)

    def download(self,replies,answers=()):
        with patch.object(p.urllib.request,'urlopen',side_effect=replies) as op,patch('builtins.input',side_effect=answers):
            p.fetch(self.cache,Progress(),lambda msg:pause_setup(msg,'Run-Benchmarks.cmd'))
        self.assertEqual(self.dest.read_bytes(),DATA)
        self.assertFalse(self.part.exists())
        self.assertIn('100%',self.console.getvalue())
        return [c.args[0].get_header('Range') for c in op.call_args_list]

    def test_dns_11001_pauses_each_time(self):
        err=URLError(socket.gaierror(11001,'getaddrinfo failed'))
        self.assertEqual(self.download([err,err,Reply(DATA)],['','R']),[None,None,None])
        self.assertEqual(self.console.getvalue().count('SETUP PAUSED'),2)
        self.assertIn('DNS lookup failed',self.console.getvalue())

    def test_timeout_and_enter(self):
        off=p.CHUNK
        ranges=self.download([Reply(DATA,error=TimeoutError()),Reply(DATA[off:],off)],[''])
        self.assertEqual(ranges,[None,f'bytes={off}-'])

    def test_save_then_relaunch(self):
        with self.assertRaises(SaveSetup):
            self.download([Reply(DATA[:99111])],['S'])
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.part.read_bytes(),DATA[:99111])
        self.assertEqual(self.download([Reply(DATA[99111:],99111)]),['bytes=99111-'])

    def test_no_console_saves(self):
        with self.assertRaises(SaveSetup):
            self.download([Reply(DATA[:31000])],[EOFError()])
        self.assertEqual(self.part.stat().st_size,31000)

    def test_server_ignores_range(self):
        self.part.write_bytes(DATA[:5765])
        self.assertEqual(self.download([Reply(DATA)]),['bytes=5765-'])

    def test_server_rejects_range(self):
        self.part.write_bytes(DATA[:34])
        err=HTTPError(URL,416,'Range not satisfiable',{},None)
        self.assertEqual(self.download([err,Reply(DATA)]),['bytes=34-',None])

    def test_bad_start_never_appended(self):
        self.part.write_bytes(DATA[:34])
        self.assertEqual(self.download([Reply(DATA[10:],10),Reply(DATA)]),['bytes=34-',None])

    def test_corrupt_file_never_published(self):
        wrong=DATA[:-1]+b'?'
        with self.assertRaises(SaveSetup):
            self.download([Reply(wrong)],['s'])
        self.assertFalse(self.dest.exists())
        self.assertFalse(self.part.exists())
        self.assertEqual(self.download([Reply(DATA)]),[None])

    def test_stale_complete_partial_and_valid_cache_skip_network(self):
        self.part.write_bytes(DATA)
        self.assertEqual(self.download([]),[])
        self.assertEqual(self.download([]),[])

    def test_wrong_file_size(self):
        self.assertEqual(self.download([Reply(DATA,total=11),Reply(DATA)],['']),[None,None])

    def test_progress(self):
        self.assertIn('  0%',format_bar('Build',0,204))
        self.assertIn(' 50%',format_bar('Runs',1224,2448))
        self.assertIn('100%',format_bar('Runs',2448,2448))
        self.assertIn('MiB',format_bar('Packages',123,321234))

    def test_installer_rechecks_and_retries(self):
        vc={'env':'x64'}
        with patch.object(wt.shutil,'which',return_value='winget.exe'), \
             patch('builtins.input',side_effect=['y','']), \
             patch.object(wt.sp,'call',side_effect=[1,0]) as install, \
             patch.object(wt,'discover',side_effect=[(vc,None),(vc,None),(vc,'LLVM')]):
            self.assertEqual(wt.install_missing(vc,None,lambda msg:pause_setup(msg,'Run-Benchmarks.cmd')),(vc,'LLVM'))
            self.assertEqual(install.call_count,2)
            self.assertIn('SETUP PAUSED',self.console.getvalue())


if __name__=='__main__':unittest.main()
