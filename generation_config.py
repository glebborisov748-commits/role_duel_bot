"""Configuration shipped with the bot and loaded at startup."""
import json
from pathlib import Path

CONFIG_DIR = Path(__file__).with_name('config')


def read_config(name):
    with (CONFIG_DIR / name).open(encoding='utf-8') as config:
        return json.load(config)


MODELS = read_config('generation_models.json')
if MODELS['text']['provider'] != 'provod' or MODELS['image']['provider'] != 'problembo':
    raise ValueError('Unsupported generation provider')
