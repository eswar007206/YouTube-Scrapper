import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.services.popularity_service import process_popularity_check

class TestPopularityService(unittest.TestCase):
    @patch('app.services.popularity_service.channel')
    @patch('app.services.popularity_service.video')
    @patch('app.services.popularity_service.state')
    @patch('app.services.popularity_service.generate_popularity_markdown')
    @patch('app.services.popularity_service.csv_writer')
    def test_process_popularity_check(self, mock_csv, mock_md, mock_state, mock_video, mock_channel):
        # Setup mocks
        mock_channel.extract_channel_id.return_value = ('id', 'UC123')
        mock_channel.get_channel_id.return_value = 'UC123'
        mock_channel.get_channel_stats.return_value = {
            "statistics": {"subscriberCount": "1000"},
            "contentDetails": {
                "relatedPlaylists": {
                    "uploads": "UU123"
                }
            }
        }
        mock_channel.get_playlist_items.return_value = ['vid1', 'vid2', 'vid3']
        
        mock_video.get_videos_details.return_value = [
            {
                "id": "vid1",
                "snippet": {
                    "title": "Video 1",
                    "channelTitle": "Channel 1",
                    "publishedAt": "2023-01-01T00:00:00Z",
                    "channelId": "UC123"
                },
                "statistics": {
                    "viewCount": "100",
                    "likeCount": "10",
                    "commentCount": "5"
                }
            },
            {
                "id": "vid2",
                "snippet": {
                    "title": "Video 2",
                    "channelTitle": "Channel 1",
                    "publishedAt": "2023-01-02T00:00:00Z",
                    "channelId": "UC123"
                },
                "statistics": {
                    "viewCount": "200", # Most popular
                    "likeCount": "20",
                    "commentCount": "10"
                }
            },
            {
                "id": "vid3",
                "snippet": {
                    "title": "Video 3",
                    "channelTitle": "Channel 1",
                    "publishedAt": "2023-01-03T00:00:00Z",
                    "channelId": "UC123"
                },
                "statistics": {
                    "viewCount": "50", # Least popular
                    "likeCount": "5",
                    "commentCount": "2"
                }
            }
        ]
        
        # Run function
        process_popularity_check(
            "test_session", 
            ["https://youtube.com/channel/UC123"], 
            {"formats": ["csv", "md"]}, 
            output_path="test_output"
        )
        
        # Verify calls
        mock_channel.get_playlist_items.assert_called_with("UU123")
        mock_video.get_videos_details.assert_called_with(['vid1', 'vid2', 'vid3'])
        
        # Verify CSV generation
        self.assertTrue(mock_csv.generate_csv.called)
        # Check if top 30 contains vid2 (200 views)
        top_args = mock_csv.generate_csv.call_args_list[0][0][0]
        self.assertEqual(top_args[0]['views'], 200)
        
        # Check if bottom 30 contains vid3 (50 views)
        # Note: with 3 videos, top 30 has all 3, bottom 30 has all 3.
        # But let's check sorting.
        # Top 30 should be sorted by views desc: vid2, vid1, vid3
        self.assertEqual(top_args[0]['views'], 200)
        self.assertEqual(top_args[1]['views'], 100)
        self.assertEqual(top_args[2]['views'], 50)
        
        # Bottom 30 logic:
        # bottom_30 = all_videos_data[-30:] if len(all_videos_data) > 30 else []
        # Wait, my logic was:
        # bottom_30 = all_videos_data[-30:] if len(all_videos_data) > 30 else []
        # If len <= 30, bottom_30 is empty?
        # That might be wrong if I want to show "least viewed" even if there are few videos.
        # But usually "top 30" and "bottom 30" implies a large set.
        # If I have 3 videos, they are all in top 30.
        # If I want bottom 30, it should probably be the last 30 of the sorted list?
        # My code: `bottom_30 = all_videos_data[-30:] if len(all_videos_data) > 30 else []`
        # So if len <= 30, bottom_30 is empty.
        # This seems intentional to avoid duplication if the list is small.
        # But maybe user wants to see "least viewed" specifically?
        # If I have 5 videos, top 30 shows all 5 (sorted desc). The last one is the least viewed.
        # So bottom 30 list is redundant if len <= 30.
        
        # Verify progress calls
        # 1. Initial "processing channel 1/1"
        # 2. "fetching details"
        # 3. "completed channel 1"
        # 4. "generating MD"
        # 5. "generating CSV"
        # 6. Final completion
        
        # Check if completed=1 was called (since we have 1 channel)
        # We can inspect mock_state.update_progress calls
        
        # Find call with status="completed"
        completion_call = None
        for call in mock_state.update_progress.call_args_list:
            if call.kwargs.get('status') == 'completed':
                completion_call = call
                break
        
        self.assertIsNotNone(completion_call)
        # Should be 1 (number of channels), not 3 (number of videos)
        self.assertEqual(completion_call.kwargs.get('completed'), 1)

if __name__ == '__main__':
    unittest.main()
