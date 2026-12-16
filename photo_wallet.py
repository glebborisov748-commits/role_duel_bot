"""Durable photo entitlements. No provider calls or energy side effects."""
from datetime import datetime, timedelta
import secrets
from generation_config import read_config

ECONOMY = read_config("photo_economy.json")
CREDITS_PER_PHOTO = ECONOMY["legacy_photo_credits"]
TRIAL_PHOTO_UNITS = 1
from plan_economy import MONTHLY_PHOTOS as MONTHLY, WEEKLY_PHOTOS as WEEKLY, PHOTO_PACKS as PACKS, PREVIOUS_PHOTO_PACKS, VALUE_PACKS
LEGACY_PACKS={'photo_1':(1,10),'photo_5':(5,45),'photo_15':(15,120)}
ALL_PACKS={**LEGACY_PACKS,**VALUE_PACKS,**PREVIOUS_PHOTO_PACKS,**PACKS}

def now():return datetime.now()
def ensure(user):
 if user.get('photo_wallet_version')!=1:
  user['photo_credits']=max(0,user.get('photo_credits',0))+max(0,int(user.pop('avatar_credits',0)))
  user['photo_wallet_version']=1
  if user.get('avatar_job'):user.setdefault('photo_reservations',{})['avatar']={'started':user['avatar_job'].get('started',now().isoformat())}
  if not user.get('photo_trial_granted'):
   user['photo_credits']+=TRIAL_PHOTO_UNITS;user['photo_trial_granted']=True
  sub=user.get('subscription') or {}
  try:remaining=(datetime.fromisoformat(sub.get('expires_at',''))-now()).total_seconds()/86400
  except (ValueError,TypeError):remaining=0
  if sub.get('active') and remaining>0 and sub.get('level') in MONTHLY:
   grant(user,max(1,int(MONTHLY[sub['level']]*min(30,remaining)/30)),sub['expires_at'])
 user.setdefault('photo_grants',[]);user.setdefault('photo_reservations',{})
 repair_admin_subscription(user)
 user['photo_grants']=[g for g in user['photo_grants'] if g['remaining']>0 and g['expires_at']>now().isoformat()]

def grant(user,count,expires_at=None):
 if expires_at:user.setdefault('photo_grants',[]).append({'id':secrets.token_hex(8),'remaining':count,'expires_at':expires_at})
 else:user['photo_credits']=max(0,user.get('photo_credits',0))+count

def balance(user):
 ensure(user)
 return max(0,user.get('photo_credits',0))+sum(g['remaining'] for g in user['photo_grants'])

def price(user):
 world = 'realism' if user.get('world') == 'realism' else 'anime'
 return ECONOMY['styles'][world]['credits']


