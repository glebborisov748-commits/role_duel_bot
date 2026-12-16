"""Persisted, independent model routes. Selecting a model never sends a completion."""
import re

KEY = 'ai_model_routes_v1'
DEFAULT_MODEL = 'qwen3-30b-a3b-instruct-2507'
CHAT_PROFILE = '2026-12-11-fast'
ROUTES = ('ai', 'intim')
TIER_ROUTES = ('free', 'pro', 'super_pro', 'elite')
TIER_DEFAULTS = {
    'free': 'qwen3.7-plus',
    'pro': 'deepseek-v4.1-flash',
    'super_pro': 'deepseek-v4-pro-0813',
    'elite': 'grok-4.3',
}
TIER_LABELS = {'free': 'FREE / STANDARD', 'pro': 'PRO', 'super_pro': 'SUPER PRO', 'elite': 'ELITE'}
MODEL_LABELS = {
    'grok-4.3': 'Grok 4.3', 'qwen3.7-plus': 'Qwen 3.7 Plus',
    'deepseek-v3.2': 'DeepSeek V3.2',
    'mistral-large-2512': 'Mistral Large 3',
    'deepseek-v4.1-flash': 'DeepSeek V4.1 Flash',
    'deepseek-v4-pro-0813': 'DeepSeek V4 Pro 0813',
    'gpt-4.1-mini': 'GPT-4.1 mini',
    'deepseek-v4-pro': 'DeepSeek V4 Pro',
    'gpt-4.1': 'GPT-4.1',
}


def tier_key(level):
    return level if level in TIER_ROUTES else 'free'


def tier_model(settings, level, configured=''):
    tier = tier_key(level)
    routes = settings.get(KEY) or {}
    explicit = routes.get(tier) or configured
    if explicit:
        return selected(settings, 'ai') if explicit == 'same' else explicit
    if tier == 'free':
        current = selected(settings, 'ai')
        if current != DEFAULT_MODEL:
            return current
    return TIER_DEFAULTS[tier]


def initialize(settings, legacy_hot=''):
    """Apply the requested fast chat profile once, then retain later admin choices."""
    current = settings.get(KEY)
    if isinstance(current, dict) and all(isinstance(current.get(k), str) and current[k] for k in ROUTES):
        if settings.get('ai_chat_profile') == CHAT_PROFILE:
            return False
        settings[KEY] = {**current, 'ai': DEFAULT_MODEL}
    else:
        settings[KEY] = {'ai': DEFAULT_MODEL, 'intim': legacy_hot.strip() or 'same'}
    settings['ai_chat_profile'] = CHAT_PROFILE
    return True


def selected(settings, route):
    if route not in ROUTES:
        raise ValueError('Unknown model route')
    routes = settings.get(KEY) or {}
    chat = routes.get('ai') or DEFAULT_MODEL
    scene = routes.get('intim') or 'same'
    return chat if route == 'ai' or scene == 'same' else scene


def update(settings, route, model):
    if route not in ROUTES + TIER_ROUTES or not isinstance(model, str) or not model.strip():
        raise ValueError('Invalid model selection')
    if model == 'same' and route == 'ai':
        raise ValueError('Для основного маршрута укажи модель из каталога.')
    initialize(settings)
    settings[KEY] = {**settings[KEY], route: model}


def catalog_id(entries, requested):
    """Resolve only an exact ID or canonical slug, never a fuzzy version match."""
    if not isinstance(requested, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./:+\-]{0,159}', requested):
        raise ValueError('Укажи точный ID модели из каталога.')
    matches = {e['id'] for e in entries if isinstance(e.get('id'), str)
               and e.get('available', True) is not False
               and requested in (e['id'], e.get('canonical_slug'))}
    if len(matches) != 1:
        raise ValueError('Модель недоступна, не найдена или ID неоднозначен. Открой /ai_models и выбери точный вариант.')
    return matches.pop()
