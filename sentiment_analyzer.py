import re
import math
from typing import List, Dict, Any

class SentimentAnalyzer:
    def __init__(self):
        # Positive words (expanded list)
        self.positive_words = {
            'good', 'great', 'love', 'amazing', 'awesome', 'nice', 'cool', 'thanks', 'thank',
            'best', 'happy', 'wow', 'fun', 'perfect', 'helpful', 'like', 'liked', 'beautiful',
            'bravo', 'excellent', 'fantastic', 'wonderful', 'brilliant', 'incredible', 'outstanding',
            'superb', 'marvelous', 'fabulous', 'terrific', 'magnificent', 'spectacular', 'phenomenal',
            'delightful', 'charming', 'lovely', 'pleasant', 'enjoyable', 'entertaining', 'inspiring',
            'motivating', 'uplifting', 'positive', 'optimistic', 'cheerful', 'joyful', 'excited',
            'thrilled', 'impressed', 'satisfied', 'pleased', 'glad', 'grateful', 'thankful'
        }
        
        # Negative words (expanded list)
        self.negative_words = {
            'bad', 'terrible', 'awful', 'hate', 'worst', 'boring', 'fake', 'stupid', 'ugly',
            'trash', 'dislike', 'disappointed', 'angry', 'bug', 'error', 'lag', 'slow', 'cringe',
            'horrible', 'disgusting', 'pathetic', 'useless', 'worthless', 'annoying', 'frustrating',
            'irritating', 'infuriating', 'ridiculous', 'absurd', 'nonsense', 'garbage', 'junk',
            'waste', 'lame', 'dumb', 'idiotic', 'moronic', 'foolish', 'silly', 'pointless',
            'meaningless', 'hopeless', 'sad', 'depressing', 'disturbing', 'shocking', 'offensive',
            'rude', 'inappropriate', 'unacceptable', 'disappointing', 'unsatisfactory', 'poor'
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text for analysis"""
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        return text
    
    def extract_words(self, text: str) -> List[str]:
        """Extract words from text, removing punctuation and emojis"""
        # Convert to lowercase and remove non-alphanumeric characters
        cleaned = re.sub(r'[^a-zA-Z0-9\s]', ' ', text.lower())
        
        # Split into words and filter empty strings
        words = [word for word in cleaned.split() if word]
        
        return words
    
    def calculate_sentiment_score(self, text: str) -> float:
        """Calculate sentiment score for a single text"""
        words = self.extract_words(text)
        
        if not words:
            return 0.0
        
        score = 0
        
        # Count positive and negative words
        for word in words:
            if word in self.positive_words:
                score += 1
            elif word in self.negative_words:
                score -= 1
        
        # Normalize score based on text length
        # Use square root to prevent very long texts from dominating
        normalized_score = score / math.sqrt(len(words))
        
        # Clamp to [-1, 1] range
        return max(-1.0, min(1.0, normalized_score))
    
    def categorize_sentiment(self, score: float, threshold: float = 0.15) -> str:
        """Categorize sentiment based on score"""
        if score > threshold:
            return 'positive'
        elif score < -threshold:
            return 'negative'
        else:
            return 'neutral'
    
    def analyze_comments(self, comments: List[str], threshold: float = 0.15) -> Dict[str, Any]:
        """Analyze sentiment for a list of comments"""
        if not comments:
            return {
                'total': 0,
                'avg_score': 0.0,
                'counts': {'positive': 0, 'negative': 0, 'neutral': 0},
                'top_positive': [],
                'top_negative': [],
                'sample': []
            }
        
        # Clean and score all comments
        scored_comments = []
        total_score = 0
        
        for comment_text in comments:
            cleaned_text = self.clean_text(comment_text)
            if not cleaned_text:  # Skip empty comments
                continue
                
            score = self.calculate_sentiment_score(cleaned_text)
            sentiment = self.categorize_sentiment(score, threshold)
            
            scored_comments.append({
                'text': cleaned_text,
                'score': score,
                'sentiment': sentiment
            })
            
            total_score += score
        
        if not scored_comments:
            return {
                'total': 0,
                'avg_score': 0.0,
                'counts': {'positive': 0, 'negative': 0, 'neutral': 0},
                'top_positive': [],
                'top_negative': [],
                'sample': []
            }
        
        # Calculate statistics
        total_comments = len(scored_comments)
        avg_score = total_score / total_comments
        
        # Count sentiments
        positive_count = sum(1 for c in scored_comments if c['sentiment'] == 'positive')
        negative_count = sum(1 for c in scored_comments if c['sentiment'] == 'negative')
        neutral_count = total_comments - positive_count - negative_count
        
        # Get top positive and negative comments
        sorted_by_score = sorted(scored_comments, key=lambda x: x['score'])
        top_negative = sorted_by_score[:3]  # Most negative (lowest scores)
        top_positive = sorted(scored_comments, key=lambda x: x['score'], reverse=True)[:3]  # Most positive
        
        # Sample for detailed view (up to 20 comments)
        sample = scored_comments[:20]
        
        return {
            'total': total_comments,
            'avg_score': avg_score,
            'counts': {
                'positive': positive_count,
                'negative': negative_count,
                'neutral': neutral_count
            },
            'top_positive': top_positive,
            'top_negative': top_negative,
            'sample': sample
        }
