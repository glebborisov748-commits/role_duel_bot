"""Explicit staging credentials and storage. Importing this module makes no network calls."""
import os
from pathlib import Path

def configure(environ=None):
 env=os.environ if environ is None else environ
 mode=env.get('RD_DEPLOYMENT','production')
 if mode not in ('production', 'staging', 'staging-web'):
  raise ValueError('RD_DEPLOYMENT must be production, staging or staging-web')
 if mode == 'production':
  return False
 shared_bot = mode == 'staging-web'
 host_token = env.get('BOT_TOKEN', '').strip()
 expected_bot_id = '' if shared_bot else env.get('STAGING_BOT_ID', '').strip()
 token = host_token if shared_bot else env.get('STAGING_BOT_TOKEN', '').strip()
 if expected_bot_id:
  # BotHost injects BOT_TOKEN as a read-only variable. Verify the configured test bot before polling.
  token = token or host_token
  bot_id, separator, secret = token.partition(':')
  if not expected_bot_id.isdecimal() or bot_id != expected_bot_id or not separator or not secret:
   raise ValueError('The Telegram token must match STAGING_BOT_ID')
 url=env.get('STAGING_WEBAPP_URL','').strip().rstrip('/')
 directory=Path(env.get('STAGING_DATA_DIR','data-staging')).resolve()
 if not token:raise ValueError('Set BOT_TOKEN for staging-web or STAGING_BOT_TOKEN for staging')
 if not shared_bot and not expected_bot_id and token == host_token:raise ValueError('Polling staging requires its own token')
 if shared_bot and env.get('STAGING_AI', 'mock') not in ('mock', 'live'):
  raise ValueError('STAGING_AI must be mock or live')
 if not url.startswith('https://'):raise ValueError('Staging requires a separate HTTPS STAGING_WEBAPP_URL')
 if url==env.get('WEBAPP_URL','').rstrip('/'):raise ValueError('Staging and production Mini App URLs must differ')
 if 'staging' not in directory.name.lower():raise ValueError('Staging storage directory name must include staging')
 if directory==Path(env.get('DATA_DIR','data')).resolve():raise ValueError('Staging storage must be isolated')
 env.update(BOT_TOKEN=token,WEBAPP_URL=url,DATA_DIR=str(directory))
 return True
