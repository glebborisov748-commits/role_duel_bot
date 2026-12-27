"""Owner-scoped fictional outings, bounded dialogue choices and durable travel clocks."""
import hashlib,re,time,uuid
from datetime import datetime, timedelta, timezone
import story_catalog
import annual_recap
DESTINATIONS={
 'street':(('Улица','Street','Straße'),45,r'улиц\w*|street'),
 'cafe':(('Кафе','Cafe','Café'),60,r'кафе|caf[eé]'),
 'park':(('Парк','Park','Park'),90,r'парк\w*|park'),
 'museum':(('Музей','Museum','Museum'),120,r'музе\w*|museum'),
 'concert':(('Рок-концерт','Rock concert','Rockkonzert'),120,r'(?:рок[- ]?)?концерт\w*|concert'),
 'paris':(('Париж','Paris','Paris'),900,r'париж\w*|paris'),
 'visit':(('В гостях','Visiting','Zu Besuch'),60,r'в гости|в гостях|ко мне|к тебе|living room'),
 'restaurant':(('Ресторан','Restaurant','Restaurant'),90,r'ресторан\w*|restaurant'),
 'beach':(('Пляж','Beach','Strand'),180,r'пляж\w*|beach|strand'),
 'forest':(('Лес','Forest','Wald'),150,r'в лес\w*|forest|wald'),
 'circus':(('Цирк','Circus','Zirkus'),150,r'цирк\w*|circus|zirkus'),
 'cinema':(('Кинотеатр','Cinema','Kino'),120,r'кино(?:театр)?\w*|cinema|kino'),
 'theater':(('Театр','Theatre','Theater'),150,r'театр\w*|theatre|theater'),
 'rooftop':(('Терраса','Terrace','Terrasse'),75,r'террас\w*|крыш\w*|terrace|rooftop'),
}
TICKET_PRICES = {'museum': 500, 'concert': 1200, 'paris': 9500, 'cinema': 700, 'circus': 800, 'beach': 4500, 'theater': 1100, 'zoo': 650, 'aquarium': 750}
STAY_SECONDS = {'street':480,'cafe':1200,'park':1200,'museum':2100,'concert':3600,'paris':5400,'visit':1800,'restaurant':1500,'beach':2700,'forest':1800,'circus':2100,'cinema':2400,'theater':2700,'rooftop':900}
REST_COOLDOWN_SECONDS = 5 * 60
TRAVEL_STYLE = {
 'street':('Идём','Walk','Geht'), 'cafe':('Идём','Walk','Geht'), 'park':('Идём','Walk','Geht'),
 'museum':('Едем','Ride','Fahrt'), 'concert':('Едем','Ride','Fahrt'), 'paris':('Летим','Fly','Fliegt'),
 'visit':('Идём','Walk','Geht'), 'restaurant':('Идём','Walk','Geht'), 'beach':('Летим','Fly','Fliegt'),
 'forest':('Идём','Walk','Geht'), 'circus':('Едем','Ride','Fahrt'), 'cinema':('Едем','Ride','Fahrt'),
 'theater':('Едем','Ride','Fahrt'), 'rooftop':('Идём','Walk','Geht'),
}
TRAVEL_TO = {
 'street':('на улицу','to the street','zur Straße'), 'cafe':('в кафе','to the café','ins Café'),
 'park':('в парк','to the park','in den Park'), 'museum':('в музей','to the museum','ins Museum'),
 'concert':('на концерт','to the concert','zum Konzert'), 'paris':('в Париж','to Paris','nach Paris'),
 'visit':('в гости','to visit','zu Besuch'), 'restaurant':('в ресторан','to the restaurant','ins Restaurant'),
 'beach':('на пляж','to the beach','zum Strand'), 'forest':('в лес','to the forest','in den Wald'),
 'circus':('в цирк','to the circus','in den Zirkus'), 'cinema':('в кино','to the cinema','ins Kino'),
 'theater':('в театр','to the theatre','ins Theater'), 'rooftop':('на террасу','to the terrace','auf die Terrasse'),
}

