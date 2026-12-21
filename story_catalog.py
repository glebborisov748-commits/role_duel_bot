"""Editable, self-contained story cards. No prompt or travel settings are mutated."""
import json
import logging
import os
from pathlib import Path
import re
import tempfile

PATH = Path(__file__).with_name('config') / 'scenes.json'
PRIVACY = {'public', 'semi_private', 'private'}
TIERS = {'standard', 'pro', 'super_pro', 'elite'}
KEY = re.compile(r'[a-z][a-z0-9_]{0,47}')


def require(condition, field):
    if not condition:
        raise ValueError('Проверь поле ' + field)


def text_field(item, key):
    require(isinstance(item, dict) and isinstance(item.get(key), str)
            and 0 < len(item[key].strip()) <= 12000, key)


def validate(data):
    require(isinstance(data, dict), 'JSON')
    for key in ('locations', 'scenes', 'intro', 'initiative', 'privacy'):
        require(isinstance(data.get(key), dict), key)
    for key in PRIVACY:
        text_field(data['privacy'], key)
    for lead in ('character', 'user'):
        text_field(data['intro'], lead)
        text_field(data['initiative'], lead)
    text_field(data, 'finish_label')
    for section in ('locations', 'scenes'):
        for key, item in data[section].items():
            require(KEY.fullmatch(key), key)
            for field in ('title', 'description'):
                text_field(item, field)
            level = item.get('min_level', 1)
            require(type(level) is int and 1 <= level <= 10, 'min_level')
            tiers = item.get('tiers', [])
            require(isinstance(tiers, list) and all(isinstance(t,str) and t in TIERS for t in tiers), 'tiers')
            if section == 'locations':
                require(item.get('privacy') in PRIVACY, 'privacy')
                actions = item.get('actions')
                require(isinstance(actions,list) and all(a in data['scenes'] for a in actions), 'actions')
            else:
                for name in ('opening', 'ending'):
                    text_field(item, name)
                if 'art' in item:
                    require(KEY.fullmatch(item['art']), 'art')
                require(isinstance(item.get('choices'),list) and item['choices'], 'choices')
                for choice in item['choices']:
                    text_field(choice, 'label')
                    text_field(choice, 'text')
    return data


def load():
    try:
        raw = PATH.read_text(encoding='utf-8').strip()
        return validate(json.loads(raw)) if raw and raw != '{}' else {}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        logging.warning('scenes.json: %s', exc)
        return {}


def edit(command, args):
    # Unreadable data must never be overwritten by a partial update.
    data = load()
    if not data:
        return 'Каталог пуст или повреждён. Проверь config/scenes.json.'
    if command == 'scenes_list':
        return '\n\n'.join(section+'\n'+'\n'.join(f"{k} · {v['title']}" for k,v in data[section].items())
                           for section in ('scenes','locations'))
    parts = args.split(maxsplit=2)
    require(len(parts)>=2 and parts[0] in ('scenes','locations'), 'раздел и ключ')
    section,key = parts[:2]
    records = data[section]
    if command == 'scene_del':
        require(len(parts)==2 and key in records, 'ключ')
        del records[key]
        if section=='scenes':
            for place in data['locations'].values():
                place['actions']=[a for a in place['actions'] if a!=key]
    else:
        require(command in ('scene_add','scene_set') and len(parts)==3, 'JSON')
        require((key in records)==(command=='scene_set'), 'ключ')
        patch = json.loads(parts[2])
        require(isinstance(patch,dict),'объект')
        records[key]={**records.get(key,{}), **patch}
    validate(data)
    try:
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=PATH.parent,delete=False) as out:
            json.dump(data,out,ensure_ascii=False,indent=2)
            out.write('\n')
        os.replace(out.name,PATH)
    finally:
        if 'out' in locals():
            Path(out.name).unlink(missing_ok=True)
    return 'Сохранено в config/scenes.json · '+key


def unlocked(item, level, tier):
    return level>=item.get('min_level',1) and (not item.get('tiers') or tier in item['tiers'])


def catalog(data, level, tier):
    def cards(section):
        return [dict(key=k,locked=not unlocked(v,level,tier),
                     **{name:v[name] for name in ('title','description','min_level','tiers','art','privacy','actions') if name in v})
                for k,v in data.get(section,{}).items()]
    return dict(types=cards('scenes'),locations=cards('locations'),privacy=data.get('privacy',{}),
                initiative=data.get('initiative',{}))


def next_part(data, last, body, level, tier, context):
    continuing = body.get('continue') is True
    source = last if continuing else body
    require(source and isinstance(source,dict),'сцена')
    key, loc, lead = (source.get(f) for f in ('type','location','dominant'))
    require(all(isinstance(x,str) for x in (key,loc,lead)), 'выбор')
    story = data.get('scenes',{}).get(key)
    place = data.get('locations',{}).get(loc)
    require(story and place and key in place['actions'] and lead in ('character','user'), 'сцена и место')
    require(all(unlocked(item,level,tier) for item in (story,place)), 'уровень или подписка')
    note = body.get('note','')
    require(isinstance(note,str) and len(note)<=3000, 'текст до 3000 знаков')
    if continuing:
        index=body.get('choice')
        require(type(index) is int and 0<=index<len(last['options']), 'вариант')
        if last['part']==1:
            require(index<len(story['choices']), 'вариант')
            text=story['choices'][index]['text']
            options=[data['finish_label']]
        else:
            text=story['ending']
            options=[]
        entries=last['entries']+[dict(choice=last['options'][index],note=note.strip(),text=text)]
    else:
        intro=data['intro'][lead].replace('{action}',place['description'])
        entries=[dict(choice=data['initiative'][lead],note=note.strip(),text=intro+'\n\n'+story['opening'])]
        options=[c['label'] for c in story['choices']]
    # A story is a local setting, never a ticket or a change to a live journey.
    deadline=context['meeting_until'] if loc==context['location'] else None
    return dict(type=key,location=loc,privacy=place['privacy'],level=level,scene='live',
                meeting_until=deadline,dominant=lead,entries=entries,options=options,part=len(entries),
                footer='🎬 '+story['title']+' / 📍 '+place['title'])
