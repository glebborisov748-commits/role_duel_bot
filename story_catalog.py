"""Load, validate and edit the scene catalog. Account state stores played chapters."""
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import tempfile

PATH = Path(__file__).with_name('config') / 'scenes.json'
PRIVACY = {'public', 'semi_private', 'private'}
TIERS = {'standard', 'pro', 'super_pro', 'elite'}
INITIATORS = {'character', 'user'}
SETTINGS = {'purchase', 'subscription_limits', 'winter_reward', 'intro', 'initiative', 'privacy'}
KEY = re.compile(r'[a-z][a-z0-9_]{0,47}')


def require(condition, field):
    if not condition:
        raise ValueError('Проверь поле ' + field)


def text_field(item, key):
    require(isinstance(item, dict) and isinstance(item.get(key), str)
            and 0 < len(item[key].strip()) <= 12000, key)


def integer(item, key, low, high):
    value = item.get(key)
    require(type(value) is int and low <= value <= high, key)


def limits(value):
    require(isinstance(value, dict) and not (value.keys() - TIERS), 'subscription_limits')
    for tier in value:
        integer(value, tier, 0, 100)


def validate(data):
    require(isinstance(data, dict), 'JSON')
    for name in ('scenes', 'locations', *SETTINGS):
        require(isinstance(data.get(name, {}), dict), name)
    for name, keys in (('initiative', INITIATORS), ('intro', INITIATORS), ('privacy', PRIVACY)):
        mapping = data.get(name, {})
        require(not (mapping.keys() - keys), name)
        for key in mapping:
            text_field(mapping, key)
    if 'finish_label' in data:
        text_field(data, 'finish_label')
    purchase = data.get('purchase', {})
    if purchase:
        integer(purchase, 'stars', 1, 10000)
        integer(purchase, 'rub', 10, 10000)
    winter = data.get('winter_reward', {})
    if winter:
        integer(winter, 'day', 1, 20)
        integer(winter, 'credits', 1, 100)
    limits(data.get('subscription_limits', {}))
    locations = data.get('locations', {})
    for section in ('locations', 'scenes'):
        for key, item in data.get(section, {}).items():
            require(KEY.fullmatch(key), key)
            for field in ('title', 'description'):
                text_field(item, field)
            integer(item, 'min_level', 1, 10)
            tiers = item.get('tiers', [])
            require(isinstance(tiers, list) and all(isinstance(t,str) and t in TIERS for t in tiers), 'tiers')
            if section == 'locations':
                require(isinstance(item.get('privacy'),str) and item['privacy'] in PRIVACY, 'privacy')
                continue
            require(item.get('id') == key, 'id')
            places = item.get('locations')
            require(isinstance(places,list) and places and all(isinstance(p,str) and p in locations for p in places), 'locations')
            initiators = item.get('initiators')
            require(isinstance(initiators,list) and initiators and
                    all(isinstance(lead,str) and lead in INITIATORS for lead in initiators), 'initiators')
            for name in ('opening', 'ending'):
                text_field(item, name)
            if 'art' in item:
                require(isinstance(item['art'],str) and KEY.fullmatch(item['art']), 'art')
            choices = item.get('choices')
            require(isinstance(choices,list) and 1 <= len(choices) <= 12, 'choices')
            for choice in choices:
                for field in ('label', 'text'):
                    text_field(choice, field)
            require(type(item.get('winter_enabled')) is bool, 'winter_enabled')
            limits(item.get('subscription_limits'))
            cost, reward = item.get('cost'), item.get('reward')
            require(isinstance(cost,dict) and isinstance(reward,dict), 'cost / reward')
            for action in ('start','continue'):
                integer(cost, action, 0, 100)
            integer(reward, 'bucks', 0, 10000)
    return data


def load(*, strict=False):
    try:
        return validate(json.loads(PATH.read_text(encoding='utf-8').strip() or '{}'))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        if strict:
            raise
        logging.warning('scenes.json: %s', exc)
        return {}


def edit(command, args):
    data = load(strict=True)
    if command == 'scenes_list':
        rows = [section+'\n'+'\n'.join(f"{k} · {v['title']}" for k,v in records.items())
                for section in ('scenes','locations') if (records:=data.get(section))]
        return '\n\n'.join(rows) or 'Пока нет сцен'
    parts = args.split(maxsplit=2)
    require(len(parts)>=2 and parts[0] in ('scenes','locations','settings'), 'раздел и ключ')
    section,key = parts[:2]
    if section == 'settings':
        require(command=='scene_set' and len(parts)==3 and key in SETTINGS|{'finish_label'}, 'настройка')
        data[key] = json.loads(parts[2])
    else:
        records = data.setdefault(section,{})
        if command == 'scene_del':
            require(len(parts)==2 and key in records, 'ключ')
            if section=='locations':
                require(not any(key in scene['locations'] for scene in data.get('scenes',{}).values()),
                        'сначала убери место из сцен')
            del records[key]
        else:
            require(command in ('scene_add','scene_set') and len(parts)==3, 'JSON')
            require((key in records)==(command=='scene_set'), 'ключ')
            patch = json.loads(parts[2])
            require(isinstance(patch,dict),'объект')
            records[key]={**records.get(key,{}), **patch}
            if section=='scenes':
                records[key].setdefault('id',key)
    validate(data)
    PATH.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=PATH.parent,delete=False) as out:
        temp = Path(out.name)
        try:
            json.dump(data,out,ensure_ascii=False,indent=2)
            out.write('\n')
            out.close()
            os.replace(temp,PATH)
        finally:
            temp.unlink(missing_ok=True)
    return 'Сохранено в config/scenes.json · '+key


