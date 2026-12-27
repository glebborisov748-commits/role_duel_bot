"""Conservative, explicit transitions between remote chat and an ordinary meeting."""
import re,time
import journeys
import annual_recap
import starter_scenarios
ACQUAINTANCES={'new':('Недавно познакомились','New acquaintances','Gerade kennengelernt'),'friends':('Давние знакомые','Old acquaintances','Alte Bekannte'),'neighbors':('Соседи','Neighbors','Nachbarn'),'colleagues':('Коллеги','Colleagues','Kollegen')}
ACQUAINTANCES.update({
    'strangers': ('Ещё не знакомы', 'We haven’t met', 'Wir kennen uns noch nicht'),
    'online': ('Знакомы только онлайн', 'We only know each other online', 'Wir kennen uns nur online'),
})
ONBOARDING_ACQUAINTANCES = ('strangers', 'new', 'friends', 'online')
LOCATIONS={k:v[0] for k,v in journeys.DESTINATIONS.items()}
def snapshot(user):
 location=user.get('chat_location') if not (user.get('journey') or user.get('illness')) else None;lang={'ru':0,'en':1,'de':2}.get(user.get('lang'),0)
 meeting=location in LOCATIONS and not user.get('journey')
 fallback=('Рядом','Side by side','Nebeneinander') if meeting else ('Переписка','Chat','Chat')
 return dict(background=journeys.background(location) if location in LOCATIONS else None,mode='meeting' if meeting else 'chat',location=location,label=LOCATIONS.get(location,fallback)[lang])

def apply(user,text):
 journeys.advance(user)
 if user.get("journey") or user.get("illness"):return False
 t=text.lower()
 if re.search(r'вернулись к переписке|снова переписываемся|пишу тебе из дома|back to (?:texting|chat)',t):
  user.pop('meeting_until',None);changed=bool(user.pop('chat_location',None));user['scene']='phone';return changed
 patterns={'cafe':r'(?:мы (?:уже )?(?:встретились|сидим|пришли|заходим)|я (?:уже )?(?:приш[её]л|пришла)).{0,30}(?:кафе|cafe)', 'park':r'(?:мы (?:уже )?(?:встретились|гуляем|пришли)|я (?:уже )?(?:приш[её]л|пришла)).{0,30}(?:парк|park)', 'visit':r'я (?:уже )?(?:у тебя в гостях|приш[её]л к тебе|пришла к тебе)'}
 for key,value in journeys.DESTINATIONS.items():
  if key not in patterns and key not in journeys.RETIRED_PLACES:patterns[key]=r'(?:мы (?:уже )?(?:встретились|пришли|заходим|приехали)|я (?:уже )?(?:приш[её]л|пришла|приехал|приехала)).{0,30}(?:'+value[2]+')'
 for place,pattern in patterns.items():
  if re.search(pattern,t):
   if place in journeys.TICKET_PRICES and user.get('chat_location')!=place:return False
   changed=user.get('chat_location')!=place
   if changed:annual_recap.record_detail(user, journeys.place_day(), 'places', place)
   if changed or not user.get('meeting_until'):
    user['meeting_until']=time.time()+journeys.STAY_SECONDS[place]
   user.update(chat_location=place,scene='live');return changed
 return False

def instruction(user):
 known=user.get('acquaintance','new');known=known if known in ACQUAINTANCES else 'new'
 intro = {
     'strangers': 'Это первое знакомство. Не выдумывай общие события и воспоминания.',
     'new': 'Вы недавно познакомились. Продолжай знакомство и учитывай уже известные факты.',
     'friends': 'Вы давно знакомы. Не называй собеседника незнакомцем и не начинай знакомство заново. Учитывай анкету и общие события из истории, не придумывай новые воспоминания.',
     'online': 'Вы знакомы по переписке. Не выдумывай прошлые встречи вживую. Учитывай события текущей истории.',
     'neighbors': 'Вы соседи; это не означает романтическую близость.',
     'colleagues': 'Вы коллеги; это не означает романтическую близость.',
 }[known]
 intro+=' '+starter_scenarios.rule(user)
 if user.get('illness'):
  return intro+' Ты болеешь у себя дома и переписываешься на расстоянии. Встретиться и поехать куда-либо сможешь после выздоровления. Если тебя прямо спрашивают о лекарствах, можешь сказать, что сейчас не хватает денег на курс. Не проси регулярно что-либо покупать и не связывай помощь с отношениями.'
 if user.get('journey'):return journeys.instruction(user)+intro+' Предыстория не повышает близость. Вы сейчас в пути; прежняя локация уже не является местом встречи. Не объявляй прибытие раньше времени.'
 return journeys.instruction(user)+intro+' Предыстория не повышает близость. Соблюдай границы и текущий уровень отношений; не навязывай романтику. '+('Вы встретились в месте: '+snapshot(user)['label']+'. Вы уже беседуете лицом к лицу. Не предлагай заново договориться о текущей встрече или о дороге сюда. Не меняй место без согласованного перехода.' if user.get('chat_location') in LOCATIONS else 'Вы общаетесь на расстоянии. Предложение встретиться не означает, что встреча уже состоялась.')


def live_dialogue(user):
    return bool(user.get('journey')) or snapshot(user)['mode'] == 'meeting'


def generation_scene(user):
    """Describe the current setting using server state and the location catalog."""
    state = snapshot(user)
    if user.get('illness'):
        return dict(privacy='public', location=None, scene='phone', meeting_until=None)

    location = state['location'] if state['mode'] == 'meeting' else None
    deadline = user.get('meeting_until') if location else None
    if type(deadline) not in (int, float) or not 0 < deadline < float('inf'):
        deadline = None
    return dict(privacy=journeys.privacy(location), location=location,
                scene='live' if location or user.get('journey') else 'phone',
                meeting_until=deadline)


def reply_context(user):
    known = "Вы давно знакомы; не называй собеседника чужим и не начинай знакомство заново. " if user.get("acquaintance") == "friends" else ""
    if live_dialogue(user):
        return (known + journeys.instruction(user) +
                ' Вы рядом и говорите вслух. Текст пользователя между одиночными звёздочками описывает действия, а не произнесённые слова. Реагируй на эти действия в рамках сцены. Без эмодзи, смайликов, скобочек и реакций. '
                'Не спрашивай, где собеседник и с кем он, не предлагай заново отправиться туда же.')
    home = ('Встреча закончилась, вы уже разошлись, каждый у себя дома. '
            if user.get('meeting_rest_v2') else 'Вы сейчас в разных местах. ')
    return (known + home + 'Это переписка по телефону. Даже если собеседник пишет «стою рядом», '
            'не считай это новой встречей. Не делай вид, что он видит тебя. '
            'Подхвати тему из истории. Если речь о вещи с прогулки, вспомни, что с ней было, '
            'и при случае расскажи короткую бытовую деталь от первого лица. '
            'Учитывай прошедшее время, не противоречь прошлым словам. Не повторяй, что вы дома, без повода.')
