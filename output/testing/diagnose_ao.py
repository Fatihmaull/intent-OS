import os
import sys
import unittest
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), 'tests')]
from brainhub.ao_lab import Lab
from test_hub import IntegrationTests
original = Lab.verify_patch
def verify(self, session):
    try:
        return original(self, session)
    except Exception as error:
        print('VERIFY FAILURE', type(error).__name__, str(error), 'worker', session.get('worker'), flush=True)
        try:
            version, patches = self.ao.workspace(session['worker'])
            print('SNAPSHOT', session.get('workspace_version'), version, 'same_content', session.get('ao_diff') == '\n'.join(patches), flush=True)
        except Exception as extra:
            print('SNAPSHOT ERROR', str(extra), flush=True)
        raise
Lab.verify_patch = verify
suite = unittest.defaultTestLoader.discover('tests')
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
