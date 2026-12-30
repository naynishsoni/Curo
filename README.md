# Curo

A Django prototype that combines a task tracker, Gemini chat and two machine learning demos in one interface.

## Explore the code

| Component | Implementation |
| --- | --- |
| [Chat and tasks](./chat/views.py) | Routes messages to Gemini or handles commands for adding and completing tasks. |
| [Prediction demos](./chat/views.py) | Processes numeric inputs for the diabetes and heart disease models. |
| [Accounts](./accounts) | Handles sign-in, verification and user profiles. |
| [Templates](./templates) | Renders the chat and account pages. |

**Demo use only.** The models have not been clinically validated. Use fictional data and keep personal health information out of prompts.

## Local setup

Use Python 3.12 in a virtual environment. Copy `.env.example` to `.env` and set `SECRET_KEY`, a stable Fernet key for `ENCRYPTION_KEY` and `GOOGLE_OAUTH_CLIENT_ID` before starting Django.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Configure `GEMINI_API_KEY` for chat, Twilio for phone verification and test email credentials for email delivery. Keep `.env` private.

The application loads serialized scikit-learn models at startup. Only load trusted model files in an isolated environment.
