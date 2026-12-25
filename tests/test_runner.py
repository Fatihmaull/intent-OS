import os,shutil,subprocess,tempfile,unittest
from pathlib import Path

@unittest.skipUnless(shutil.which('node') and Path('node_modules/playwright').exists(),'npm ci diperlukan untuk runner browser')
class RunnerTests(unittest.TestCase):
    def test_server_startup_failure_exits_and_cleans_temp_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);fake=root/'python3';fake.write_text('#!/bin/sh\nexit 17\n');fake.chmod(0o700)
            env=dict(os.environ,PATH=tmp+os.pathsep+os.environ['PATH'],TMPDIR=tmp,RESULT_PATH=str(root/'results.json'))
            result=subprocess.run([shutil.which('node'),'output/testing/browser.cjs'],env=env,capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,1)
            self.assertIn('server exit 17',result.stderr)
            self.assertFalse(list(root.glob('brainhub-browser-*')))
