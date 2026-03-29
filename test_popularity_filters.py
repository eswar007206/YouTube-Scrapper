import unittest
from unittest.mock import MagicMock, patch
import sys
import os
from datetime import datetime, timedelta, timezone

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.services.popularity_service import process_popularity_check
import app.output.csv_writer # Ensure loaded for patching

class TestPopularityFilters(unittest.TestCase):
    
    @patch('app.services.popularity_service.channel')
    @patch('app.services.popularity_service.video')
    @patch('app.services.popularity_service.state')
    @patch('app.services.popularity_service.generate_popularity_markdown')
    @patch('app.output.csv_writer')
    def test_filters(self, mock_csv, mock_md, mock_state, mock_video, mock_channel):
        # Setup mocks
        mock_channel.extract_channel_id.return_value = ('id', '123')
        mock_channel.get_channel_id.return_value = '123'
        mock_channel.get_channel_stats.return_value = {
            'statistics': {'subscriberCount': '100'},
            'contentDetails': {'relatedPlaylists': {'uploads': 'UU123'}}
        }
        mock_channel.get_playlist_items.return_value = ['v1', 'v2', 'v3', 'v4']
        
        now = datetime.now(timezone.utc)
        
        mock_video.get_videos_details.return_value = [
            {
                'id': 'v1',
                'snippet': {
                    'title': 'Video 1 (Today)',
                    'channelTitle': 'Test Channel',
                    'publishedAt': now.isoformat().replace('+00:00', 'Z')
                },
                'statistics': {'viewCount': '100', 'likeCount': '10', 'commentCount': '5'}
            },
            {
                'id': 'v2',
                'snippet': {
                    'title': 'Video 2 (Yesterday)',
                    'channelTitle': 'Test Channel',
                    'publishedAt': (now - timedelta(days=1)).isoformat().replace('+00:00', 'Z')
                },
                'statistics': {'viewCount': '200', 'likeCount': '20', 'commentCount': '10'}
            },
            {
                'id': 'v3',
                'snippet': {
                    'title': 'Video 3 (10 days ago)',
                    'channelTitle': 'Test Channel',
                    'publishedAt': (now - timedelta(days=10)).isoformat().replace('+00:00', 'Z')
                },
                'statistics': {'viewCount': '300', 'likeCount': '30', 'commentCount': '15'}
            }
        ]
        
        # Test Case: Last 5 days, Top 2
        # Expected: v3 excluded. v2 (200 views) and v1 (100 views) included.
        # Sorted: v2, v1.
        
        process_popularity_check(
            session_id='test_session',
            channel_urls=['http://test'],
            output_props={'formats': ['md', 'csv']},
            output_path='test_output',
            days_filter=5,
            top_n=2,
            bottom_n=2
        )
        
        # Verify Generate Markdown was called with correct list
        self.assertTrue(mock_md.called)
        
        # Check arguments given to generate_popularity_markdown
        # Call args: (videos, output_path, title)
        # We expect 2 calls: Top 2 and Bottom 2
        
        calls = mock_md.call_args_list
        top_call = calls[0]
        top_videos = top_call[0][0]
        
        self.assertEqual(len(top_videos), 2, "Should have 2 top videos")
        self.assertEqual(top_videos[0]['title'], 'Video 2 (Yesterday)', "First video should be v2 (most views)")
        self.assertEqual(top_videos[1]['title'], 'Video 1 (Today)', "Second video should be v1")
        
        print("SUCCESS: Filters applied correctly.")

if __name__ == '__main__':
    unittest.main()
