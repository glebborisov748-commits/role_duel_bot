"""A shared quiet period for optional outreach; no backlog after inactivity."""
from datetime import datetime

def age(value,now):
 try:return max(0,(now-datetime.fromisoformat(value)).total_seconds())
 except (ValueError,TypeError):return float('inf')

def wheel_due(user,now):
 return bool(user.get('spin_reminder_enabled',True) and 6*3600<=min(age(user.get('last_activity'),now),age(user.get('last_app_visit'),now))<=3*86400 and 10<=now.hour<21 and age(user.get('last_spin_reminder'),now)>=3*86400 and age(user.get('last_optional_push'),now)>=2*86400)

def mark(user,now):user['last_optional_push']=now.isoformat()

def reminder(user):
 lang=user.get('lang','ru')
 variants={
  'ru':['🎡 Доступен бесплатный прокрут. Можно заглянуть, когда будет удобно.','🎡 Если захочешь немного отвлечься — в колесе есть бесплатный прокрут.','🎡 Небольшое напоминание о бесплатном прокруте. Без спешки.','🎡 Бесплатный прокрут доступен в приложении. Хорошего тебе дня!'],
  'en':['🎡 A free spin is available whenever convenient.','🎡 Fancy a short break? A free spin is available.','🎡 A small reminder about your free spin. No rush.','🎡 Your free spin is available in the app. Have a good day!'],
  'de':['🎡 Eine kostenlose Drehung ist verfügbar, wenn es dir passt.','🎡 Lust auf eine kurze Pause? Eine kostenlose Drehung wartet.','🎡 Eine kleine Erinnerung an deine kostenlose Drehung. Keine Eile.','🎡 Die kostenlose Drehung ist in der App verfügbar. Hab einen schönen Tag!']}
 pool=variants.get(lang,variants['en']);index=(int(user.get('wheel_reminder_variant',-1))+1)%len(pool);user['wheel_reminder_variant']=index;return pool[index]
