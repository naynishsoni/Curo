"""Passwordless membership for the public student project."""
import json
import os
from datetime import date
import psycopg
import requests
from django.core import signing
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

APP = 'curo'
AUTH = 'https://ep-misty-silence-bsaeel83.neonauth.c-7.ap-southeast-1.aws.neon.tech/curo/auth'
ORIGIN = 'https://curo-kappa.vercel.app'
COOKIE = '__Host-member'
KEY = os.getenv('MEMBER_SIGNING_KEY')
TASKS = ['Take a screen break', 'Plan tomorrow’s tasks', 'Update your journal']
SAMPLES = {
    'diabetes': [[2,110,70,22,80,24,0.3,30], [6,185,82,34,160,36,0.7,56]],
    'heart': [[42,0,1,120,210,0,1,170,0,0,2,0,2], [61,1,0,150,285,1,0,110,1,2.5,0,2,3]],
}


@never_cache
@ensure_csrf_cookie
def page(request):
    return render(request, 'member.html')


def error(message, status=400):
    return JsonResponse({'error': message}, status=status)


def update(data):
    done = data.get('done')
    if not isinstance(done, list) or not all(type(i) is int and 0 <= i < len(TASKS) for i in done):
        raise ValueError
    return {'done': sorted(set(done)), 'day': date.today().isoformat()}


def member_data(uid, action, data):
    with psycopg.connect(os.environ['MEMBER_DATABASE_URL'], connect_timeout=8, prepare_threshold=None) as conn:
        if action == 'save':
            payload = update(data)
            conn.execute('INSERT INTO member_area.state(owner_id,payload) VALUES (%s,%s::jsonb) '
                         'ON CONFLICT(owner_id) DO UPDATE SET payload=excluded.payload, updated_at=now()',
                         (uid, json.dumps(payload)))
        elif action == 'clear':
            conn.execute('DELETE FROM member_area.state WHERE owner_id=%s', (uid,))
        row = conn.execute('SELECT payload FROM member_area.state WHERE owner_id=%s', (uid,)).fetchone()
    return JsonResponse({'signedIn': True, 'state': row[0] if row else {}})


def infer(data):
    from chat.views import DIABETES_MODEL, HEART_MODEL
    kind = data.get('model')
    if kind not in SAMPLES or data.get('sample') not in (0, 1):
        return error('Choose a sample.')
    values = SAMPLES[kind][data['sample']]
    model = DIABETES_MODEL if kind == 'diabetes' else HEART_MODEL
    result = int(model.predict([values])[0])
    return JsonResponse({'label': result, 'features': len(values), 'model': type(model).__name__})


def coach(data):
    prompts = ['Suggest a two-minute screen break.', 'Help me plan three tasks for tomorrow.',
               'Give me a short journaling prompt.']
    i = data.get('topic')
    if type(i) is not int or not 0 <= i < len(prompts):
        return error('Choose a question.')
    if os.getenv('GEMINI_API_KEY') and os.getenv('GEMINI_MODEL'):
        from chat.views import _generate_ai_content
        return JsonResponse({'answer': _generate_ai_content(prompts[i]), 'provider': 'Gemini'})
    token = os.getenv('VERCEL_OIDC_TOKEN')
    if not token:
        return error('AI service is unavailable. Try again later.', 503)
    res = requests.post('https://ai-gateway.vercel.sh/v1/chat/completions',
        headers={'Authorization': 'Bearer ' + token}, timeout=25,
        json={'model': 'nvidia/nemotron-3.5-lightning-free', 'max_tokens': 600,
              'messages': [{'role': 'user', 'content': prompts[i] + ' Answer in under 60 words. Avoid medical advice.'}]})
    if res.ok:
        answer = res.json()['choices'][0]['message']['content']
        if answer:
            return JsonResponse({'answer': answer, 'provider': 'Nemotron · Vercel AI Gateway'})
    return error('AI service is unavailable. Try again later.', 503)


@never_cache
@require_POST
def api(request):
    if request.content_type != 'application/json' or len(request.body) > 3000:
        return error('Invalid request.')
    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            raise ValueError
        action = data.get('action')
        if action == 'predict':
            return infer(data)
        if not KEY:
            return error('Account service unavailable.', 503)
        if action == 'logout':
            response = JsonResponse({'signedIn': False})
            response.delete_cookie(COOKIE, samesite='Lax')
            return response
        if action in ['send', 'verify']:
            email = str(data.get('email', '')).strip().lower()
            validate_email(email)
            sending = action == 'send'
            otp = str(data.get('otp', ''))
            if not sending and (not otp.isdigit() or len(otp) != 6):
                return error('Enter the six-digit code.')
            route = '/email-otp/send-verification-otp' if sending else '/sign-in/email-otp'
            remote = requests.post(AUTH + route, timeout=16, headers={'Origin': ORIGIN},
                json={'email': email, **({'type': 'sign-in'} if sending else {'otp': otp})})
            if not remote.ok:
                return error('Please wait before retrying.' if remote.status_code == 429 else
                             ('Could not send a code.' if sending else 'Invalid or expired code.'))
            if sending:
                return JsonResponse({'sent': True})
            account = remote.json()['user']
            if not account.get('emailVerified') or account['email'].lower() != email:
                return error('Email could not be verified.', 403)
            uid = str(account['id'])
            response = member_data(uid, 'load', {})
            response.set_cookie(COOKIE, signing.dumps(uid, key=KEY, salt=APP), max_age=86400,
                                secure=True, httponly=True, samesite='Lax')
            return response
        try:
            uid = signing.loads(request.COOKIES.get(COOKIE, ''), key=KEY, salt=APP, max_age=86400)
        except signing.BadSignature:
            return JsonResponse({'signedIn': False}, status=200 if action == 'load' else 401)
        if action == 'coach':
            return coach(data)
        if action not in ['load', 'save', 'clear']:
            raise ValueError
        return member_data(uid, action, data)
    except (ValueError, TypeError, ValidationError):
        return error('Please check your details.')
    except (psycopg.Error, requests.RequestException, KeyError, IndexError):
        return error('Service temporarily unavailable. Please try again.', 503)
