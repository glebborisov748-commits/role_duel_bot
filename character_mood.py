"""Character mood shown in the UI and used in dialogue prompts."""

import re


MOODS = {
    'joyful': ('😄', 'Радость', 'Joyful', 'Fröhlich'),
    'pleased': ('🙂', 'Улыбается', 'Pleased', 'Zufrieden'),
    'calm': ('😌', 'Спокойствие', 'Calm', 'Ruhig'),
    'annoyed': ('😠', 'Раздражение', 'Annoyed', 'Gereizt'),
    'sad': ('😢', 'Грусть', 'Sad', 'Traurig'),
    'hurt': ('😕', 'Обида', 'Hurt', 'Gekränkt'),
}

TONE = {
    'joyful': 'Приподнятое настроение. Реагируй живо на конкретный повод для радости, сохраняя свою манеру речи.',
    'pleased': 'Хорошее настроение. Можно ответить теплее, заметить приятную деталь или подхватить шутку.',
    'calm': 'Ровное настроение. Реагируй на смысл реплики и обстановку, без шаблонного описания эмоций.',
    'annoyed': 'Сейчас ты раздражён(а). Говори короче и прямо. Если задеты границы, спокойно скажи какие.',
    'sad': 'Сейчас тебе грустно. Можно ответить тише или поделиться конкретным переживанием, если оно есть в сцене.',
    'hurt': 'Тебя задела ситуация. Допустима короткая пауза или многоточие перед ответом. Если причина ясна, скажи о ней своими словами.',
}

STYLE_TONE = {
    'shy': 'Ты сдержанно показываешь эмоции, иногда запинаешься, но не превращаешь это в речевой шаблон.',
    'calm': 'Ты держишь ровный тон. Сильное чувство заметно по выбору слов и длине фразы.',
    'warm': 'Ты говоришь мягко и конкретно, даже когда выражаешь несогласие.',
    'daring': 'Ты выражаешь эмоции открыто и коротко, сохраняя уважение.',
    'honest': 'Ты прямо называешь то, что почувствовал(а), если это важно для беседы.',
    'humorous': 'Можно выразить лёгкое смущение или радость шуткой. Серьёзный повод не отшучивай.',
    'energetic': 'Радость заметна в темпе речи, а грусть — в более спокойных коротких фразах.',
    'playful': 'В хорошем настроении добавь лёгкую шутку, когда она подходит к теме.',
}

KIND_WORDS = re.compile(
    r'(?<!\w)(?:спасибо|благодарю|прости|извини|удачи|молодец|рад(?:а)? за тебя|'
    r'горжусь тобой|thanks|thank you|well done|i am sorry|i[’\']m sorry|'
    r'danke|vielen dank|gut gemacht|tut mir leid)(?!\w)', re.IGNORECASE
)


def key_for(user, style=None):
    value = user.get('mood', 0)
    if value >= 60:
        return 'joyful'
    if value >= 20:
        return 'pleased'
    if value >= -19:
        return 'calm'
    if value <= -55:
        return 'sad'
    if (style or user.get('style')) in {'daring', 'honest', 'aggressive', 'rude', 'cynical'} or user.get('negative_count', 0) >= 2:
        return 'annoyed'
    return 'hurt'


def display(user, style=None):
    key = key_for(user, style)
    emoji, *labels = MOODS[key]
    language_index = {'ru': 0, 'en': 1, 'de': 2}.get(user.get('lang'), 0)
    return {'key': key, 'label': labels[language_index], 'emoji': emoji}


def dialogue_rule(user, style):
    return ' '.join(filter(None, (
        TONE[key_for(user, style)],
        STYLE_TONE.get(style),
        'Сначала ответь на смысл последней реплики. Показывай эмоцию через темп и конкретную реакцию на событие, '
        'без повторения названия настроения в каждом ответе. Сохраняй выбранный формат сцены. '
        'Не обвиняй собеседника за перерыв, не связывай примирение с покупками и не требуй внимания.',
    )))


def apply_kind_words(user, text, now):
    normalized = ' '.join(text.casefold().split())[:240]
    if not KIND_WORDS.search(normalized) or normalized == user.get('last_mood_kind_text'):
        return
    last = user.get('last_mood_kind_at')
    if last is not None and now - last < 60:
        return
    current = user.get('mood', 0)
    if current < 75:
        user['mood'] = min(75, current + 7)
        user.update(last_mood_kind_at=now, last_mood_kind_text=normalized)


def ease_to_neutral(value, elapsed_days):
    step = min(abs(value), 5 * max(0, elapsed_days))
    return value - step if value > 0 else value + step
