import io,threading,unittest
from unittest.mock import Mock,patch
from brainhub.ao import AO

class SSEMatrixTests(unittest.TestCase):
    def test_reset_statuses(self):
        for status in (400,409,410,416):
            with self.subTest(status=status):
                conn=Mock();conn.getresponse.return_value.status=status
                with patch('brainhub.ao.http.client.HTTPConnection',return_value=conn):
                    self.assertEqual(list(AO(1).events(99,threading.Event())),[('reset',0)])
                self.assertEqual(conn.request.call_args.kwargs['headers']['Last-Event-ID'],'99')
                conn.close.assert_called_once()

    def test_heartbeat_truncated_frame_and_event_order(self):
        conn=Mock();response=conn.getresponse.return_value;response.status=200
        response.getheader.side_effect=lambda key,default=None:'text/event-stream' if key=='Content-Type' else '0'
        data=io.BytesIO(b': heartbeat\n\nid: 8\ndata: {}\n\nid: 8\n\nid: 7\n\nid: 11\n\nid: 12\ndata: truncated')
        response.readline.side_effect=data.readline
        values=[]
        with patch('brainhub.ao.http.client.HTTPConnection',return_value=conn):
            with self.assertRaises(ConnectionError):
                for value in AO(1).events(None,threading.Event()):values.append(value)
        self.assertEqual(values,[('ready',0),('event',8),('event',8),('event',7),('event',11)])
        self.assertNotIn('Last-Event-ID',conn.request.call_args.kwargs['headers'])
