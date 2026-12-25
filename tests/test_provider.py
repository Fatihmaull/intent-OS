import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from brainhub.acp_fixture import run_codex

class ProviderTests(unittest.TestCase):
    def test_missing_ticket_never_launches(self):
        with tempfile.TemporaryDirectory() as tmp, patch('brainhub.acp_fixture.subprocess.Popen') as launch, patch('brainhub.acp_fixture.emit') as emit:
            run_codex('s',1,Path(tmp),Path(tmp)/'command')
            launch.assert_not_called()
            self.assertIn('error',emit.call_args.kwargs)

    def test_exit_failure_and_empty_output(self):
        for code in (0,1):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as tmp:
                marker=Path(tmp)/'command';marker.with_suffix('.ticket').write_text('brief')
                env={'BRAINHUB_CODEX':'fixture-cli','BRAINHUB_LOGIN_DIR':tmp,'TMPDIR':tmp}
                proc=Mock();proc.pid=12345;proc.poll.return_value=code;proc.returncode=code
                with patch.dict(os.environ,env), patch('brainhub.acp_fixture.subprocess.Popen',return_value=proc) as launch, patch('brainhub.acp_fixture.emit') as emit:
                    run_codex('s',1,Path(tmp),marker)
                    self.assertIn('error',emit.call_args.kwargs)
                    self.assertTrue(marker.with_suffix('.consumed').exists())
                    run_codex('s',1,Path(tmp),marker)
                    self.assertEqual(launch.call_count,1)

    def test_timeout_terminates_process_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker=Path(tmp)/'command';marker.with_suffix('.ticket').write_text('brief')
            env={'BRAINHUB_CODEX':'fixture-cli','BRAINHUB_LOGIN_DIR':tmp,'TMPDIR':tmp}
            proc=Mock();proc.poll.return_value=None;proc.pid=12345
            with patch.dict(os.environ,env), patch('brainhub.acp_fixture.subprocess.Popen',return_value=proc), patch('brainhub.acp_fixture.emit') as emit, patch('brainhub.acp_fixture.time.monotonic',side_effect=[0,241]), patch('brainhub.acp_fixture.os.killpg') as kill:
                run_codex('s',1,Path(tmp),marker)
                kill.assert_called_once()
                proc.wait.assert_called_once_with(timeout=3)
                self.assertIn('error',emit.call_args.kwargs)

    def test_adapter_termination_reaps_real_child(self):
        import json,subprocess,sys,time
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);marker=root/'command';marker.with_suffix('.ticket').write_text('brief')
            cli=root/'fake-cli';cli.write_text('#!'+sys.executable+'\nimport time\ntime.sleep(60)\n');cli.chmod(0o700)
            env=dict(os.environ,BRAINHUB_CODEX=str(cli),BRAINHUB_LOGIN_DIR=tmp,TMPDIR=tmp)
            code="from pathlib import Path;from brainhub.acp_fixture import run_codex;import sys;run_codex('s',1,Path(sys.argv[1]),Path(sys.argv[1])/'command')"
            parent=subprocess.Popen([sys.executable,'-c',code,tmp],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            child=None
            try:
                deadline=time.monotonic()+5
                while not marker.with_suffix('.process.json').exists() and time.monotonic()<deadline:time.sleep(.01)
                child=json.loads(marker.with_suffix('.process.json').read_text())['pid']
                parent.terminate();parent.wait(timeout=5)
                with self.assertRaises(ProcessLookupError):os.kill(child,0)
            finally:
                if parent.poll() is None:parent.kill();parent.wait()
                if child:
                    try:os.kill(child,9)
                    except ProcessLookupError:pass
                for pipe in (parent.stdin,parent.stdout,parent.stderr):pipe.close()

    def test_termination_during_process_start_is_cleaned_up(self):
        import signal
        with tempfile.TemporaryDirectory() as tmp:
            marker=Path(tmp)/'command';marker.with_suffix('.ticket').write_text('brief')
            env={'BRAINHUB_CODEX':'fixture-cli','BRAINHUB_LOGIN_DIR':tmp,'TMPDIR':tmp}
            proc=Mock();proc.pid=12345;proc.poll.return_value=None
            previous=signal.getsignal(signal.SIGTERM)
            def launch(*args,**kwargs):
                signal.getsignal(signal.SIGTERM)(signal.SIGTERM,None)
                return proc
            with patch.dict(os.environ,env),patch('brainhub.acp_fixture.subprocess.Popen',side_effect=launch),patch('brainhub.acp_fixture.os.killpg') as kill:
                with self.assertRaises(SystemExit):run_codex('s',1,Path(tmp),marker)
                kill.assert_called_once_with(proc.pid,signal.SIGTERM)
                proc.wait.assert_called_once_with(timeout=3)
            self.assertEqual(signal.getsignal(signal.SIGTERM),previous)
