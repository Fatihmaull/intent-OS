import json,os,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
from brainhub.ao_lab import laboratory,await_value
from brainhub.control import Hub,selected
from brainhub.sync import EventSync
from test_hub import Pilot

@unittest.skipUnless(os.getenv('BRAINHUB_AO'),'BRAINHUB_AO belum diatur')
class CLILifecycleTests(unittest.TestCase):
    def test_stub_cli_stop_after_daemon_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            cli=Path(directory)/'fake-codex'
            cli.write_text('#!'+sys.executable+'\nimport sys,time\nif sys.argv[1:3]==["login","status"]:sys.exit(0)\ntime.sleep(60)\n');cli.chmod(0o700)
            with patch('brainhub.ao_lab.shutil.which',return_value=str(cli)):
                with laboratory(Path(os.environ['BRAINHUB_AO']).resolve(),codex=True) as lab:
                    hub=Hub(lab.root/'cli.sqlite3',lab=lab);sync=None;child=None
                    try:
                        p=Pilot(hub);target=selected(p.confirm('codex'));metadata=(lab.root/target['marker']).with_suffix('.process.json')
                        await_value(lambda:metadata.exists(),bool,'CLI started');child=json.loads(metadata.read_text())['pid'];os.kill(child,0)
                        sync=EventSync(hub);old=lab.process();old.terminate();old.wait(timeout=20)
                        await_value(hub.snapshot,lambda s:lab.process().pid!=old.pid and not s.get('offline'),'restart with CLI')
                        p.choose('stop')
                        def stopped():
                            try:os.kill(child,0);return False
                            except ProcessLookupError:return True
                        await_value(stopped,bool,'CLI stopped')
                        self.assertEqual(selected(hub.snapshot())['status'],'dihentikan')
                    finally:
                        if sync:sync.close()
                        hub.db.close()
                self.assertIsNotNone(lab.process().poll());self.assertFalse(lab.root.exists())
