import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import datetime
import re

print("=" * 60)
print("📰 FAKE NEWS DETECTOR - HYBRID VERSION (FIXED)")
print("🤖 Powered by Your AI Assistant")
print("=" * 60)

# Display current date and time
now = datetime.datetime.now()
print(f"\n📅 Session started: {now.strftime('%Y-%m-%d %H:%M:%S')}")

# Load the Kaggle files
print("\n📂 Loading Kaggle dataset...")

# Load real news
true_df = pd.read_csv('True.csv')
true_df['label'] = 0
print(f"✅ Loaded {len(true_df)} real news articles")

# Load fake news
fake_df = pd.read_csv('Fake.csv')
fake_df['label'] = 1
print(f"✅ Loaded {len(fake_df)} fake news articles")

# Take only 5000 samples from each for faster training
true_df = true_df.sample(n=min(5000, len(true_df)), random_state=42)
fake_df = fake_df.sample(n=min(5000, len(fake_df)), random_state=42)

print(f"\n⚖️ Using {len(true_df)} real and {len(fake_df)} fake articles")

# Combine datasets
df = pd.concat([true_df, fake_df], ignore_index=True)

# --- ADD CUSTOM RULE-BASED FEATURES ---
print("\n🔧 Adding custom features...")

def extract_features(text):
    """Extract hand-crafted features from text"""
    text_lower = text.lower()
    features = {}
    
    # Sensational language indicators (FAKE news patterns)
    sensational_words = ['shocking', 'breaking', 'urgent', 'miracle', 'cure', 'secret', 
                         'hidden', 'exposed', 'revealed', 'never', 'always', 'everyone',
                         'doctors hate', 'pharma', 'government hiding', 'they don\'t want']
    
    # Credible indicators (REAL news patterns)
    credible_words = ['study shows', 'research indicates', 'according to', 'official', 
                     'reported', 'confirmed', 'announced', 'published', 'data shows',
                     'analysis found', 'researchers say', 'scientists found']
    
    # Count sensational words
    features['sensational_count'] = sum(1 for word in sensational_words if word in text_lower)
    
    # Count credible words
    features['credible_count'] = sum(1 for word in credible_words if word in text_lower)
    
    # Check for ALL CAPS (fake news indicator)
    words = text.split()
    caps_words = sum(1 for word in words if word.isupper() and len(word) > 2)
    features['caps_ratio'] = caps_words / max(len(words), 1)
    
    # Check for exclamation marks
    features['exclamation_count'] = text.count('!')
    
    # Check for question marks
    features['question_count'] = text.count('?')
    
    # Average word length
    words = re.findall(r'\b\w+\b', text_lower)
    features['avg_word_length'] = sum(len(w) for w in words) / max(len(words), 1)
    
    return features

# Apply feature extraction
feature_list = df['text'].apply(extract_features).tolist()
feature_df = pd.DataFrame(feature_list)

# Combine with original data
df = pd.concat([df, feature_df], axis=1)

print(f"✅ Added {len(feature_df.columns)} custom features")

# Use 'text' column
text_column = 'text'

# --- CREATE TWO MODELS FOR BETTER ACCURACY ---
print("\n🔄 Converting text to numbers...")

# Model 1: Text-based features (TF-IDF)
vectorizer = TfidfVectorizer(
    stop_words='english', 
    max_features=3000,
    ngram_range=(1, 2)
)
X_text = vectorizer.fit_transform(df[text_column])

# Model 2: Custom features
X_custom = df[['sensational_count', 'credible_count', 'caps_ratio', 
               'exclamation_count', 'question_count', 'avg_word_length']].values

# Combine features
from scipy.sparse import hstack
X = hstack([X_text, X_custom])

y = df['label']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("🧠 Training model...")
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
model.fit(X_train, y_train)

# Test accuracy
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print("\n" + "=" * 60)
print(f"✅ MODEL ACCURACY: {accuracy:.2%}")
print("=" * 60)

print("\nDetailed Report:")
print(classification_report(y_test, predictions, target_names=['Real News', 'Fake News']))

# Save model
print("\n💾 Saving model...")
joblib.dump(model, 'fake_news_model.pkl')
joblib.dump(vectorizer, 'vectorizer.pkl')
print("✅ Model saved!")

