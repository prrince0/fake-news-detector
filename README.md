#  Fake News Detection System

##  Overview

This project is a simple **Machine Learning-based Fake News Detection System** that classifies news articles as **Fake** or **Real** using Natural Language Processing (NLP) techniques.

The system takes user input (news text) through a web interface and predicts whether the news is fake or genuine.

---

##  Features

* Detects whether a news article is **Fake** or **Real**
* Simple and user-friendly web interface
* Fast prediction using trained ML model
* Lightweight and beginner-friendly project

---

##  Technologies Used

* **Python** – Core programming language
* **Pandas** – Data handling
* **Scikit-learn** – Machine Learning
* **TF-IDF Vectorizer** – Text feature extraction
* **Logistic Regression** – Classification model
* **Flask** – Backend web framework
* **HTML/CSS** – Frontend

---

## 📂 Project Structure

```
fake-news-project/
│
├── train.py              # Model training script
├── app.py                # Flask web application
├── model.pkl             # Trained ML model
├── vectorizer.pkl        # TF-IDF vectorizer
│
├── templates/
│   └── index.html        # Frontend UI
│
└── README.md             # Project documentation
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/fake-news-project.git
cd fake-news-project
```

### 2️⃣ Install dependencies

```bash
pip install pandas scikit-learn flask
```

---

## ▶️ How to Run the Project

### Step 1: Train the model

```bash
python train.py
```

### Step 2: Run the Flask app

```bash
python app.py
```

### Step 3: Open in browser

```
http://127.0.0.1:5000
```

---

## 🧪 How It Works

1. Dataset is loaded and preprocessed
2. Text is converted into numerical features using **TF-IDF**
3. Model is trained using **Logistic Regression**
4. User inputs news text in web app
5. Model predicts:

   * **Fake News**
   * **Real News**

---

## 📊 Future Improvements

* Add accuracy and performance metrics
* Use advanced models like **Naive Bayes** or **Random Forest**
* Upgrade to Deep Learning (LSTM / BERT)
* Add real-time news API integration
* Improve UI design

---

## 🎯 Conclusion

This project demonstrates how Machine Learning and NLP can be used to solve real-world problems like fake news detection in a simple and effective way.

---

## 🙌 Author

**Your Name**
(Replace with your actual name)

---

## ⭐ If you like this project

Give it a star on GitHub ⭐
