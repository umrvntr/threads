import unittest
from unittest import mock
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

class TestThreadsBot(unittest.TestCase):
    """Test suite for ThreadsBot class (TDD - tests first)"""
    
    @mock.patch('threads_bot.load_session')
    @mock.patch('threads_bot.init_api')
    def test_post_single_message(self, mock_init_api, mock_load_session):
        """Test posting a single message"""
        from threads_bot import ThreadsBot
        
        # Setup mocks
        mock_load_session.return_value = ("user", "token", "csrf", {"csrf": "token"})
        mock_api = mock.AsyncMock()
        mock_api.post.return_value = "post_123"
        mock_init_api.return_value = mock_api
        
        # Test
        bot = ThreadsBot()
        result = asyncio.run(bot.post("Hello world"))
        
        self.assertEqual(result, "post_123")
        mock_api.post.assert_called_once_with(caption="Hello world")
    
    @mock.patch('threads_bot.load_session')
    @mock.patch('threads_bot.init_api')
    def test_comment_on_post(self, mock_init_api, mock_load_session):
        """Test commenting on a post"""
        from threads_bot import ThreadsBot
        
        # Setup mocks
        mock_load_session.return_value = ("user", "token", "csrf", {"csrf": "token"})
        mock_api = mock.AsyncMock()
        mock_api.post.return_value = "comment_456"
        mock_init_api.return_value = mock_api
        
        # Test
        bot = ThreadsBot()
        result = asyncio.run(bot.comment("post_123", "Great post!"))
        
        self.assertEqual(result, "comment_456")
        mock_api.post.assert_called_once_with(caption="Great post!", parent_post_id="post_123")
    
    @mock.patch('threads_bot.load_session')
    def test_missing_session_file(self, mock_load_session):
        """Test error handling when session file is missing"""
        from threads_bot import ThreadsBot
        
        mock_load_session.side_effect = FileNotFoundError("Session file not found")
        
        with self.assertRaises(FileNotFoundError):
            ThreadsBot()

if __name__ == '__main__':
    unittest.main()
