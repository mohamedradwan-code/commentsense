import requests
import re
from urllib.parse import urlparse, parse_qs
from typing import List, Optional

class YouTubeAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://www.googleapis.com/youtube/v3"
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from various YouTube URL formats"""
        try:
            parsed = urlparse(url.strip())
            
            # Handle youtu.be format
            if 'youtu.be' in parsed.netloc:
                return parsed.path.lstrip('/')
            
            # Handle youtube.com formats
            if 'youtube.com' in parsed.netloc:
                # Standard watch URL
                if 'v' in parse_qs(parsed.query):
                    return parse_qs(parsed.query)['v'][0]
                
                # Shorts format
                shorts_match = re.search(r'/shorts/([a-zA-Z0-9_-]+)', parsed.path)
                if shorts_match:
                    return shorts_match.group(1)
                
                # Embed format
                embed_match = re.search(r'/embed/([a-zA-Z0-9_-]+)', parsed.path)
                if embed_match:
                    return embed_match.group(1)
            
            return None
            
        except Exception:
            return None
    
    def fetch_comments(self, video_id: str, max_results: int = 100) -> List[str]:
        """Fetch comments for a given video ID"""
        url = f"{self.base_url}/commentThreads"
        
        params = {
            'part': 'snippet',
            'videoId': video_id,
            'maxResults': min(max_results, 100),  # YouTube API limit
            'textFormat': 'plainText',
            'key': self.api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=30)
            
            if not response.ok:
                if response.status_code == 403:
                    error_data = response.json()
                    if 'commentsDisabled' in str(error_data):
                        raise Exception("Comments are disabled for this video")
                    elif 'quotaExceeded' in str(error_data):
                        raise Exception("YouTube API quota exceeded. Please try again later.")
                    else:
                        raise Exception(f"YouTube API access denied: {error_data.get('error', {}).get('message', 'Unknown error')}")
                elif response.status_code == 404:
                    raise Exception("Video not found. Please check the URL.")
                else:
                    raise Exception(f"YouTube API error: {response.status_code} - {response.text}")
            
            data = response.json()
            comments = []
            
            for item in data.get('items', []):
                comment_text = item.get('snippet', {}).get('topLevelComment', {}).get('snippet', {}).get('textDisplay', '')
                if comment_text:
                    comments.append(comment_text)
            
            return comments
            
        except requests.exceptions.Timeout:
            raise Exception("Request timeout. Please try again.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error: {str(e)}")
        except Exception as e:
            raise Exception(str(e))