def unlocked(item, level, tier):
    return level>=item.get('min_level',1) and (not item.get('tiers') or tier in item['tiers'])


def catalog(data, level, tier):
    def cards(section, fields):
        return [dict(key=k,locked=not unlocked(v,level,tier),**{name:v[name] for name in fields if name in v})
                for k,v in data.get(section,{}).items()]
    return dict(types=cards('scenes',('id','title','description','min_level','tiers','art','locations','initiators',
                                    'cost','reward','winter_enabled','subscription_limits')),
                locations=cards('locations',('title','description','min_level','tiers','privacy')),
                privacy=data.get('privacy',{}),initiative=data.get('initiative',{}))


def fingerprint(story):
    # Protect an in-flight choice against a concurrent edit or reorder in the catalog.
    data = json.dumps(story,sort_keys=True,ensure_ascii=False).encode()
    return hashlib.sha256(data).hexdigest()[:20]


def next_part(data, last, body, level, tier, context):
    continuing = body.get('continue') is True
    source = last if continuing else body
    require(isinstance(source,dict),'сцена')
    key, loc, lead = (source.get(f) for f in ('type','location','dominant'))
    require(all(isinstance(x,str) for x in (key,loc,lead)), 'выбор')
    story = data.get('scenes',{}).get(key)
    place = data.get('locations',{}).get(loc)
    require(story and place and loc in story['locations'] and lead in story['initiators'], 'сцена и место')
    require(all(unlocked(item,level,tier) for item in (story,place)), 'уровень или подписка')
    note = body.get('note','')
    require(isinstance(note,str) and len(note)<=3000, 'текст до 3000 знаков')
    version = fingerprint(story)
    finish = data.get('finish_label','Завершить сцену')
    if continuing:
        require(last.get('version') in (None,version), 'сцена изменилась, начни её заново')
        index=body.get('choice')
        require(type(index) is int and 0<=index<len(last['options']), 'вариант')
        if last['part']==1:
            require(index<len(story['choices']) and last['options'][index]==story['choices'][index]['label'], 'вариант')
            text=story['choices'][index]['text']
            options=[finish]
        else:
            text=story['ending']
            options=[]
        entries=last['entries']+[dict(choice=last['options'][index],note=note.strip(),text=text)]
    else:
        intro=data.get('intro',{}).get(lead,'').replace('{action}',place['description'])
        entries=[dict(choice=data.get('initiative',{}).get(lead,lead),note=note.strip(),
                      text='\n\n'.join(filter(None,(intro,story['opening']))))]
        options=[c['label'] for c in story['choices']]
    deadline=context['meeting_until'] if loc==context['location'] else None
    return dict(type=key,location=loc,privacy=place['privacy'],level=level,scene='live',
                meeting_until=deadline,dominant=lead,entries=entries,options=options,part=len(entries),
                version=version, footer='🎬 '+story['title']+' / 📍 '+place['title'])


def scene_price(data=None):
    data = load() if data is None else data
    return data.get('purchase',{}) if data.get('scenes') else {}


def calendar_reward(day, data=None):
    data = load() if data is None else data
    reward = data.get('winter_reward',{})
    if day == reward.get('day') and any(s['winter_enabled'] for s in data.get('scenes',{}).values()):
        return (('story_winter_credits', reward['credits']),)
    return ()


def funds(user, data, tier, day, scene_id=None, legacy_spent=0):
    usage = user.get('story_subscription_usage',{})
    if usage.get('day') != day:
        usage = {'day':day,'spent':legacy_spent,'scenes':{}}
    daily = data.get('subscription_limits',{}).get(tier,0)
    available = max(0,daily-usage['spent'])
    story = data.get('scenes',{}).get(scene_id)
    if story:
        cap = story['subscription_limits'].get(tier,0)
        available = min(available,max(0,cap-usage['scenes'].get(scene_id,0)))
    return dict(level=int(bool(user.get('intim_scene_unlocked') and not user.get('intim_scene_used'))),
                subscription=available,
                winter=user.get('story_winter_credits',0) if not story or story['winter_enabled'] else 0,
                regular=user.get('intim_scenes',0)),usage


def spend(user, data, tier, day, scene_id, cost, legacy_spent=0):
    available, usage = funds(user,data,tier,day,scene_id,legacy_spent)
    if cost > sum(available.values()):
        return False
    for source, amount in available.items():
        if not cost:
            break
        used = min(cost,amount)
        cost -= used
        if not used:
            continue
        if source == 'level':
            user['intim_scene_used'] = True
        elif source == 'subscription':
            usage['spent'] += used
            usage['scenes'][scene_id] = usage['scenes'].get(scene_id,0)+used
            user['story_subscription_usage'] = usage
        elif source == 'winter':
            user['story_winter_credits'] -= used
        else:
            user['intim_scenes'] -= used
    return True
