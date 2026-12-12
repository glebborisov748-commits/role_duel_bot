"""Limit decorative emoji in companion replies without changing the saved history."""
import re

EMOJI = re.compile(
    r'(?:[0-9#*]\ufe0f?\u20e3|[\U0001f1e6-\U0001f1ff]{1,2}|'
    r'[\U0001f300-\U0001faff\u2600-\u27bf]\ufe0f?[\U0001f3fb-\U0001f3ff]?'
    r'(?:\u200d[\U0001f300-\U0001faff\u2600-\u27bf]\ufe0f?[\U0001f3fb-\U0001f3ff]?)*)'
)


def limit_emoji(text, history, meeting):
    previous = [
        message.get('content', '') for message in history
        if message.get('role') == 'assistant' and not message.get('photo') and not message.get('card')
    ][-2:]
    remaining = 0 if meeting or any(EMOJI.search(content or '') for content in previous) else 1

    def choose(match):
        nonlocal remaining
        if not remaining:
            return ''
        remaining -= 1
        return match[0]

    text = EMOJI.sub(choose, text)
    return re.sub(r'[ \t]+(?=\n|$)', '', text).strip()
