"""Shared weather for the current fictional outdoor meeting."""
import hashlib
import time

OUTDOORS = {'street', 'park', 'forest', 'rooftop', 'beach', 'paris'}
DESCRIPTIONS = {
    'snow': 'идёт снег', 'rain': 'идёт дождь', 'storm': 'гроза с редкими молниями',
    'wind': 'порывистый ветер', 'fog': 'туман', 'clear': 'без осадков',
}


def current(user, winter, now=None):
    place = user.get('chat_location')
    if place not in OUTDOORS or user.get('journey') or user.get('illness'):
        return None
    period = int(time.time() if now is None else now) // 180
    seed = f"{user.get('_telegram_id', '')}:{place}:{period}".encode()
    choices = ('snow', 'snow', 'snow', 'wind', 'fog', 'rain', 'storm') if winter else (
        'clear', 'clear', 'wind', 'fog', 'rain', 'rain', 'storm'
    )
    return choices[int.from_bytes(hashlib.blake2s(seed, digest_size=4).digest(), 'big') % len(choices)]
