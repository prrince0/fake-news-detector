import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

print("=" * 50)
print("📰 FAKE NEWS DETECTOR")
print("=" * 50)

# Load the data
print("\n📂 Loading data...")
df = pd.read_csv('news_data.csv')

print(f"✅ Loaded {len(df)} news articles")
print(f"   Real news: {(df['label']==0).sum()}")
print(f"   Fake news: {(df['label']==1).sum()}")

# Convert text to numbers
print("\n🔄 Converting text to numbers...")
vectorizer = TfidfVectorizer(stop_words='english', max_features=100)
X = vectorizer.fit_transform(df['text'])
y = df['label']

# Split into training and testing
print("✂️  Splitting into training and testing sets...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# Train the model
print("🧠 Training the model...")
model = LogisticRegression()
model.fit(X_train, y_train)

# Test the model
print("📊 Testing the model...")
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print(f"\n{'='*50}")
print(f"✅ MODEL ACCURACY: {accuracy:.1%}")
print(f"{'='*50}")

print("\nDetailed Performance Report:")
print(classification_report(y_test, predictions, target_names=['Real News', 'Fake News']))

# Function to check any news
def check_news(news_text):
    """Check if a news article is real or fake"""
    news_vector = vectorizer.transform([news_text])
    prediction = model.predict(news_vector)[0]
    confidence = model.predict_proba(news_vector)[0]
    
    if prediction == 1:
        return f"⚠️  FAKE NEWS detected (Confidence: {confidence[1]:.1%})"
    else:
        return f"✅ REAL NEWS (Confidence: {confidence[0]:.1%})"

# Test the detector with sample articles
print(f"\n{'='*50}")
print("🔍 TEST THE DETECTOR")
print(f"{'='*50}")

test_articles = [
    "Scientists discover that drinking coffee prevents all diseases",
    "Mayor announces new park opening downtown next spring",
    "BREAKING: Vampires found living in New York sewers says witness"
]

for article in test_articles:
    print(f"\n📰 Article: {article}")
    print(check_news(article))

# Interactive mode
print(f"\n{'='*50}")
print("💬 INTERACTIVE MODE")
print(f"{'='*50}")

while True:
    print("\nEnter a news headline to check (or type 'quit' to exit):")
    user_input = input("> ")
    
    if user_input.lower() == 'quit':
        print("Goodbye! 👋")
        break
    
    if len(user_input) < 10:
        print("⚠️  Please enter a longer news headline (at least 10 characters)")
        continue
    
    print(check_news(user_input))