# Route IDs also appear in saved trips, so these stay available if scenes.json is empty.
EXTRA_PLACES = {
    # key: Russian, English, German, route seconds, background
    'roof': ('Крыша дома', 'Rooftop', 'Dachterrasse', 75, 'roof'),
    'pool': ('Аквапарк', 'Water park', 'Wasserpark', 120, 'pool'),
    'swimming': ('Бассейн', 'Swimming pool', 'Schwimmbad', 120, 'swimming'),
    'locker': ('Раздевалка', 'Changing room', 'Umkleide', 60, 'locker'),
    'bath': ('Душевая', 'Shower room', 'Duschraum', 60, 'bath'),
    'gym': ('Фитнес-клуб', 'Gym', 'Fitnessstudio', 90, 'gym'),
    'mall': ('Торговый центр', 'Shopping mall', 'Einkaufszentrum', 120, 'mall'),
    'aquarium': ('Океанариум', 'Aquarium', 'Aquarium', 150, 'aquarium'),
    'zoo': ('Зоопарк', 'Zoo', 'Zoo', 150, 'zoo'),
    'sauna': ('Баня и сауна', 'Sauna', 'Sauna', 120, 'sauna'),
    'hotel': ('Номер в отеле', 'Hotel room', 'Hotelzimmer', 120, 'hotel'),
    'cottage': ('Загородный дом', 'Country house', 'Landhaus', 180, 'cottage'),
    'spa': ('Спа', 'Spa', 'Spa', 120, 'spa'),
    'stairs': ('Лифт', 'Elevator', 'Aufzug', 45, 'stairs'),
    'books': ('Библиотека', 'Library', 'Bibliothek', 90, 'books'),
    'ruins': ('Храм и руины', 'Temple and ruins', 'Tempel und Ruinen', 180, 'museum'),
    'castle': ('Замок', 'Castle', 'Schloss', 180, 'castle'),
    'karaoke': ('Караоке-клуб', 'Karaoke club', 'Karaokeclub', 120, 'karaoke'),
    'pier': ('Набережная и пирс', 'Waterfront and pier', 'Uferpromenade und Pier', 90, 'beach'),
    'mountain': ('Горы и смотровая площадка', 'Mountains and lookout', 'Berge und Aussichtspunkt', 210, 'mountain'),
    'lake': ('Озеро', 'Lake', 'See', 180, 'lake'),
    'camp': ('Палатка в кемпинге', 'Campsite tent', 'Zeltplatz', 180, 'camp'),
}
for key, (ru, en, de, seconds, _) in EXTRA_PLACES.items():
    DESTINATIONS[key] = ((ru, en, de), seconds, r'(?<!\w)(?:' + '|'.join(re.escape(label.lower()) for label in (ru, en, de)) + r')(?!\w)')
    STAY_SECONDS[key] = 1200
    TRAVEL_STYLE[key] = TRAVEL_STYLE['park' if seconds < 120 else 'museum']
    TRAVEL_TO[key] = ('к месту «' + ru + '»', 'to ' + en, 'nach ' + de)

RETIRED_PLACES = frozenset({'ruins', 'pier'})

BASE_CATALOG = ('cafe','park','museum','concert','street','paris','restaurant','beach',
                'forest','cinema','circus','rooftop','visit')


def scene_place(key, catalog):
    return catalog.get('locations', {}).get('rooftop' if key == 'roof' else key, {})


def privacy(key, catalog=None):
    if key not in EXTRA_PLACES:
        return {'visit':'private', 'rooftop':'semi_private'}.get(key, 'public')
    if catalog is None:
        catalog = story_catalog.load()
    fallback = ('private' if key in {'bath','hotel','cottage','spa','camp','castle'}
                else 'semi_private' if key in {'roof','locker','sauna','stairs','lake'} else 'public')
    return scene_place(key, catalog).get('privacy', fallback)


PLACE_DAY_ZONE = timezone(timedelta(hours=3))
DAILY_PLACES = ('park', 'museum', 'cafe', 'roof', 'aquarium', 'zoo', 'books', 'mountain', 'lake', 'mall')


