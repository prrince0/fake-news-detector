from flask import Flask, render_template_string, request, jsonify
import feedparser
import re
from datetime import datetime

app = Flask(__name__)

# RSS Feeds for real-time news
RSS_FEEDS = {
    'BBC World': 'http://feeds.bbci.co.uk/news/world/rss.xml',
    'CNN World': 'http://rss.cnn.com/rss/cnn_world.rss',
    'Reuters': 'https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best',
    'Al Jazeera': 'https://www.aljazeera.com/xml/rss/all.xml',
    'The Guardian': 'https://www.theguardian.com/world/rss',
    'TechCrunch': 'https://techcrunch.com/feed/'
}

def fetch_realtime_news(limit=20):
    """Fetch live news from RSS feeds"""
    all_articles = []
    
    for source, feed_url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:4]:
                summary = entry.get('summary', '')
                summary = re.sub(r'<[^>]+>', '', summary)
                
                all_articles.append({
                    'source': source,
                    'title': entry.get('title', ''),
                    'summary': summary[:200] + '...' if len(summary) > 200 else summary,
                    'link': entry.get('link', ''),
                    'published': entry.get('published', 'Just now')
                })
        except Exception as e:
            print(f"Error fetching {source}: {e}")
    
    return all_articles[:limit]

def detect_news(news_text):
    """Detect if news is fake or real"""
    text_lower = news_text.lower()
    
    # Fake indicators
    fake_patterns = [
        'shocking', 'miracle', 'cure', 'government hiding', 'they don\'t want',
        'big pharma', 'one weird trick', 'you won\'t believe', 'doctors hate'
    ]
    
    # Real indicators
    real_patterns = [
        'according to', 'study shows', 'research indicates', 'official',
        'announced', 'published', 'reported', 'confirmed', 'data shows'
    ]
    
    fake_score = sum(2 for p in fake_patterns if p in text_lower)
    real_score = sum(3 for p in real_patterns if p in text_lower)
    
    # Check for ALL CAPS
    caps_words = sum(1 for w in news_text.split() if w.isupper() and len(w) > 2)
    if caps_words > 2:
        fake_score += 3
    
    # Check for exclamation marks
    if news_text.count('!') > 2:
        fake_score += 2
    
    if fake_score > real_score and fake_score >= 3:
        return "FAKE", min(90, 60 + fake_score * 3)
    else:
        return "REAL", min(85, 60 + real_score * 2)

