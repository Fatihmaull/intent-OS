import unittest
import uuid
from unittest.mock import Mock
from brainhub.sync import recover

class RecoveryTests(unittest.TestCase):
    def test_unique_identity_and_pagination(self):
        command=str(uuid.uuid4())
        prefix='LAB_build_'+uuid.UUID(command).hex+' task'
        for kind, expected in [('one',True),('none',False),('two',False),('assistant',False),('foreign',False),('pages',False),('message-pages',False)]:
            with self.subTest(kind=kind):
                lab=Mock();lab.project='project'
                workers=[dict(id='worker',projectId='project',mode='chat')]
                if kind=='foreign':workers[0]['projectId']='elsewhere'
                listing=dict(sessions=workers)
                if kind=='pages':listing['nextCursor']='next'
                lab.ao.request.return_value=listing
                messages=[dict(role='user',text=prefix,turnId='turn')]
                if kind=='none':messages=[]
                if kind=='two':messages*=2
                if kind=='assistant':messages[0]['role']='assistant'
                conversation=dict(messages=messages)
                if kind=='message-pages':conversation['nextCursor']='next'
                lab.ao.conversation.return_value=conversation
                before=dict(selected='planner',sessions=[dict(id='planner')])
                target=dict(selected='builder',sessions=[dict(id='builder')])
                self.assertEqual(recover(lab,before,'delegate',target,command),expected)
                if expected:self.assertEqual(target['sessions'][0]['ao_turn'],'turn')
                lab.run.assert_not_called()

    def test_permission_recovery_requires_exact_decision(self):
        for action,decision,expected in [('allow','allow',True),('allow','reject',False),('deny','reject',True),('deny','allow',False),('deny',None,False)]:
            with self.subTest(action=action,decision=decision):
                lab=Mock();old=dict(id='builder',worker='worker',ao_turn='turn',request=0)
                before=dict(selected='builder',sessions=[old]);target=dict(selected='builder',sessions=[dict(old)])
                lab.ao.conversation.return_value=dict(turns=[dict(id='turn',state='running' if action=='allow' else 'completed')],activities=[dict(requestId=0,turnId='turn',status='resolved',detail=dict(decision=decision))])
                self.assertEqual(recover(lab,before,action,target,str(uuid.uuid4())),expected)

    def test_stop_loses_race_to_completion_without_false_stopped_status(self):
        lab=Mock();lab.ao.conversation.return_value=dict(turns=[dict(id='old-turn',state='completed'),dict(id='new-turn',state='running')],messages=[],activities=[])
        old=dict(id='s',role='builder',revision=0,status='berjalan',worker='w',ao_turn='old-turn')
        before=dict(selected='s',sessions=[old]);target=dict(selected='s',sessions=[dict(old,status='dihentikan')])
        self.assertTrue(recover(lab,before,'stop',target,str(uuid.uuid4())))
        self.assertEqual(target['sessions'][0]['status'],'selesai')
        self.assertEqual(target['sessions'][0]['ao_turn'],'old-turn')
        self.assertEqual(target['sessions'][0]['revision'],1)
        lab.ao.interrupt.assert_not_called()