def place_day(now=None):
    return datetime.fromtimestamp(time.time() if now is None else now, PLACE_DAY_ZONE).date()


def featured_place(day):
    return DAILY_PLACES[day.toordinal() % len(DAILY_PLACES)]


def destination_catalog(user):
    catalog = story_catalog.load()
    featured = featured_place(place_day())
    return [
        dict(location(user, key, catalog), featured=key == featured)
        for key in (*BASE_CATALOG, *EXTRA_PLACES) if key not in RETIRED_PLACES
    ]


def boost_visit_mood(user, destination, arrived_at):
    day = place_day(arrived_at)
    record = user.get('outing_mood_bonus', {})
    if record.get('day') != day.isoformat():
        record = user['outing_mood_bonus'] = {'day': day.isoformat(), 'visited': []}
    if destination in record['visited'] or destination in RETIRED_PLACES:
        return
    record['visited'].append(destination)
    boost = 2 if destination == featured_place(day) else 1
    mood = user.get('mood', 0)
    if isinstance(mood, (int, float)) and mood < 75:
        user['mood'] = min(75, mood + boost)


def leave_meeting(user, now=None):
    """Start a short trip home; the chat returns to phone mode on arrival."""
    now = time.time() if now is None else now
    if not user.get('chat_location') or user.get('journey'):
        return False
    user['journey']={'id':uuid.uuid4().hex,'offer_id':'return-home','destination':'home','origin':user.get('chat_location'),'started_at':now,'ends_at':now+60}
    return True

def label(user,key):return DESTINATIONS[key][0][{'ru':0,'en':1,'de':2}.get(user.get('lang'),0)]

def rest_blocked(user,now=None):
 now=time.time() if now is None else now
 until=float(user.get('meeting_rest_until') or 0)
 # Earlier releases used a 20-minute pause. Shorten existing in-flight pauses
 # logically so returning users receive the new five-minute rule too.
 if not user.get('meeting_rest_v2'):
  until=max(0,until-15*60) if until else 0
 return until>now

def background(key):
 return '/assets/location_'+(EXTRA_PLACES[key][4] if key in EXTRA_PLACES else key)+'.webp'

def location(user,key,catalog=None):
 transport=place_transport(key)
 if catalog is None:
  catalog=story_catalog.load()
 details=scene_place(key,catalog) if key in EXTRA_PLACES else {}
 return dict(transport=transport,key=key,label=label(user,key),seconds=DESTINATIONS[key][1],background=background(key),
             privacy=privacy(key,catalog), description=details.get('description','') if user.get('lang','ru')=='ru' else '',
             new_place=key in EXTRA_PLACES,
             ticket_price=TICKET_PRICES.get(key,0),has_ticket=bool((user.get('travel_tickets') or {}).get(key)),
             travel_verb=TRAVEL_STYLE[key][{'ru':0,'en':1,'de':2}.get(user.get('lang'),0)],
             travel_phrase=TRAVEL_TO[key][{'ru':0,'en':1,'de':2}.get(user.get('lang'),0)])

def buy_ticket(user,destination):
 price=TICKET_PRICES.get(destination)
 if price is None:raise ValueError('Билет для этого места не нужен')
 if (user.get('travel_tickets') or {}).get(destination) or (user.get('journey') or {}).get('destination')==destination:
  raise ValueError('Билет уже есть')
 if user.get('bucks',0)<price:raise ValueError('Недостаточно баксов для билета')
 user['bucks']-=price
 user.setdefault('travel_tickets',{})[destination]=1
def _last(user):
 for m in reversed(user.get('history',[])):
  if m.get('role') in ('user','assistant'):return m if m['role']=='assistant' and not m.get('photo') and not m.get('card') else None
 return None