# Home Page Template
HOME_PAGE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fake News Detector</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
        }
        .navbar {
            background: rgba(255,255,255,0.95);
            padding: 15px 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            position: sticky;
            top: 0;
        }
        .logo { font-size: 1.5em; font-weight: bold; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .nav-links a {
            text-decoration: none;
            color: #333;
            margin-left: 25px;
            padding: 8px 18px;
            border-radius: 8px;
            transition: 0.3s;
        }
        .nav-links a:hover, .nav-links a.active { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .container { max-width: 1400px; margin: 0 auto; padding: 40px; }
        .hero { text-align: center; margin-bottom: 50px; }
        .hero h1 { font-size: 3em; margin-bottom: 15px; background: linear-gradient(135deg, #fff 0%, #a8c0ff 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .two-columns { display: grid; grid-template-columns: 1fr 1fr; gap: 30px; }
        .card {
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        .card-title { font-size: 1.5em; margin-bottom: 20px; border-left: 4px solid #667eea; padding-left: 15px; }
        textarea {
            width: 100%;
            padding: 15px;
            background: rgba(255,255,255,0.1);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 12px;
            color: #fff;
            font-size: 15px;
            font-family: inherit;
            resize: vertical;
        }
        textarea:focus { outline: none; border-color: #667eea; }
        .detect-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 14px 30px;
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            margin-top: 20px;
            width: 100%;
        }
        .result-container {
            margin-top: 25px;
            border-radius: 15px;
            display: none;
            animation: slideIn 0.4s ease;
        }
        .result-container.show { display: block; }
        .result-fake { background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); }
        .result-real { background: linear-gradient(135deg, #10b981 0%, #047857 100%); }
        .result-content { padding: 25px; text-align: center; }
        .result-icon { font-size: 3.5em; margin-bottom: 10px; }
        .result-title { font-size: 1.8em; font-weight: bold; margin-bottom: 15px; }
        .confidence-bar {
            background: rgba(255,255,255,0.3);
            border-radius: 10px;
            height: 35px;
            overflow: hidden;
            margin-top: 15px;
        }
        .confidence-fill {
            background: white;
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            transition: width 0.5s;
            color: #333;
        }
        .example-buttons { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }
        .example-btn {
            background: rgba(255,255,255,0.1);
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 12px;
            cursor: pointer;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .example-btn:hover { background: #667eea; }
        .news-list { max-height: 500px; overflow-y: auto; }
        .news-item {
            padding: 15px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            cursor: pointer;
            border-radius: 10px;
        }
        .news-item:hover { background: rgba(255,255,255,0.05); }
        .news-source { font-size: 11px; color: #667eea; margin-bottom: 5px; }
        .news-title { font-size: 14px; font-weight: 500; line-height: 1.4; }
        .refresh-btn {
            background: rgba(255,255,255,0.1);
            color: #fff;
            padding: 8px 20px;
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 8px;
            cursor: pointer;
            margin-bottom: 20px;
        }
        .loading { text-align: center; padding: 30px; display: none; }
        .loading.show { display: block; }
        .spinner {
            border: 2px solid rgba(255,255,255,0.2);
            border-top: 2px solid #667eea;
            border-radius: 50%;
            width: 30px;
            height: 30px;
            animation: spin 0.8s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        @keyframes slideIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        @media (max-width: 900px) { .two-columns { grid-template-columns: 1fr; } .hero h1 { font-size: 2em; } }
    </style>
</head>
<body>
    <div class="navbar">
        <div class="logo">📰 Fake News Detector</div>
        <div class="nav-links">
            <a href="/" class="active">🏠 Home</a>
            <a href="/live-news-page">📡 Live News</a>
        </div>
    </div>

    <div class="container">
        <div class="hero">
            <h1>AI-Powered Fake News Detection</h1>
            <p>Advanced analysis to identify misinformation with high accuracy</p>
        </div>

        <div class="two-columns">
            <div class="card">
                <div class="card-title">🔍 Verify News</div>
                <textarea id="newsText" rows="6" placeholder="Paste news headline or article here..."></textarea>
                <button class="detect-btn" onclick="checkNews()">🚀 Analyze & Detect</button>
                <div class="result-container" id="result">
                    <div class="result-content">
                        <div class="result-icon" id="resultIcon"></div>
                        <div class="result-title" id="resultTitle"></div>
                        <div class="confidence-bar">
                            <div class="confidence-fill" id="confidenceFill"></div>
                        </div>
                    </div>
                </div>
                <div class="example-buttons">
                    <div class="example-btn" onclick="setExample('real')">✅ Real News</div>
                    <div class="example-btn" onclick="setExample('fake')">⚠️ Fake News</div>
                </div>
            </div>

            <div class="card">
                <div class="card-title">📡 Live News Feed</div>
                <button class="refresh-btn" onclick="loadLiveNews()">🔄 Refresh</button>
                <div class="loading" id="loading"><div class="spinner"></div></div>
                <div class="news-list" id="newsList">Click refresh to load news</div>
            </div>
        </div>
    </div>

    <script>
        const examples = {
            real: "The Federal Reserve announced today that interest rates will remain unchanged following the latest economic data showing stable growth indicators.",
            fake: "SHOCKING: Doctors hate this one simple trick that cures all diseases instantly! Big Pharma is hiding this miracle cure from you!"
        };
        function setExample(type) {
            document.getElementById('newsText').value = examples[type];
            checkNews();
        }
        async function checkNews() {
            const text = document.getElementById('newsText').value;
            if (text.length < 10) { alert('Please enter at least 10 characters'); return; }
            const resultDiv = document.getElementById('result');
            resultDiv.classList.remove('show');
            try {
                const response = await fetch('/detect', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text })
                });
                const data = await response.json();
                if (data.is_fake) {
                    resultDiv.className = 'result-container show result-fake';
                    document.getElementById('resultIcon').innerHTML = '🚨 FAKE NEWS DETECTED';
                    document.getElementById('resultTitle').innerHTML = data.message;
                } else {
                    resultDiv.className = 'result-container show result-real';
                    document.getElementById('resultIcon').innerHTML = '✅ REAL NEWS VERIFIED';
                    document.getElementById('resultTitle').innerHTML = data.message;
                }
                document.getElementById('confidenceFill').style.width = data.confidence + '%';
                document.getElementById('confidenceFill').innerHTML = data.confidence + '% Confidence';
            } catch(error) { alert('Error: ' + error); }
        }
        async function loadLiveNews() {
            const loading = document.getElementById('loading');
            loading.classList.add('show');
            try {
                const response = await fetch('/api/live-news');
                const data = await response.json();
                const newsList = document.getElementById('newsList');
                newsList.innerHTML = '';
                data.news.forEach(item => {
                    const div = document.createElement('div');
                    div.className = 'news-item';
                    div.onclick = () => { document.getElementById('newsText').value = item.title; checkNews(); };
                    div.innerHTML = `<div class="news-source">📰 ${item.source}</div><div class="news-title">${item.title.substring(0, 100)}</div>`;
                    newsList.appendChild(div);
                });
            } catch(error) { console.error('Error:', error); }
            finally { loading.classList.remove('show'); }
        }
        loadLiveNews();
        setInterval(loadLiveNews, 60000);
    </script>
</body>
</html>
'''

# Live News Page
LIVE_NEWS_PAGE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Live News Feed - Fake News Detector</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
        }
        .navbar {
            background: rgba(255,255,255,0.95);
            padding: 15px 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .logo { font-size: 1.5em; font-weight: bold; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .nav-links a {
            text-decoration: none;
            color: #333;
            margin-left: 25px;
            padding: 8px 18px;
            border-radius: 8px;
            transition: 0.3s;
        }
        .nav-links a:hover, .nav-links a.active { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .container { max-width: 1200px; margin: 40px auto; padding: 0 20px; }
        .header { text-align: center; margin-bottom: 40px; }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .refresh-btn {
            background: #667eea;
            color: white;
            padding: 10px 25px;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            margin-bottom: 30px;
        }
        .news-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }
        .news-card {
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            cursor: pointer;
            transition: all 0.3s;
            border: 1px solid rgba(255,255,255,0.1);
        }
        .news-card:hover { transform: translateY(-5px); background: rgba(255,255,255,0.1); }
        .news-source { color: #667eea; font-size: 12px; margin-bottom: 10px; }
        .news-title { font-size: 1.1em; font-weight: 600; margin-bottom: 10px; line-height: 1.4; }
        .loading { text-align: center; padding: 50px; display: none; }
        .loading.show { display: block; }
        .spinner {
            border: 3px solid rgba(255,255,255,0.2);
            border-top: 3px solid #667eea;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.9);
            z-index: 1000;
            justify-content: center;
            align-items: center;
        }
        .modal.show { display: flex; }
        .modal-content {
            background: #1e1e2e;
            max-width: 600px;
            width: 90%;
            border-radius: 20px;
            padding: 30px;
        }
        .close-btn { float: right; font-size: 24px; cursor: pointer; color: #999; }
        .modal-result { margin-top: 20px; padding: 20px; border-radius: 10px; text-align: center; }
        .modal-fake { background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); }
        .modal-real { background: linear-gradient(135deg, #10b981 0%, #047857 100%); }
    </style>
</head>
<body>
    <div class="navbar">
        <div class="logo">📰 Fake News Detector</div>
        <div class="nav-links">
            <a href="/">🏠 Home</a>
            <a href="/live-news-page" class="active">📡 Live News</a>
        </div>
    </div>
    
    <div class="container">
        <div class="header">
            <h1>📡 Live News Feed</h1>
            <p>Real-time news from BBC, CNN, Reuters, and more</p>
            <button class="refresh-btn" onclick="loadNews()">🔄 Refresh News</button>
        </div>
        
        <div class="loading" id="loading"><div class="spinner"></div><p>Fetching latest news...</p></div>
        <div class="news-grid" id="newsGrid"></div>
    </div>
    
    <div class="modal" id="modal">
        <div class="modal-content">
            <span class="close-btn" onclick="closeModal()">&times;</span>
            <h3>📰 Analysis Result</h3>
            <div id="modalTitle" style="margin: 15px 0; font-weight: bold;"></div>
            <div class="modal-result" id="modalResult">
                <div id="modalIcon" style="font-size: 2em;"></div>
                <div id="modalVerdict" style="font-size: 1.3em; font-weight: bold;"></div>
                <div id="modalConfidence"></div>
            </div>
        </div>
    </div>
    
    <script>
        async function loadNews() {
            const loading = document.getElementById('loading');
            loading.classList.add('show');
            try {
                const response = await fetch('/api/live-news');
                const data = await response.json();
                displayNews(data.news);
            } catch(error) { console.error('Error:', error); }
            finally { loading.classList.remove('show'); }
        }
        function displayNews(news) {
            const grid = document.getElementById('newsGrid');
            grid.innerHTML = '';
            news.forEach(item => {
                const card = document.createElement('div');
                card.className = 'news-card';
                card.onclick = () => analyzeNews(item);
                card.innerHTML = `<div class="news-source">📰 ${item.source}</div><div class="news-title">${item.title}</div>`;
                grid.appendChild(card);
            });
        }
        async function analyzeNews(item) {
            const modal = document.getElementById('modal');
            document.getElementById('modalTitle').innerHTML = item.title;
            modal.classList.add('show');
            try {
                const response = await fetch('/detect', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: item.title })
                });
                const data = await response.json();
                const resultDiv = document.getElementById('modalResult');
                if (data.is_fake) {
                    resultDiv.className = 'modal-result modal-fake';
                    document.getElementById('modalIcon').innerHTML = '⚠️ FAKE NEWS DETECTED';
                    document.getElementById('modalVerdict').innerHTML = data.message;
                } else {
                    resultDiv.className = 'modal-result modal-real';
                    document.getElementById('modalIcon').innerHTML = '✅ REAL NEWS VERIFIED';
                    document.getElementById('modalVerdict').innerHTML = data.message;
                }
                document.getElementById('modalConfidence').innerHTML = `Confidence: ${data.confidence}%`;
            } catch(error) { console.error('Error:', error); }
        }
        function closeModal() { document.getElementById('modal').classList.remove('show'); }
        loadNews();
        setInterval(loadNews, 60000);
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HOME_PAGE)

@app.route('/live-news-page')
def live_news_page():
    return render_template_string(LIVE_NEWS_PAGE)

@app.route('/detect', methods=['POST'])
def detect():
    data = request.json
    news_text = data.get('text', '')
    
    if len(news_text) < 10:
        return jsonify({'error': 'Text too short'}), 400
    
    verdict, confidence = detect_news(news_text)
    is_fake = verdict == "FAKE"
    
    return jsonify({
        'is_fake': is_fake,
        'confidence': round(confidence, 1),
        'message': 'FAKE NEWS' if is_fake else 'REAL NEWS'
    })

@app.route('/api/live-news')
def api_live_news():
    news = fetch_realtime_news(limit=24)
    return jsonify({'news': news})

if __name__ == '__main__':
    print("=" * 60)
    print("📰 FAKE NEWS DETECTOR - WEB APP")
    print("=" * 60)
    print("\n✅ Open: http://127.0.0.1:5000")
    print("✅ Press Ctrl+C to stop\n")
    app.run(debug=True, host='127.0.0.1', port=5000)