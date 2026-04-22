import pandas as pd

# Create sample news articles (10 real, 10 fake)
data = {
    'text': [
        # Real news (label 0)
        "President signs new law to improve healthcare access for millions",
        "Stock market reaches record high as economy shows strong growth",
        "Scientists confirm that regular exercise reduces heart disease risk",
        "Local school raises $50000 for new playground equipment",
        "City council approves new budget for road repairs this summer",
        "New study shows eating vegetables lowers blood pressure naturally",
        "Firefighters rescue family from burning building last night",
        "University announces new scholarship program for low income students",
        "Weather forecast predicts sunny skies for weekend festival",
        "Company creates 200 new jobs at local manufacturing plant",
        
        # Fake news (label 1)
        "SHOCKING: Government hiding cure for cancer to profit from drugs",
        "BREAKING: Alien invasion confirmed by former NASA scientist",
        "Miracle pill makes you lose 50 pounds in 3 days without dieting",
        "URGENT: World to end next week predicts ancient prophecy",
        "Secret society of lizards controls all world governments",
        "Celebrity dies of vaccine complications official report hidden",
        "Drink this juice to reverse aging and live to 200 years",
        "Bill Gates plans to microchip all humans by 2025",
        "Earth flat says shocking new evidence from independent researchers",
        "Democrats planning to cancel elections starting next month"
    ],
    'label': [0, 0, 0, 0, 0, 0, 0, 0, 0, 0,  # Real news
              1, 1, 1, 1, 1, 1, 1, 1, 1, 1]   # Fake news
}

df = pd.DataFrame(data)
df.to_csv('news_data.csv', index=False)
print("✅ Created news_data.csv with 20 articles (10 real, 10 fake)")
print("\n📰 Sample real news:", df[df['label']==0]['text'].iloc[0][:50] + "...")
print("📰 Sample fake news:", df[df['label']==1]['text'].iloc[0][:50] + "...")