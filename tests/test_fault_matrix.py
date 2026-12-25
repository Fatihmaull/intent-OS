import os,unittest
from pathlib import Path
from unittest.mock import patch
import test_hub
from brainhub.ao_lab import laboratory
from brainhub.control import Hub

@unittest.skipUnless(os.getenv('BRAINHUB_AO'),'BRAINHUB_AO belum diatur')
class FaultMatrixTests(unittest.TestCase):
    def test_lost_response_each_workflow_operation(self):
        self.exercise(False)

    def test_restart_after_effect_before_local_commit(self):
        self.exercise(True)

    def exercise(self, crash):
        class ProcessCrash(BaseException):
            pass
        with laboratory(Path(os.environ['BRAINHUB_AO']).resolve()) as lab:
            hub=Hub(lab.root/'faults.sqlite3',lab=lab)
            original=lab.run;faults=set();counts={}
            def run(action,before,after,event_id):
                counts[event_id]=counts.get(event_id,0)+1
                original(action,before,after,event_id)
                if action=='allow':
                    import json
                    old=next(s for s in before['sessions'] if s['id']==before['selected'])
                    Path('output/testing/approval-evidence.json').write_text(json.dumps(lab.ao.conversation(old['worker']).get('activities',[]),indent=2))
                if action not in faults:
                    faults.add(action)
                    if crash:
                        raise ProcessCrash()
                    raise TimeoutError('injected response loss after operation')
            class RecoveringPilot(test_hub.Pilot):
                def input(self,label):
                    event=self.event(label)
                    try:
                        state=self.hub.input(event)
                    except ProcessCrash:
                        self.hub.db.close()
                        restored=Hub(lab.root/'faults.sqlite3',lab=lab)
                        self.hub.__dict__.update(restored.__dict__)
                        state=self.hub.snapshot()
                    if state.get('unresolved'):
                        state=self.hub.reconnect()
                        if state.get('unresolved'):raise AssertionError('Recovery failed: '+str(state['outbox'][0]) if 'outbox' in state else state['note'])
                        # Retransmission of the same event must never run the action again.
                        from concurrent.futures import ThreadPoolExecutor
                        with ThreadPoolExecutor(8) as pool:
                            list(pool.map(self.hub.input,[event]*8))
                    return state
            try:
                with patch.object(lab,'run',side_effect=run),patch.object(test_hub,'Pilot',RecoveringPilot):
                    test_hub.walkthrough(self,hub)
                self.assertTrue({'delegate','stop','ask','allow','advance','diff','review','revise','accept'}<=faults)
                self.assertTrue(all(n==1 for n in counts.values()))
            finally:hub.db.close()