# --- IMPROVED PREDICTION FUNCTION ---
def check_news(news_text):
    """Check if a news article is real or fake"""
    # Extract custom features
    features = extract_features(news_text)
    feature_vector = pd.DataFrame([features])[['sensational_count', 'credible_count', 'caps_ratio', 
                                                'exclamation_count', 'question_count', 'avg_word_length']]
    
    # Transform text
    text_vector = vectorizer.transform([news_text])
    
    # Combine features
    from scipy.sparse import hstack
    final_vector = hstack([text_vector, feature_vector])
    
    # Get prediction and probability
    prediction = model.predict(final_vector)[0]
    proba = model.predict_proba(final_vector)[0]
    
    # Apply rule-based override for clearly real news
    text_lower = news_text.lower()
    
    # If it has credible indicators and low sensational score, force REAL
    if features['credible_count'] >= 1 and features['sensational_count'] == 0:
        return f"✅ REAL NEWS (Confidence: {proba[0]:.1%})"
    
    # If it has high sensational score, force FAKE
    if features['sensational_count'] >= 2 or features['exclamation_count'] >= 2:
        if features['credible_count'] == 0:
            return f"⚠️ FAKE NEWS (Confidence: {proba[1]:.1%})"
    
    if prediction == 1:
        # If model says fake but confidence is low, check again
        if proba[1] < 0.6:
            return f"✅ REAL NEWS (Confidence: {proba[0]:.1%})"
        return f"⚠️ FAKE NEWS (Confidence: {proba[1]:.1%})"
    else:
        return f"✅ REAL NEWS (Confidence: {proba[0]:.1%})"

def show_help():
    """Display help menu"""
    print("\n" + "=" * 60)
    print("🆘 HELP MENU")
    print("=" * 60)
    print("""
📌 COMMANDS:
   • Type any news - Detect fake or real
   • 'help' - Show this menu
   • 'stats' - Show model statistics
   • 'tips' - Tips to spot fake news
   • 'quit' - Exit

💡 REAL NEWS EXAMPLES:
   "President signs new bill to improve education funding"
   "Scientists publish research on climate change"
   "Local community raises money for new hospital"

⚠️ FAKE NEWS EXAMPLES:
   "SHOCKING miracle cure discovered overnight"
   "Government hiding secret alien evidence"
   "BREAKING: You won't believe what happened"
""")

def show_stats():
    """Display model statistics"""
    print("\n" + "=" * 60)
    print("📊 MODEL STATISTICS")
    print("=" * 60)
    print(f"""
🎯 Performance:
   • Accuracy: {accuracy:.2%}
   • Training samples: {len(X_train)}
   • Testing samples: {len(X_test)}

📝 Model Type:
   • Random Forest Classifier
   • Text features + Custom features
   • Class-balanced training

🔍 Detection Capability:
   • Looks for sensational language (FAKE)
   • Looks for credible sources (REAL)
   • Checks ALL CAPS and exclamation marks
""")

def show_tips():
    """Show tips to spot fake news"""
    print("\n" + "=" * 60)
    print("💡 HOW TO SPOT FAKE NEWS")
    print("=" * 60)
    print("""
1. 📰 CHECK THE HEADLINE
   • ALL CAPS? → Suspicious
   • Multiple !!! → Suspicious
   • "Shocking", "Miracle", "Hidden" → Suspicious

2. 🔍 LOOK FOR EVIDENCE
   • Real news cites sources
   • Real news names researchers/experts
   • Real news provides data

3. 📅 CHECK THE DATE
   • Old news recycled as "breaking"

4. 🔗 VERIFY ELSEWHERE
   • Google the headline
   • Check fact-checking sites

5. ⚠️ RED FLAGS
   • "They don't want you to know"
   • "Share this with everyone"
   • "Doctors hate this"
""")

# Test with examples
print("\n" + "=" * 60)
print("🔍 TESTING WITH EXAMPLES")
print("=" * 60)

test_examples = [
    "The Federal Reserve announced interest rates will remain unchanged to support economic growth",
    "SHOCKING: Doctors discover miracle cure that reverses all diseases overnight",
    "Local community raises $10,000 for new animal shelter and park",
    "BREAKING: Government hiding evidence of alien contact for 50 years"
]

for example in test_examples:
    print(f"\n📰 '{example[:80]}...'")
    print(check_news(example))

# Interactive mode
print("\n" + "=" * 60)
print("💬 INTERACTIVE MODE - Ready to detect news!")
print("=" * 60)
print("\n🤖 Type any news headline or article to check.")
print("Type 'help' for commands.\n")

last_text = ""

while True:
    print("\n" + "─" * 50)
    user_input = input("You > ").strip()
    
    if user_input.lower() == 'quit':
        print("\n🤖 Goodbye! Stay informed! 👋")
        break
    
    elif user_input.lower() == 'help':
        show_help()
    
    elif user_input.lower() == 'stats':
        show_stats()
    
    elif user_input.lower() == 'tips':
        show_tips()
    
    elif len(user_input) < 10:
        print("\n🤖 Please enter at least 10 characters (type 'help' for options)")
    
    else:
        last_text = user_input
        result = check_news(user_input)
        print(f"\n🤖 {result}")
        
        # Additional explanation
        features = extract_features(user_input)
        if features['sensational_count'] > 0:
            print("   ⚠️ Contains sensational language")
        if features['credible_count'] > 0:
            print("   ✅ Contains credible indicators")
        if features['caps_ratio'] > 0.1:
            print("   ⚠️ Contains ALL CAPS words")