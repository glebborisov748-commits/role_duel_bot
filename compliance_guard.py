"""Keep untrusted portrait input out of the image provider's instruction channel."""
import re
from generation_config import read_config

POLICY = read_config('portrait_safety.json')
_EXPLICIT_REQUESTS = tuple(re.compile(pattern,re.I) for pattern in POLICY['explicit_requests'])


def permits_request(text):
    return not any(pattern.search(text or '') for pattern in _EXPLICIT_REQUESTS)


def image_exclusions(text):
    """Accept known visual exclusions and store only their canonical descriptions."""
    names = [name.strip().casefold() for name in text.split(',') if name.strip()]
    options = POLICY['negative_options']
    if len(names) > 6 or any(name not in options for name in names):
        raise ValueError('Unknown image exclusion')
    return list(dict.fromkeys(options[name] for name in names))


def planned_choices(config, descriptions):
    """A configured field can restrict which supported descriptions are selectable."""
    result = {}
    for field, values in descriptions.items():
        rule = config.get(field)
        if not rule:
            continue
        available = tuple(value for value in rule['values'] if value in values)
        if not available:
            raise ValueError(f'No supported values for {field}')
        default = rule['default'] if rule['default'] in available else available[0]
        result[field] = {'values': available, 'default': default}
    return result


def valid_choices(plan, fields):
    """Permit only configured, supported values for recognized fields.

    Missing optional fields are filled with safe defaults and unknown keys are
    never forwarded. The planner's explicit allowed decision is checked separately.
    """
    return all(field not in plan or
               (isinstance(plan[field], str) and plan[field] in rule['values'])
               for field, rule in fields.items())
