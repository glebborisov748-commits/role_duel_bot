"""Owner-scoped fictional outings, bounded dialogue choices and durable travel clocks."""
import hashlib,re,time,uuid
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
TICKET_PRICES = {'museum': 500, 'concert': 1200, 'paris': 9500, 'cinema': 700, 'circus': 800, 'beach': 4500, 'theater': 1100}

def leave_meeting(user, now=None):
    """Return from an outdoor meeting to remote chat and record a short rest period."""
    now = time.time() if now is None else now
    if not user.get('chat_location'):
        return False
    user.pop('chat_location', None)
    user['scene'] = 'phone'
    user['meeting_rest_until'] = now + 20 * 60
    return True

def label(user,key):return DESTINATIONS[key][0][{'ru':0,'en':1,'de':2}.get(user.get('lang'),0)]
def location(user,key):
 return dict(key=key,label=label(user,key),seconds=DESTINATIONS[key][1],background='/assets/location_'+key+'.webp',
             ticket_price=TICKET_PRICES.get(key,0),has_ticket=bool((user.get('travel_tickets') or {}).get(key)))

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
  options=[location(user,k) for k,v in DESTINATIONS.items() if re.search(v[2],low)]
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
  user.pop('chat_location',None)
  user['scene']='phone'
  return changed
 if not trip or now<trip['ends_at']:return False
 destination=trip['destination'];user.update(chat_location=destination,scene='live');user.pop('journey',None)
 user['last_journey']=dict(id=trip['id'],destination=destination,arrived_at=trip['ends_at'])
 user.setdefault('app_notices',[]).append({'id':'arrival:'+trip['id'],'text':{'ru':'Вы прибыли: ','en':'You arrived: ','de':'Angekommen: '}.get(user.get('lang'),'You arrived: ')+label(user,destination),'kind':'arrival'})
 return True

def snapshot(user,now=None):
 now=time.time() if now is None else now;trip=user.get('journey');result={'active':None,'deferred':None,'server_now':now}
 if trip:result['active']={**trip,**location(user,trip['destination']),'remaining':max(0,trip['ends_at']-now),'progress':min(1,max(0,(now-trip['started_at'])/(trip['ends_at']-trip['started_at'])))}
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
 if user.get('meeting_rest_until', 0) > now:
  raise ValueError('После встречи нужно немного отдохнуть дома.')
 if user.get('app_pending'):raise ValueError('Дождись ответа персонажа')
 offer=actions(user);saved=user.get('journey_deferred')
 if action=='catalog':
  if destination not in DESTINATIONS:raise ValueError('Место недоступно')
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

def instruction(user,now=None):
 now=time.time() if now is None else now;trip=user.get('journey')
 if trip:return ' Идёт игровая поездка в '+label(user,trip['destination'])+'. До прибытия ещё '+str(max(1,int(trip['ends_at']-now)))+' секунд. Вы пока в дороге: не утверждай, что уже прибыли. Разговор может продолжаться.'
 return ' Предлагай только обычные совместные занятия. Если предлагаешь выбор, сформулируй 2–6 коротких явных альтернатив вопросом или списком; выбор пользователя всегда добровольный. Не выдумывай покупки, оплаченные билеты и подарки.'
