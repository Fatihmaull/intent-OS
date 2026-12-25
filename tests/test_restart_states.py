import os,unittest
from pathlib import Path
from brainhub.ao_lab import laboratory,await_value
from brainhub.control import Hub,selected
from brainhub.sync import EventSync
from test_hub import Pilot

@unittest.skipUnless(os.getenv('BRAINHUB_AO'),'BRAINHUB_AO belum diatur')
class RestartStateTests(unittest.TestCase):
    def test_restart_with_pending_permission_and_active_companion(self):
        with laboratory(Path(os.environ['BRAINHUB_AO']).resolve()) as lab:
            hub=Hub(lab.root/'restart.sqlite3',lab=lab);sync=None
            try:
                p=Pilot(hub);planner=hub.snapshot()['selected'];first=selected(p.confirm('delegate'));p.choose('ask');request=selected(hub.snapshot())['request']
                p.switch(planner);second=selected(p.confirm('delegate'));p.switch(first['id'])
                sync=EventSync(hub);await_value(hub.snapshot,lambda s:s.get('ao_cursor',0)>0,'cursor')
                old=lab.process();old.terminate();old.wait(timeout=20)
                state=await_value(hub.snapshot,lambda s:lab.process().pid!=old.pid and not s.get('offline'),'restart')
                self.assertEqual(selected(state)['request'],request)
                self.assertEqual(selected(state)['status'],'menunggu izin')
                self.assertEqual(next(s for s in state['sessions'] if s['id']==second['id'])['status'],'berjalan')
                self.assertFalse(state['armed']);self.assertIsNone(state['pending'])
            finally:
                if sync:sync.close()
                hub.db.close()
        self.assertFalse(sync.thread.is_alive())
        self.assertIsNotNone(lab.process().poll())
        self.assertFalse(lab.root.exists())

    def test_completed_turn_stop_does_not_interrupt_next_turn(self):
        import uuid
        with laboratory(Path(os.environ['BRAINHUB_AO']).resolve()) as lab:
            hub=Hub(lab.root/'race.sqlite3',lab=lab)
            try:
                p=Pilot(hub);old=selected(p.confirm('delegate'))
                (lab.root/old['marker']).write_text('advance');lab.wait_turn(old,'completed')
                command=str(uuid.uuid4());new=lab.ao.message(old['worker'],'LAB_revise_'+uuid.UUID(command).hex+' revise',command)
                active=dict(old,ao_turn=new['turnId']);lab.wait_turn(active,'running')
                p.input('neutral');p.input('select');state=hub.reconnect()
                self.assertFalse(state.get('unresolved'))
                self.assertEqual(selected(state)['status'],'selesai')
                lab.wait_turn(active,'running')
            finally:hub.db.close()
        self.assertIsNotNone(lab.process().poll())
        self.assertFalse(lab.root.exists())
