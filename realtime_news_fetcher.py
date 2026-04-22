import feedparser
import pandas as pd
import time
from datetime import datetime

class RealtimeNewsFetcher:
    def __init__(self):
        # List of RSS feeds to monitor
        self.rss_feeds = {
            'BBC': 'http://feeds.bbci.co.uk/news/world/rss.xml',
            'CNN': 'http://rss.cnn.com/rss/cnn_world.rss',
            'Reuters': 'https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best',
            'AlJazeera': 'https://www.aljazeera.com/xml/rss/all.xml',
            'TheGuardian': 'https://www.theguardian.com/world/rss',
            'TechCrunch': 'https://techcrunch.com/feed/',
            'HackerNews': 'https://news.ycombinator.com/rss'
        }
    
    def fetch_news(self, source_name, feed_url, limit=10):
        """Fetch news from a specific RSS feed"""
        try:
            feed = feedparser.parse(feed_url)
            articles = []
            
            for entry in feed.entries[:limit]:
                articles.append({
                    'source': source_name,
                    'title': entry.get('title', ''),
                    'summary': entry.get('summary', ''),
                    'link': entry.get('link', ''),
                    'published': entry.get('published', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                    'fetched_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
            
            return articles
        except Exception as e:
            print(f"Error fetching from {source_name}: {e}")
            return []
    
    def fetch_all_news(self, limit_per_source=5):
        """Fetch news from all sources"""
        all_news = []
        
        for source_name, feed_url in self.rss_feeds.items():
            print(f"Fetching from {source_name}...")
            articles = self.fetch_news(source_name, feed_url, limit_per_source)
            all_news.extend(articles)
            time.sleep(1)  # Be respectful to servers
        
        return pd.DataFrame(all_news)
    
    def save_to_csv(self, df, filename='realtime_news.csv'):
        """Save news to CSV file"""
        df.to_csv(filename, index=False)
        print(f" Saved {len(df)} articles to {filename}")
        return filename

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print(" REAL-TIME NEWS FETCHER")
    print("=" * 60)
    
    fetcher = RealtimeNewsFetcher()
    
    # Fetch all news
    print("\n Fetching latest news from all sources...\n")
    news_df = fetcher.fetch_all_news(limit_per_source=5)
    
    # Display results
    print(f"\n Saved {len(news_df)} articles\n")
    print(news_df[['source', 'title', 'published']].head(10))
    
    # Save to CSV
    fetcher.save_to_csv(news_df)
    
    # Optional: Analyze news with your fake news detector
    print("\n" + "=" * 60)
    print(" ANALYZING NEWS WITH YOUR DETECTOR")
    print("=" * 60)
    
    # Import your detection function (if available)
    try:
        import joblib
        model = joblib.load('fake_news_model.pkl')
        vectorizer = joblib.load('vectorizer.pkl')
        
        def check_news(text):
            vec = vectorizer.transform([text])
            pred = model.predict(vec)[0]
            conf = model.predict_proba(vec)[0][pred]
            return "FAKE" if pred == 1 else "REAL", f"{conf:.1%}"
        
        print("\nAnalyzing first 5 headlines:\n")
        for idx, row in news_df.head(5).iterrows():
            verdict, confidence = check_news(row['title'])
            print(f" {row['title'][:60]}...")
            print(f"   Verdict: {verdict} | Confidence: {confidence}\n")
    except:
        print("Model not found. Run detector_kaggle.py first to train the model.")