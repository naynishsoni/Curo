# 🩺 Curo – Your Personal AI Health Companion

Curo is an intelligent, AI-powered health assistant built with Django, Gemini API, and integrated machine learning models. It offers real-time health guidance, disease risk prediction, mental wellness support, and a personalized to-do system — all within a friendly chatbot interface.

---

## 🚀 Features

- 🧠 **AI-Powered Health Chat** – Get quick, supportive health advice with natural responses.
- 🩺 **Symptom Analyzer** – Describe your symptoms and receive AI-generated guidance.
- ❤️ **Disease Predictor** – Predict the risk of diabetes or heart disease using trained ML models.
- 🌱 **Mental Health Support** – Receive supportive messages and well-being suggestions like journaling or meditation.
- ✅ **Smart To-Do Tracker** – Add tasks manually or let Curo suggest wellness goals based on your mental state.
- 📊 **Personalized Health Report** – Generate detailed health reports based on your profile and lifestyle.

---

## 🛠️ Tech Stack

- **Backend:** Django, Python  
- **Frontend:** HTML, JS (Django templates)  
- **AI Integration:** Google Gemini API (Generative AI)  
- **Machine Learning Models:** Diabetes & Heart Disease (Pickle serialized)  
- **Database:** Django ORM (default: SQLite / configurable)  

---

## Local development

Use Python 3.12 in a virtual environment. Copy `.env.example` to `.env`, set a unique SECRET_KEY and configure test email credentials. Keep the file private.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Use fictional records only. No live user database, private uploads or service credentials are included.

Configure GOOGLE_OAUTH_CLIENT_ID before startup. Provide a Gemini API key for chat, a stable Fernet key for ENCRYPTION_KEY and Twilio settings for phone verification. The included serialized model files are loaded by the application. Only use trusted model files in an isolated environment.

This student prototype is for demonstration only. Its predictions have not been clinically validated and must not be used for diagnosis or treatment.
