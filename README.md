# Curo

[Live site](https://curo-kappa.vercel.app) · [Interactive demo](https://curo-kappa.vercel.app/demo/) · [Account](https://curo-kappa.vercel.app/account/)

The public demo reads fictional samples. Try the two classifiers on fictional inputs. Sign in to save daily tasks or request a routine tip. The coach uses Gemini when configured and otherwise requests the free Nemotron model through Vercel. Model labels are for software testing only.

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

The public site reads fictional tasks from Neon using a read-only role. Set `PORTFOLIO_DATABASE_URL` as a sensitive variable and leave `DATABASE_URL` unset for this mode. The sample schema is in [portfolio.sql](./portfolio.sql). Run it once in an empty database as its owner before granting the demo role read access to the portfolio schema. Without a connection the unconfigured demo uses built-in examples.

### Separate development instance

Import this repository with the Django preset. Use Python 3.12 and set a unique `SECRET_KEY` and a dedicated PostgreSQL `DATABASE_URL` in the project environment. Configure the service keys in `.env.example` separately. For a custom domain set `PUBLIC_HOST` to its hostname.

Run `python manage.py migrate` from a trusted environment with the deployment settings and database selected before serving traffic. Vercel collects static assets automatically. Use external storage for persistent uploads. Use sample data only.

### Portfolio accounts

The account page uses Neon Auth email codes for registration and sign-in. Use fictional records only. For a separate deployment, replace the origin and auth URL in `member.py` and register the origin with your own Neon Auth instance. Set a unique random `MEMBER_SIGNING_KEY` and a separate `MEMBER_DATABASE_URL` as sensitive server variables. Use a PostgreSQL role with schema usage and SELECT, INSERT, UPDATE and DELETE only on `member_area.state`. The table needs `owner_id text primary key`, `payload jsonb not null` and `updated_at timestamptz not null default now()`.
