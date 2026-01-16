import unittest
from unittest import mock
import asyncio

# Import the module under test
import sys
sys.path.append('d:/threadsbot/backend')  # ensure import works
import autoposter

class TestAutoPoster(unittest.IsolatedAsyncioTestCase):
    async def test_post_message_calls_api_and_returns_id(self):
        # Arrange: mock load_session to return dummy credentials and cookies
        dummy_username = 'testuser'
        dummy_token = 'dummy_token'
        dummy_csrftoken = 'dummy_csrf'
        dummy_cookies = {'csrftoken': dummy_csrftoken, 'sessionid': 'dummy_session'}
        with mock.patch.object(autoposter, 'load_session', return_value=(dummy_username, dummy_token, dummy_csrftoken, dummy_cookies)):
            # Mock ThreadsAPI and its methods
            mock_api = mock.AsyncMock()
            mock_api.post.return_value = '1234567890'
            # Mock init_api to return our mock_api
            with mock.patch.object(autoposter, 'init_api', return_value=mock_api):
                # Act
                result = await autoposter.post_message('hello world')
                # Assert
                self.assertEqual(result, '1234567890')
                mock_api.post.assert_awaited_once_with(caption='hello world')

if __name__ == '__main__':
    unittest.main()
