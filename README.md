# Curo

[Live site](https://curo-kappa.vercel.app) · [Interactive demo](https://curo-kappa.vercel.app/demo/)

The public demo uses fictional examples. Try the checklist. AI chat, predictions and account features are disabled.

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

Configure `GEMINI_API_KEY` and an available `GEMINI_MODEL` for chat and test email credentials for email delivery. Keep `.env` private.

The application loads serialized scikit-learn models at startup. Only load trusted model files in an isolated environment.

## Vercel deployment

Import this repository with the Django preset. Use Python 3.12 and set a unique `SECRET_KEY` and a dedicated PostgreSQL `DATABASE_URL` in the project environment. Configure the service keys in `.env.example` separately. For a custom domain set `PUBLIC_HOST` to its hostname.

Run `python manage.py migrate` from a trusted environment with the deployment settings and database selected before serving traffic. Vercel collects static assets automatically. Use external storage for persistent uploads. Use sample data only.

Without DATABASE_URL on Vercel, only the public homepage and a sample interaction at /demo/ are available. No accounts or personal records are stored.
