"""Chief-owned staff roles, bounded section maintenance, and permission checks."""
import time

ROLES = ('tester', 'developer', 'moderator', 'support')
SECTIONS = ('work', 'games', 'wardrobe', 'shop', 'spin')
PERMISSIONS = {
    'tester': {'preview', 'reports', 'pools', 'dev_chat'},
    'developer': {'preview', 'reports', 'pools', 'test_grants', 'dev_chat'},
    'moderator': {'moderation', 'reports'},
    'support': {'support'},
}


def role(settings, uid, chief):
    return 'chief' if int(uid) == chief else settings.get('staff_roles', {}).get(str(uid), {}).get('role')


def staging_member(settings, uid, chief, *, allow_tester=False):
    entry = settings.get('staff_roles', {}).get(str(uid), {})
    allowed_roles = ('tester', 'developer', 'moderator') if allow_tester else ('developer', 'moderator')
    return uid == chief or (entry.get('role') in allowed_roles and entry.get('assigned_by') == chief)


def can(settings, uid, chief, permission):
    value = role(settings, uid, chief)
    return value == 'chief' or permission in PERMISSIONS.get(value, set())


def assign(settings, actor, chief, target, value):
    if actor != chief:
        raise PermissionError('Только главный администратор назначает роли')
    if type(target) is not int or not 0 < target < 10**14 or target == chief:
        raise ValueError('Укажи Telegram ID участника. Роль главного админа неизменяема')
    if value not in ROLES + ('none',):
        raise ValueError('Неизвестная роль')
    roles = settings.setdefault('staff_roles', {})
    if value == 'none':
        roles[str(target)] = dict(role=None, assigned_by=chief, assigned_at=time.time())
    else:
        roles[str(target)] = dict(role=value, assigned_by=chief, assigned_at=time.time())
    audit(settings, actor, 'role', str(target) + ':' + value)


def audit(settings, actor, kind, detail):
    history = settings.setdefault('staff_audit', [])
    history.append(dict(actor=int(actor), kind=kind, detail=detail, at=time.time()))
    del history[:-100]


def configure(settings, actor, chief, mode, sections, reason=''):
    if actor != chief:
        raise PermissionError('Только главный администратор меняет техработы')
    if mode not in ('off', 'partial', 'full') or not isinstance(sections, list) or any(s not in SECTIONS for s in sections):
        raise ValueError('Неверные параметры техработ')
    if not isinstance(reason, str) or len(reason) > 500:
        raise ValueError('Описание должно быть короче 500 символов')
    if mode == 'partial' and not sections:
        raise ValueError('Выбери хотя бы один раздел')
    settings['maintenance_mode'] = mode == 'full'
    settings['maintenance_sections'] = sorted(set(sections)) if mode == 'partial' else []
    settings['maintenance_reason'] = reason.strip()
    audit(settings, actor, 'maintenance', mode + ':' + ','.join(settings['maintenance_sections']))


def service(settings, full=False):
    sections = [key for key in settings.get('maintenance_sections', []) if key in SECTIONS]
    return dict(mode='full' if full else 'partial' if sections else 'off', sections=sections,
                reason=settings.get('maintenance_reason', ''))


def section_open(settings, uid, chief, section):
    return section not in settings.get('maintenance_sections', []) or can(settings, uid, chief, 'preview')


def snapshot(settings, uid, chief):
    value = role(settings, uid, chief)
    assigned_at = settings.get('staff_roles', {}).get(str(uid), {}).get('assigned_at') if value else None
    return dict(role=value, assigned_at=assigned_at, permissions=['manage', 'preview', 'support', 'moderation', 'reports', 'pools', 'test_grants', 'dev_chat'] if value == 'chief' else sorted(PERMISSIONS.get(value, set())))
