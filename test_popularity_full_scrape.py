import unittest
from unittest.mock import MagicMock, patch, ANY
import sys
import os
from datetime import datetime, timezone

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.services.popularity_service import process_popularity_check
import app.output.csv_writer # For patching

class TestPopularityFullScrape(unittest.TestCase):
    
    @patch('app.services.video_service.process_video_list')
    @patch('app.services.popularity_service.channel')
    @patch('app.services.popularity_service.video')
    @patch('app.services.popularity_service.state')
    @patch('app.services.popularity_service.generate_popularity_markdown')
    @patch('app.output.csv_writer.generate_csv') # Patch the function directly on the module
    def test_full_scrape_trigger(self, mock_csv_gen, mock_md, mock_state, mock_video, mock_channel, mock_process_video_list):
        # Setup mocks
        mock_channel.extract_channel_id.return_value = ('id', '123')
        mock_channel.get_channel_id.return_value = '123'
        mock_channel.get_channel_stats.return_value = {
            'statistics': {'subscriberCount': '100'},
            'contentDetails': {'relatedPlaylists': {'uploads': 'UU123'}}
        }
        mock_channel.get_playlist_items.return_value = ['v1', 'v2']
        
        now = datetime.now(timezone.utc)
        
        mock_video.get_videos_details.return_value = [
            {
                'id': 'v1',
                'snippet': {
                    'title': 'Video 1',
                    'channelTitle': 'Test Channel',
                    'publishedAt': now.isoformat().replace('+00:00', 'Z'),
                    'thumbnails': {'high': {'url': 'http://thumb'}}
                },
                'statistics': {'viewCount': '100', 'likeCount': '10', 'commentCount': '5'}
            },
            {
                'id': 'v2',
                'snippet': {
                    'title': 'Video 2',
                    'channelTitle': 'Test Channel',
                    'publishedAt': now.isoformat().replace('+00:00', 'Z'),
                    'thumbnails': {'high': {'url': 'http://thumb'}}
                },
                'statistics': {'viewCount': '200', 'likeCount': '20', 'commentCount': '10'}
            }
        ]
        
        # Call process_popularity_check
        process_popularity_check(
            session_id='test_session_scrape',
            channel_urls=['http://test'],
            output_props={'formats': ['md', 'csv']},
            output_path='test_output',
            top_n=5,
            bottom_n=5
        )
        
        # Verify process_video_list was called
        # We expect it to be called with a list of URLs and output_props having include_captions=False
        self.assertTrue(mock_process_video_list.called, "process_video_list should be called")
        
        args, kwargs = mock_process_video_list.call_args
        # args: (session_id, video_urls, output_props)
        # kwargs: output_path
        
        video_urls_arg = args[1]
        output_props_arg = args[2]
        
        print(f"Called with URLs: {video_urls_arg}")
        print(f"Called with output_props: {output_props_arg}")
        
        self.assertEqual(len(video_urls_arg), 2, "Should have 2 videos (1 top + 1 bottom)")
        self.assertFalse(output_props_arg['include_captions'], "include_captions should be False")
        self.assertFalse(output_props_arg['include_comments'], "include_comments should be False")
        
        print("SUCCESS: Full scrape triggered with correct parameters.")

if __name__ == '__main__':
    unittest.main()
