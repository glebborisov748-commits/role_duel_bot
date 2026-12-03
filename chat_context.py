"""Conservative, explicit transitions between remote chat and an ordinary meeting."""
import re
ACQUAINTANCES={'new':('Недавно познакомились','New acquaintances','Gerade kennengelernt'),'friends':('Давние знакомые','Old acquaintances','Alte Bekannte'),'neighbors':('Соседи','Neighbors','Nachbarn'),'colleagues':('Коллеги','Colleagues','Kollegen')}
LOCATIONS={'cafe':('Кафе','Cafe','Café'),'park':('Парк','Park','Park'),'visit':('В гостях','Visiting','Zu Besuch')}
def snapshot(user):
 location=user.get('chat_location');lang={'ru':0,'en':1,'de':2}.get(user.get('lang'),0)
 return dict(mode='meeting' if location in LOCATIONS or user.get('scene')=='live' else 'chat',location=location,label=LOCATIONS.get(location,('Переписка','Chat','Chat'))[lang])
def apply(user,text):
 t=text.lower()
 if re.search(r'вернулись к переписке|снова переписываемся|пишу тебе из дома|back to (?:texting|chat)',t):
  changed=bool(user.pop('chat_location',None));user['scene']='phone';return changed
 patterns={'cafe':r'(?:мы (?:уже )?(?:встретились|сидим|пришли|заходим)|я (?:уже )?(?:приш[её]л|пришла)).{0,30}(?:кафе|cafe)', 'park':r'(?:мы (?:уже )?(?:встретились|гуляем|пришли)|я (?:уже )?(?:приш[её]л|пришла)).{0,30}(?:парк|park)', 'visit':r'я (?:уже )?(?:у тебя в гостях|приш[её]л к тебе|пришла к тебе)'}
 for place,pattern in patterns.items():
  if re.search(pattern,t):changed=user.get('chat_location')!=place;user.update(chat_location=place,scene='live');return changed
 return False

def instruction(user):
 known=user.get('acquaintance','new');known=known if known in ACQUAINTANCES else 'new'
 intro={'new':'Вы только знакомитесь. Не выдумывай общие события и воспоминания.','friends':'Вы знакомы давно; не выдумывай конкретные общие события.','neighbors':'Вы соседи; это не означает романтическую близость.','colleagues':'Вы коллеги; это не означает романтическую близость.'}[known]
 return intro+' Предыстория не повышает близость. Соблюдай границы и текущий уровень отношений; не навязывай романтику. '+('Вы встретились в месте: '+snapshot(user)['label']+'. Не меняй место без согласованного перехода.' if user.get('chat_location') in LOCATIONS else 'Вы уже рядом. Не выдумывай смену места.' if user.get('scene')=='live' else 'Вы общаетесь на расстоянии. Предложение встретиться не означает, что встреча уже состоялась.')
