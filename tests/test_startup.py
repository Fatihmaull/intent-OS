import subprocess,sys,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from brainhub.ao_lab import laboratory

class StartupTests(unittest.TestCase):
    def test_codex_flag_requires_ao(self):
        result=subprocess.run([sys.executable,'-m','brainhub','--codex'],capture_output=True,text=True,timeout=5)
        self.assertEqual(result.returncode,2)
        self.assertIn('memerlukan --ao-lab',result.stderr)

    def test_missing_binary_does_not_start_lab(self):
        with self.assertRaises(FileNotFoundError):
            with laboratory(Path('/nonexistent/brainhub-ao-test')):self.fail('unexpected lab')

    def test_failed_login_never_starts_daemon_or_task(self):
        with patch('brainhub.ao_lab.subprocess.check_output',return_value='ao 0.15.9 commit b9504148a7f8'),patch('brainhub.ao_lab.socket.socket') as socket,patch('brainhub.ao_lab.shutil.which',return_value='/fake/codex'),patch('brainhub.ao_lab.subprocess.run',return_value=Mock(returncode=1)),patch('brainhub.ao_lab.subprocess.Popen') as launch:
            socket.return_value.__enter__.return_value.getsockname.return_value=('127.0.0.1',12345)
            with self.assertRaises(RuntimeError):
                with laboratory(Path('/fake/ao'),codex=True):self.fail('login failure accepted')
            launch.assert_not_called()