def actions(user):
 if user.get('app_pending') or user.get('onboarding') or user.get('dead') or user.get('journey'):return None
 m=_last(user)
 if not m:return None
 text=str(m.get('content',''))[-1600:];plain=re.sub(r'\*[^*]*\*',' ',text);low=plain.lower()
 # Ordinary outings and conversation choices only, never scene/sexual action controls.
 if re.search(r'секс|раздев|обнаж|эрот|минет|мастур|sex\b|naked|undress',low):return None
 ident=hashlib.sha256((str(m.get('id',''))+'|'+plain).encode()).hexdigest()[:24]
 if user.get('journey_handled_offer')==ident:return None
 invite=re.search(r'пойд[её]м|поедем|сходим|давай.{0,30}встретимся|\bвстретимся\b|хочешь.{0,20}(?:сходить|поехать|посетить|заглянуть)|let.s (?:go|meet)|shall we|wollen wir',low)
 if invite and not re.search(r'\bне (?:пойд[её]м|поедем|сходим)',low):
  options=[location(user,k) for k,v in DESTINATIONS.items() if k not in RETIRED_PLACES and re.search(v[2],low)]
  if options and not user.get('illness'):return dict(id=ident,message_id=m.get('id'),kind='outing',destinations=options[:6])
 # Extract only explicit alternatives, never invent a menu from an unrelated statement.
 if '?' not in plain and not re.search(r'выбер|выбира|choose|pick|wähle',low):return None
 choices=re.findall(r'[«“"]([^»”"\n]{2,70})[»”"]',plain)
 if len(choices)<2:choices=re.findall(r'(?:^|\n)\s*\d+[.)]\s*([^\n]{2,70})',plain)
 if len(choices)<2 and '?' in plain and re.search(r'\b(?:или|or|oder)\b',low):
  question=re.split(r'[.!?\n]',plain[:plain.rfind('?')])[-1].strip()
  prompt=re.match(r'^(?:(?:что|какой вариант) )?(?:предпочитаешь|выбираешь|выберем|хочешь|возьм[её]м|закажем|would you prefer|do you prefer|was möchtest du)\b[ :—-]*(.+)$',question,re.I)
  if not prompt:return None
  question=prompt.group(1)
  if re.search(r'[():!?]|\b(?:почему|поделишься|расскажешь)\b',question,re.I):return None
  choices=re.split(r',|\bили\b|\bor\b|\boder\b',question,flags=re.I)
 choices=list(dict.fromkeys(re.sub(r'^[\s:;—-]+|[\s?;.!]+$','',c) for c in choices))
 if not 2<=len(choices)<=8 or any(not 2<=len(c)<=70 for c in choices):return None
 return dict(id=ident,message_id=m.get('id'),kind='reply',choices=choices)

def advance(user,now=None):
 now=time.time() if now is None else now;trip=user.get('journey')
 if user.get('illness'):
  changed=bool(trip or user.get('chat_location') or user.get('scene')=='live')
  if trip and trip.get('ticket'):
   user.setdefault('travel_tickets',{})[trip['destination']]=1
  user.pop('journey',None)
  user.pop('chat_location',None);user.pop('meeting_until',None)
  user['scene']='phone'
  return changed
 if not trip and user.get('chat_location') in STAY_SECONDS and not user.get('meeting_until'):
  user['meeting_until']=now+STAY_SECONDS[user['chat_location']]
  return True
 if not trip and user.get('chat_location') and user.get('meeting_until') and now>=user['meeting_until']:
  destination=user.get('chat_location');user.pop('meeting_until',None)
  user['journey']={'id':uuid.uuid4().hex,'offer_id':'outing-ended','destination':'home','origin':destination,'started_at':now,'ends_at':now+60}
  text={'ru':'Время в '+label(user,destination)+' закончилось. Персонаж устал, и вы отправились домой.','en':'Your time at '+label(user,destination)+' is over. Your companion is tired, so you are heading home.','de':'Eure Zeit in '+label(user,destination)+' ist vorbei. Dein Gegenüber ist müde; ihr macht euch auf den Heimweg.'}.get(user.get('lang'),'The outing is over. You are heading home.')
  user.setdefault('app_notices',[]).append({'id':'outing-ended:'+str(user.get('last_journey',{}).get('id','')),'text':text,'kind':'arrival'})
  return True
 if not trip or now<trip['ends_at']:return False
 destination=trip['destination'];user.pop('journey',None)
 if destination=='home':
  user.pop('chat_location',None);user.pop('meeting_until',None);user['scene']='phone';user['meeting_rest_until']=now+REST_COOLDOWN_SECONDS;user['meeting_rest_v2']=True
  user['energy']=max(0,int(user.get('energy',0))-4)
  user.setdefault('app_notices',[]).append({'id':'home:'+trip['id'],'text':{'ru':'Вы добрались домой. Персонаж немного устал — продолжайте общаться в переписке.','en':'You got home. Your companion is a little tired; continue chatting by message.','de':'Ihr seid zu Hause. Dein Gegenüber ist etwas müde; schreibt weiter.'}.get(user.get('lang'),'You got home. Continue chatting by message.'),'kind':'arrival'})
  return True
 user.update(chat_location=destination,scene='live',meeting_until=trip['ends_at']+STAY_SECONDS.get(destination,1200))
 boost_visit_mood(user,destination,trip['ends_at'])
 annual_recap.record_detail(user, place_day(trip['ends_at']), 'places', destination)
 user['last_journey']=dict(id=trip['id'],destination=destination,arrived_at=trip['ends_at'])
 user.setdefault('app_notices',[]).append({'id':'arrival:'+trip['id'],'text':{'ru':'Вы прибыли: ','en':'You arrived: ','de':'Angekommen: '}.get(user.get('lang'),'You arrived: ')+label(user,destination),'kind':'arrival'})
 return True