def frame_counts(credits):
    return {style: credits // rules["credits"] for style, rules in ECONOMY["styles"].items()}


def available(user):
 total = balance(user)
 held = sum(r.get('held_credits',0) for r in user['photo_reservations'].values())
 return int(total * CREDITS_PER_PHOTO) - held


def hold(user,key):
 cost = price(user)
 if available(user) < cost or key in user['photo_reservations']:
  return False
 user['photo_reservations'][key] = {'held_credits':cost,'started':now().isoformat()}
 return True


def reserve(user,key):
 if available(user) < CREDITS_PER_PHOTO or key in user['photo_reservations']:
  return False
 grants=sorted(user['photo_grants'],key=lambda g:g['expires_at'])
 if grants and grants[0]['remaining'] < 1:
  sources = charge(user, CREDITS_PER_PHOTO)
  user['photo_reservations'][key] = {'sources':sources,'started':now().isoformat()}
  return True
 if grants:
  source=grants[0];source['remaining']-=1
  entry={'grant_id':source['id'],'expires_at':source['expires_at']}
 elif user['photo_credits']>0:
  user['photo_credits']-=1;entry={}
 else:return False
 user['photo_reservations'][key]=dict(entry,started=now().isoformat());return True

def charge(user, credits):
 if available(user) < credits:
  raise ValueError('Insufficient photo credits')
 units = credits / CREDITS_PER_PHOTO
 spent = []
 for grant in sorted(user['photo_grants'],key=lambda g:g['expires_at']):
  take = min(units,grant['remaining'])
  if take:
   grant['remaining'] -= take
   units -= take
   spent.append({'grant_id':grant['id'],'expires_at':grant['expires_at'],'units':take})
  if not units:
   break
 if units:
  user['photo_credits'] -= units
  spent.append({'units':units})
 return spent


def finish(user,key,refund=False):
 entry=user.get('photo_reservations',{}).pop(key,None)
 if entry is None:return False
 if entry.get('held_credits'):
  if not refund:
   charge(user,entry['held_credits'])
 elif refund:
  if entry.get('portrait_credit'):
   user['portrait_credits']=user.get('portrait_credits',0)+1
  else:
   for source in entry.get('sources',[entry]):
    target=next((g for g in user.get('photo_grants',[]) if g['id']==source.get('grant_id') and g['expires_at']>now().isoformat()),None)
    amount=source.get('units',1)
    if target:
     target['remaining']+=amount
    elif source.get('grant_id') and source.get('expires_at','')>now().isoformat():
     user.setdefault('photo_grants',[]).append({'id':source['grant_id'],'remaining':amount,'expires_at':source['expires_at']})
    else:
     grant(user,amount)
 return True


def snapshot(user):
 total=balance(user)
 return {'total':total,'credits':int(total*CREDITS_PER_PHOTO),'available_credits':available(user),'price':price(user),'rates':ECONOMY['styles'],'credits_per_photo':CREDITS_PER_PHOTO,'purchased':user.get('photo_credits',0),'subscription':sum(g['remaining'] for g in user['photo_grants']),
         'expires_at':min((g['expires_at'] for g in user['photo_grants']),default=None)}


def recover(user):
 """Refund interrupted jobs once, including legacy avatar jobs without wallet escrow."""
 if user.get('avatar_job'):
  if 'avatar' not in user.get('photo_reservations',{}):
   if user.get('photo_wallet_version')==1:grant(user,1)
   else:user['avatar_credits']=int(user.get('avatar_credits',0))+1
  user.pop('avatar_job',None);user['avatar_error']='interrupted'
 for key in list(user.get('photo_reservations',{})):finish(user,key,refund=True)


def grant_subscription(user,tier,days,expires_at):
 """Called once by the shared subscription grant path, after wallet migration."""
 count=(WEEKLY if days==7 else MONTHLY).get(tier,0)
 if days not in (7,30):count=max(0,int(MONTHLY.get(tier,0)*days/30))
 if count:grant(user,count,expires_at)
 user['subscription_photo_granted_at']=now().isoformat()


def repair_admin_subscription(user):
 """One-time, bounded repair for old command grants made after wallet migration.
 Paid accounts and accounts with a surviving grant/escrow do not receive extra quota.
 """
 if not user.get('granted_sub_at') or user.get('subscription_photo_granted_at'):return
 sub=user.get('subscription') or {}
 try:remaining=(datetime.fromisoformat(sub.get('expires_at',''))-now()).total_seconds()/86400
 except (ValueError,TypeError):return
 if not sub.get('active') or remaining<=0 or sub.get('level') not in MONTHLY:return
 if not user.get('ever_subscribed') and not user.get('photo_grants') and not user.get('photo_reservations'):
  grant(user,max(1,int(MONTHLY[sub['level']]*min(30,remaining)/30)),sub['expires_at'])
 user['subscription_photo_granted_at']=now().isoformat()


def reserve_portrait(user):
 ensure(user)
 if 'avatar' in user['photo_reservations']:return False
 if user.get('portrait_credits',0)<=0:return hold(user,'avatar')
 user['portrait_credits']-=1
 user['photo_reservations']['avatar']={'portrait_credit':True,'started':now().isoformat()}
 return True
