import unittest
from unittest.mock import Mock, patch
from brainhub.ao import AO, WorkspaceRefreshing
from brainhub.ao_lab import Lab

class WorkspaceTests(unittest.TestCase):
    def manifest(self, **flags):
        return dict(stale=False, degraded=False, truncated=False, refreshing=False,
                    files=[], workspaceVersion='v1', **{}) | flags

    @patch('brainhub.ao.time.sleep')
    def test_refresh_retries_reads_only(self, sleep):
        ao=AO(1)
        ao.request=Mock(side_effect=[self.manifest(refreshing=True), self.manifest()])
        self.assertEqual(ao.workspace('worker'), ('v1', []))
        self.assertEqual(ao.request.call_count, 2)
        self.assertTrue(all(len(c.args)==1 for c in ao.request.call_args_list))

    def test_incomplete_snapshot_is_rejected(self):
        for flag in ('degraded','truncated'):
            ao=AO(1); ao.request=Mock(return_value=self.manifest(**{flag:True}))
            with self.assertRaises(ValueError): ao.workspace('worker')
            self.assertEqual(ao.request.call_count,1)

    @patch('brainhub.ao.time.sleep')
    @patch('brainhub.ao.time.monotonic', side_effect=[0, 3])
    def test_refresh_is_bounded(self, clock, sleep):
        ao=AO(1); ao.request=Mock(return_value=self.manifest(stale=True))
        with self.assertRaises(WorkspaceRefreshing): ao.workspace('worker')
        self.assertEqual(ao.request.call_count,1)

    def test_new_version_or_content_never_approved(self):
        for result in (('v2',['new']), ('v1',['new'])):
            ao=Mock(); ao.workspace.return_value=result
            with self.assertRaises(ValueError):
                Lab(ao,'project',None).verify_patch(dict(worker='worker',workspace_version='v1',ao_diff='old'))

    def test_partial_diff_never_returned(self):
        for issue in ('errors','deferred','truncated'):
            ao=AO(1)
            manifest=self.manifest(files=[{'path':'ledger.py'}])
            group=dict(errors=[],deferred=False,truncated=False,patch='patch')
            group[issue]=['failure'] if issue=='errors' else True
            ao.request=Mock(side_effect=[manifest,dict(workspaceVersion='v1',groups=[group])])
            with self.assertRaises(ValueError):ao.workspace('worker')

    def test_manifest_changes_during_diff(self):
        ao=AO(1)
        ao.request=Mock(side_effect=[self.manifest(files=[{'path':'ledger.py'}]),dict(workspaceVersion='v2',groups=[])])
        with self.assertRaises(ValueError):ao.workspace('worker')

    def test_identical_complete_diff_survives_manifest_refresh(self):
        ao=Mock();ao.workspace.return_value=('v2',['old'])
        Lab(ao,'project',None).verify_patch(dict(worker='worker',workspace_version='v1',ao_diff='old'))

    def test_large_manifest_rejected_before_diff(self):
        ao=AO(1);ao.request=Mock(return_value=self.manifest(files=[{'path':str(i)} for i in range(101)]))
        with self.assertRaises(ValueError):ao.workspace('worker')
        self.assertEqual(ao.request.call_count,1)