def skip(user, trip_id, tier, now=None):
 """Finish only this active trip; retain normal arrival, ticket and rest semantics."""
 now = time.time() if now is None else now
 if tier not in ('super_pro', 'elite'):
  raise ValueError('Пропуск поездки доступен с SUPER PRO и ELITE')
 trip = user.get('journey')
 if not trip or trip.get('id') != trip_id:
  raise ValueError('Поездка уже завершена или недоступна')
 if user.get('illness'):
  raise ValueError('Персонаж болеет дома. Сейчас доступна переписка.')
 trip['ends_at'] = min(trip['ends_at'], now)
 advance(user, now)
 return 'arrived'


def snapshot(user,now=None):
 now=time.time() if now is None else now;trip=user.get('journey');result={'active':None,'deferred':None,'server_now':now}
 if trip:
  place=({'key':'home','transport':'car','label':{'ru':'Домой','en':'Home','de':'Nach Hause'}.get(user.get('lang'),'Home'),'seconds':60,'background':'/assets/location_street.webp','ticket_price':0,'has_ticket':False,'travel_verb':{'ru':'Едем','en':'Heading','de':'Fahrt'}.get(user.get('lang'),'Heading'),'travel_phrase':''} if trip['destination']=='home' else location(user,trip['destination']))
  result['active']={**trip,**place,'remaining':max(0,trip['ends_at']-now),'progress':min(1,max(0,(now-trip['started_at'])/(trip['ends_at']-trip['started_at'])))}
 if user.get('chat_location') and user.get('meeting_until'):
  total=STAY_SECONDS.get(user['chat_location'],1200);remaining=max(0,user['meeting_until']-now)
  result.update(meeting_until=user['meeting_until'],meeting_remaining=remaining,meeting_progress=min(1,max(0,1-remaining/total)))
 if rest_blocked(user,now):result['rest_blocked']=True
 deferred=None if user.get('illness') else user.get('journey_deferred')
 if deferred and deferred['destination'] in DESTINATIONS:result['deferred']={**deferred,**location(user,deferred['destination'])}
 return result

