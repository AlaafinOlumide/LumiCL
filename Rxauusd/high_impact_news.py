import os
import requests
import logging
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

class NewsMonitor:
    
    def __init__(self):
        self.news_api_key = os.getenv('NEWS_API_KEY')
        self.base_url = "https://newsapi.org/v2/everything"
        
        # High-impact keywords for gold
        self.keywords = [
            'federal reserve',
            'interest rate',
            'inflation',
            'fed powell',
            'fomc',
            'gold reserve',
            'dollar index',
            'geopolitical crisis',
            'war',
            'banking crisis'
        ]
    
    def check_upcoming_news(self):
        """
        Check for high-impact news in the next 2 hours
        Returns warning message or empty string
        """
        if not self.news_api_key:
            logger.warning("NEWS_API_KEY not configured, skipping news check")
            return ""
        
        try:
            # Calculate time window (past 1 hour to future 1 hour)
            now = datetime.now(timezone.utc)
            from_time = (now - timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%S')
            to_time = (now + timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%S')
            
            # Search for news
            params = {
                'q': ' OR '.join(self.keywords),
                'from': from_time,
                'sortBy': 'publishedAt',
                'language': 'en',
                'apiKey': self.news_api_key,
                'pageSize': 5
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('totalResults', 0) > 0:
                    articles = data.get('articles', [])
                    
                    # Check for high-impact keywords in titles
                    high_impact_found = False
                    for article in articles[:3]:  # Check top 3
                        title = article.get('title', '').lower()
                        if any(keyword in title for keyword in ['fed', 'interest rate', 'fomc', 'powell', 'crisis', 'war']):
                            high_impact_found = True
                            break
                    
                    if high_impact_found:
                        return "⚠️ *HIGH NEWS RISK* - Major economic/geopolitical news detected"
                
            return ""
            
        except Exception as e:
            logger.error(f"Error checking news: {e}")
            return ""
    
    def get_economic_calendar(self):
        """
        Alternative: Check economic calendar for scheduled events
        This is a placeholder - integrate with a proper economic calendar API
        """
        # You can integrate with services like:
        # - Forex Factory API
        # - Investing.com Economic Calendar
        # - Trading Economics API
        
        # For now, return empty
        return []