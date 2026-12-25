import sqlite3,tempfile,unittest,uuid
from pathlib import Path
from unittest.mock import Mock,patch
from brainhub.control import Hub,new_session,selected,Conflict
from test_hub import Pilot

class ClosureTests(unittest.TestCase):
    def configured(self,action,filename=':memory:'):
        hub=Hub(filename);self.addCleanup(hub.db.close);s=hub.read()
        if action=='codex':s['codex']=True
        if action not in ('delegate','codex'):
            builder=new_session('builder','Builder','selesai');builder['revision']=1;s['sessions'].append(builder);s['selected']=builder['id']
            if action in ('allow','deny'):builder.update(status='menunggu izin',request=0)
            if action=='accept':
                builder.update(revision=2,test_result='Tes lulus')
                s['sessions'].append(new_session('reviewer','Reviewer','selesai',source=builder['id'],source_revision=2))
        with hub.db:hub.save(s)
        return hub,Pilot(hub)

    def test_all_previews_cancel_hold_and_confirm(self):
        for action in ('delegate','codex','review','revise','allow','deny','accept'):
            with self.subTest(action=action):
                hub,p=self.configured(action);lab=Mock();hub.lab=lab
                p.choose(action);p.input('select');lab.run.assert_not_called()
                p.choose('back');lab.run.assert_not_called()
                p.confirm(action);lab.run.assert_called_once()
                p.input('select');self.assertEqual(lab.run.call_count,1)

    def test_changed_preview_identity_rejected(self):
        for field in ('turn','revision','request'):
            with self.subTest(field=field):
                hub,p=self.configured('allow');p.choose('allow');p.input('neutral');event=p.event('select')
                s=hub.read();selected(s)[field]='changed'
                with hub.db:hub.save(s)
                with self.assertRaises(Conflict):hub.input(event)
                self.assertEqual(selected(hub.snapshot())['status'],'menunggu izin')

    def test_offline_input_cannot_arm_or_dispatch(self):
        hub,p=self.configured('delegate');p.choose('delegate');hub.disconnected()
        for signal in ('neutral','select','next','bad'):
            state=p.input(signal);self.assertFalse(state['armed']);self.assertIsNone(state['pending']);self.assertEqual(len(state['sessions']),1)

    def test_database_failure_prevents_external_effect(self):
        hub,p=self.configured('delegate');hub.lab=Mock();p.choose('delegate');p.input('neutral')
        with patch.object(hub,'save',side_effect=sqlite3.OperationalError('disk full')):
            with self.assertRaises(sqlite3.OperationalError):p.input('select')
        hub.lab.run.assert_not_called()

    def test_restart_before_external_send_remains_blocked(self):
        class Crash(BaseException):pass
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'hub.db';lab=Mock();lab.run.side_effect=Crash;lab.ao.request.return_value={'sessions':[]}
            hub=Hub(path,lab=lab);p=Pilot(hub);p.choose('delegate');p.input('neutral');event=p.event('select')
            with self.assertRaises(Crash):hub.input(event)
            hub.db.close();hub=Hub(path,lab=lab)
            try:
                for _ in range(2):
                    self.assertTrue(hub.reconnect()['unresolved']);self.assertFalse(hub.input(event)['menu'])
                self.assertEqual(lab.run.call_count,1)
            finally:hub.db.close()

    def test_permission_identity_and_offered_decisions(self):
        from brainhub.ao_lab import Lab
        for variant in ('valid-zero','wrong-turn','resolved','not-offered'):
            with self.subTest(variant=variant):
                ao=Mock();lab=Lab(ao,'project',None)
                activity=dict(activityKind='approval',status='pending',turnId='t',requestId=0,summary='read',detail={'decisions':[{'id':'allow'}]})
                if variant=='wrong-turn':activity['turnId']='other'
                if variant=='resolved':activity['status']='resolved'
                if variant=='not-offered':activity['detail']['decisions']=[{'id':'reject'}]
                ao.conversation.return_value={'activities':[activity]}
                ao.resolve.side_effect=lambda *args: setattr(ao.conversation,'return_value',{'activities':[]})
                lab.wait_turn=Mock(return_value='t')
                old=dict(id='s',worker='w',ao_turn='t',request=0)
                before=dict(selected='s',sessions=[old]);after=dict(selected='s',sessions=[dict(old)])
                if variant=='valid-zero':
                    lab.run('allow',before,after,str(uuid.uuid4()));ao.resolve.assert_called_once_with('w',0,'allow')
                else:
                    with self.assertRaises(ValueError):lab.run('allow',before,after,str(uuid.uuid4()))
                    ao.resolve.assert_not_called()

    def test_picker_wrap_and_journal_retention(self):
        for count in (1,2,12):
            hub=Hub(':memory:');self.addCleanup(hub.db.close);s=hub.read()
            s['sessions'] += [new_session('builder',str(i),'selesai') for i in range(count-1)]
            with hub.db:hub.save(s)
            p=Pilot(hub);p.choose('sessions');size=len(hub.snapshot()['menu'])
            for _ in range(size):p.input('neutral');p.input('next')
            self.assertEqual(hub.snapshot()['cursor'],0)
            p.choose('back');self.assertFalse(hub.snapshot()['picker'])
            for _ in range(45):p.input('neutral');p.input('next')
            self.assertGreater(hub.db.execute('SELECT count(*) FROM inputs').fetchone()[0],90)

    def test_crash_before_send_all_preview_actions(self):
        class Crash(BaseException):pass
        for action in ('delegate','codex','review','revise','allow','deny','accept'):
            with self.subTest(action=action),tempfile.TemporaryDirectory() as directory:
                path=Path(directory)/'hub.db';hub,p=self.configured(action,path);lab=Mock();hub.lab=lab
                lab.run.side_effect=Crash;lab.verify_patch.side_effect=ValueError('snapshot unavailable');lab.ao.request.return_value={'sessions':[]};lab.ao.conversation.return_value={'turns':[],'activities':[]}
                p.choose(action);p.input('neutral');event=p.event('select')
                with self.assertRaises(Crash):hub.input(event)
                hub.db.close();restored=Hub(path,lab=lab)
                try:
                    for _ in range(2):
                        state=restored.reconnect();self.assertTrue(state['unresolved']);self.assertFalse(restored.input(event)['menu'])
                    self.assertEqual(lab.run.call_count,1)
                finally:restored.db.close()

    def test_agent_payload_contains_brief_not_signal_trace(self):
        from brainhub.ao_lab import Lab
        from brainhub.control import BRIEF
        with tempfile.TemporaryDirectory() as directory:
            ao=Mock();ao.delegate.return_value={'workerId':'w'};lab=Lab(ao,'project',Path(directory));lab.wait_turn=Mock(return_value='t')
            before=dict(selected='p',sessions=[dict(id='p')],trace=[[123,456,789]],token='fixture-secret-not-real')
            after=dict(selected='b',sessions=[dict(id='b',role='builder')],trace=before['trace'])
            lab.run('delegate',before,after,str(uuid.uuid4()))
            prompt=ao.delegate.call_args.args[1]
            self.assertIn(BRIEF,prompt);self.assertNotIn('fixture-secret-not-real',prompt);self.assertNotIn('456',prompt)

    def test_stream_trace_not_persisted_in_state(self):
        hub=Hub(':memory:');self.addCleanup(hub.db.close)
        for i in range(30):
            state=hub.snapshot()
            with patch('brainhub.control.time.monotonic',return_value=i/10):
                hub.tick(dict(id=str(uuid.uuid4()),version=state['version'],session=state['selected'],signal='neutral'))
        saved=hub.db.execute('SELECT data FROM hub').fetchone()[0]
        self.assertNotIn('"trace"',saved);self.assertNotIn('"rows"',saved);self.assertNotIn('"token"',saved)

    def test_codex_menus_do_not_claim_fixture_capabilities(self):
        from brainhub.control import options
        hub=Hub(':memory:');self.addCleanup(hub.db.close);state=hub.read()
        session=new_session('codex','Codex','berjalan');state['sessions'].append(session);state['selected']=session['id']
        for status in ('berjalan','selesai','gagal','dihentikan'):
            for diff in ('','diff --git a/a b/a'):
                session.update(status=status,ao_diff=diff)
                menu=dict(options(state))
                self.assertFalse({'allow','deny','review','revise','accept'}&set(menu))
                self.assertEqual('stop' in menu,status=='berjalan');self.assertEqual('diff' in menu,bool(diff))

    def test_stopped_revision_cannot_use_old_review_for_acceptance(self):
        hub,p=self.configured('revise');state=hub.read();builder=selected(state)
        state['sessions'].append(new_session('reviewer','Old reviewer','selesai',source=builder['id'],source_revision=1))
        with hub.db:hub.save(state)
        p.confirm('revise');p.choose('stop')
        self.assertEqual(selected(hub.snapshot())['revision'],1)
        self.assertNotIn('accept',[m['id'] for m in hub.snapshot()['menu']])
