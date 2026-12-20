"""Recent-dialogue photo planning: preserve safe pose, perspective, identity and clothes."""
import profile_options,scene_photos,fandom_catalog

def recent(user):
 return [{'role':m['role'],'text':str(m.get('content',''))[:500]} for m in user.get('history',[]) if m.get('role') in ('user','assistant') and m.get('content') and not m.get('card') and not m.get('photo') and str(m['content']).strip()!='📷'][-4:]
def instruction(user,level,appearance,pov_tags='', *, character_level=1):
 return (scene_photos.INSTRUCTION+' Selected appearance overrides older descriptions: '+appearance+'. Clothing must remain '+profile_options.clothing_facts(user,level)+'. '+scene_photos.stage_guidance(character_level))
def render_prompt(user,appearance,raw,context,level, *, character_level=1):
 return scene_photos.portrait_prompt(appearance,user.get('gender'),raw,world=user.get('world'),outfit=profile_options.clothing_facts(user,level),race=user.get('race'),context=context,allow_romance=not fandom_catalog.family_friendly(user),level=character_level)
def avatar_prompt(user,appearance,context,level):
 world='natural realistic character image' if user.get('world')=='realism' else 'highly detailed anime illustration'
 return (world+'. Exactly one adult '+profile_options.photo_subject(user.get('race','human'),user.get('gender'))+', age 25+. Complete full-length character, head and shoes fully visible, generous margins. Selected appearance: '+appearance+'. '+profile_options.clothing_facts(user,level)+'. '+context+
 '. Non-explicit fashion scene in one continuous uninterrupted composition. Depict this character exactly once, face and body in the same scene.')

def onboarding_avatar_prompt(user, appearance):
    style = ('natural smartphone selfie, realistic skin texture' if user.get('world') == 'realism'
             else 'polished anime profile portrait with natural selfie framing')
    subject = profile_options.photo_subject(user.get('race', 'human'), user.get('gender'))
    return (
        f'{style}. One fictional adult {subject}, age 25 or older. {appearance}. '
        'Preserve the selected facial features, hair color, hairstyle, eye color and skin tone. '
        'Centered square headshot, face clearly visible from forehead to chin, eyes looking toward the camera, '
        'gentle natural lighting, soft neutral background, casually dressed, no text or logos.'
    )