def choose(user,offer_id,action,destination=None,now=None):
 now=time.time() if now is None else now;advance(user,now)
 if user.get('illness'):raise ValueError('Персонаж болеет дома. Сейчас доступна переписка.')
 if action=='cancel':
  trip=user.get('journey')
  if not trip or trip['id']!=offer_id:raise ValueError('Поездка уже завершена или недоступна')
  user.pop('journey',None)
  if trip.get('ticket'):user.setdefault('travel_tickets',{})[trip['destination']]=1
  user['journey_deferred']={'id':trip['offer_id'],'destination':trip['destination']};return 'cancelled'
 if user.get('journey'):raise ValueError('Поездка уже идёт')
 if rest_blocked(user,now):
  raise ValueError({'ru':'Персонажу нужно немного отдохнуть после прогулки. Попробуйте снова чуть позже.',
                    'en':'Your companion needs a short rest after the outing. Please try again a little later.',
                    'de':'Dein Gegenüber braucht nach dem Ausflug eine kurze Pause. Versuche es etwas später erneut.'}.get(user.get('lang'),'Your companion needs a short rest after the outing.'))
 if user.get('app_pending'):raise ValueError('Дождись ответа персонажа')
 offer=actions(user);saved=user.get('journey_deferred')
 if action=='catalog':
  if not isinstance(destination,str) or destination not in DESTINATIONS or destination in RETIRED_PLACES:raise ValueError('Место недоступно')
  if user.get('chat_location')==destination:raise ValueError('Вы уже на месте')
  offer_id='catalog:'+uuid.uuid4().hex
 elif action=='resume' and saved and saved['id']==offer_id:destination=saved['destination']
 else:
  if action not in ('now','later') or not offer or offer['kind']!='outing' or offer['id']!=offer_id:raise ValueError('Предложение уже изменилось')
  allowed=[v['key'] for v in offer['destinations']]
  if destination not in allowed:raise ValueError('Выбери место из предложения')
  if user.get('journey_handled_offer')==offer_id:raise ValueError('Это предложение уже выбрано')
 ticket=destination in TICKET_PRICES
 if action!='later' and ticket and not (user.get('travel_tickets') or {}).get(destination):
  raise ValueError('Сначала купи билет в магазине')
 user['journey_handled_offer']=offer_id
 if action=='later':user['journey_deferred']={'id':offer_id,'destination':destination};return 'deferred'
 if action not in ('now','resume','catalog'):raise ValueError('Неизвестное действие')
 duration=DESTINATIONS[destination][1]
 user['journey']={'id':uuid.uuid4().hex,'offer_id':offer_id,'destination':destination,'origin':user.get('chat_location'),'started_at':now,'ends_at':now+duration}
 if ticket:
  user['travel_tickets'].pop(destination,None)
  user['journey']['ticket']=True
 user.pop('journey_deferred',None);return 'started'

def place_transport(key):
 return 'car' if key=='home' else {'Walk':'street','Ride':'car','Fly':'plane'}[TRAVEL_STYLE[key][1]]

def instruction(user,now=None):
 now=time.time() if now is None else now;trip=user.get('journey')
 if trip:
  if trip['destination']=='home':travel='едете домой'
  else:
   lang={'ru':0,'en':1,'de':2}.get(user.get('lang'),0)
   travel=TRAVEL_STYLE[trip['destination']][lang]+' '+TRAVEL_TO[trip['destination']][lang]
  setting={'street':'Вы идёте рядом по улице','car':'Вы вместе в машине','plane':'Вы сидите рядом в самолёте'}[place_transport(trip['destination'])]
  return ' '+setting+'. Маршрут — '+travel+'. До прибытия ещё '+str(max(1,int(trip['ends_at']-now)))+' секунд. Вы пока в дороге: не утверждай, что уже прибыли. Разговор может продолжаться.'
 if user.get('chat_location') and user.get('meeting_until'):
  remaining=max(0,int(user['meeting_until']-now))
  return ' Вы сейчас вместе в '+label(user,user['chat_location'])+'. До конца встречи около '+str(max(1,remaining//60))+' минут. Не завершай встречу самовольно. Только в последнюю минуту можешь напомнить о возвращении; после завершения встречи продолжайте общаться только в переписке дома.'
 return ' Предлагай только обычные совместные занятия. Если предлагаешь выбор, сформулируй 2–6 коротких явных альтернатив вопросом или списком; выбор пользователя всегда добровольный. Не выдумывай покупки, оплаченные билеты и подарки.'
