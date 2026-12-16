"""Problembo image-gen contract: https://problembo.com/docs/dev ."""
import asyncio
import os
from decimal import Decimal
import httpx
import profile_options
from generation_config import MODELS
from compliance_guard import POLICY
from photo_wallet import ECONOMY

BASE_URL = os.getenv('PROBLEMBO_BASE_URL', 'https://problembo.com/apis/v1/client').rstrip('/')
MODEL = 'animake-v1.1'
REAL_MODEL = 'velvet-render-v5'
MALE_ANIME_MODEL = 'rev'

class ProviderError(RuntimeError):
    def __init__(self,code,phase='generation'):
        self.code=str(code)[:80];self.phase=phase;super().__init__(self.code)

def error_code(exc):
    if isinstance(exc,ProviderError):return exc.code
    if isinstance(exc,(TimeoutError,httpx.TimeoutException)):return 'timeout'
    response=getattr(exc,'response',None)
    if response is not None:
        return {401:'authorization',403:'access_denied',429:'rate_limit',400:'invalid_request'}.get(response.status_code,'http_'+str(response.status_code))
    if isinstance(exc,httpx.RequestError):return 'network'
    if isinstance(exc,(ValueError,KeyError)):return 'invalid_response'
    return 'generation_failed'


# Exact IDs from Problembo's image-gen catalog. All accept vertical portraits.
NANO = 'nano-banana-2-generate'
IMAGE_2 = 'openai-gpt-image-2-generate'
PORTRAIT_MODELS = MODELS['image']['tiers']
NO_NEGATIVE_PROMPT = {
    'animake-v1.1', 'studio-vision-3.6', 'image-gpt-v3-generate',
    'openai-gpt-image-2-generate', 'nano-banana-2-generate',
}
PORTRAIT_CHOICES = frozenset(MODELS['image']['models']) & (NO_NEGATIVE_PROMPT - {'studio-vision-3.6'})
if any(model not in PORTRAIT_CHOICES for group in PORTRAIT_MODELS.values() for model in group.values()):
    raise ValueError('Unsupported portrait model in a subscription tier')
FIXED_RESOLUTION = {'image-gpt-v3-generate': '1K', 'animake-v1.1': '1K', NANO: '1K', IMAGE_2: '1K'}


def model_for(world=None, gender=None, level=None):
    group = 'real' if world == 'realism' else 'male_anime' if gender == 'male' else 'anime'
    tier = level if level in PORTRAIT_MODELS else 'standard'
    prefix = f'PROBLEMBO_{tier.upper()}'
    configured = os.getenv(f'{prefix}_{group.upper()}_MODEL_ID', '').strip()
    return configured or PORTRAIT_MODELS[tier][group]


def token():
    return os.getenv('PROBLEMBO_API_TOKEN') or os.getenv('PROBLEMBO_API_KEY') or os.getenv('PROBLEMBO_TOKEN')


def negative_identity(gender=None,appearance=None,race=None):
    words=['child','minor','nudity','explicit sexual content','gore','low quality','multiple people','two people','couple','split screen','collage','duplicate person','camera device','tripod','camera lens in frame','picture in picture','inset portrait','contact sheet','headshot inset','corner face overlay','extra portrait','character reference sheet','multiple panels','photo border','portrait and body side by side','text','watermark','logo']
    if gender=='male':words+=['woman','girl','female','feminine breasts']
    elif gender=='female':words+=['man','boy','male','beard']
    kind=profile_options.race_kind(race)
    if kind=='mechanical':words+=['human skin','human face','human hair']
    elif kind in ('furry','scaled'):words+=['human face','bare human skin','human wearing animal ears','costume mask','quadruped','pet']
    elif kind=='alien':words+=['ordinary human face','human ears']
    hair=(appearance or {}).get('hair_color') if kind!='mechanical' else None
    colors={'silver':'white silver hair','black':'black hair','brown':'brown hair','red':'red auburn hair','pink':'pink hair','blue':'blue hair','purple':'purple hair','blonde':'blond hair'}
    if hair in colors:words += [value for key,value in colors.items() if key!=hair]
    return ', '.join(words)


def material_negative(prompt):
 text=prompt.lower()
 if 'rain-soaked' in text:return ', latex, rubber, latex catsuit, glossy rubber suit, transparent skin exposure'
 if 'latex' in text:return ', oversized clothes, baggy jumpsuit, loose fabric, cotton catsuit'
 return ''


def image_payload(prompt, *, world=None, gender=None, appearance=None, race=None, level=None, model_id=None, exclusions=()):
    if model_id is not None and model_id not in PORTRAIT_CHOICES:
        raise ValueError('Unsupported portrait model')
    model = model_id or model_for(world, gender, level)
    if profile_options.race_kind(race) != 'humanoid':
        prefix = f'solo, adult {profile_options.photo_subject(race, gender)}, age 25+, {profile_options.RACE_FACTS[race]}. '
    elif gender == 'male':
        prefix = 'solo adult man, age 25+, 1boy, male. ' if world != 'realism' else 'solo adult man, age 25+. '
    elif gender == 'female':
        prefix = 'solo adult woman, age 25+, 1girl. ' if world != 'realism' else 'solo adult woman, age 25+. '
    else:
        prefix = 'solo adult character, age 25+. '
    payload = {'modelId': model, 'prompt': prefix + prompt, 'aspectRatio': 'VERTICAL', 'imageCount': 1}
    options = MODELS['image']['models'].get(model, {})
    if model in NO_NEGATIVE_PROMPT or options.get('negative_prompt') is False:
        payload['prompt'] = prefix + 'A single fully clothed adult in a non-explicit portrait. ' + prompt
    else:
        payload['negativePrompt'] = negative_identity(gender, appearance, race) + material_negative(prompt)
    supported = set(POLICY['negative_options'].values())
    filtered = [item for item in exclusions if isinstance(item,str) and item in supported]
    if filtered:
        if 'negativePrompt' in payload:
            payload['negativePrompt'] += ', ' + ', '.join(filtered)
        else:
            payload['prompt'] += ' Keep the image clean and omit: ' + ', '.join(filtered) + '.'
    payload['resolution'] = ECONOMY['resolution']
    return payload


async def portrait_quotes(*, model_id=None):
    """Get account-specific image costs in USD without creating tasks."""
    key = token()
    if not key:
        raise RuntimeError('Problembo token missing')
    unique = {}
    for tier in PORTRAIT_MODELS:
        for world, gender in (('anime', 'female'), ('anime', 'male'), ('realism', 'female')):
            payload = image_payload('Neutral portrait in an everyday shirt.', world=world, gender=gender, level=tier, model_id=model_id)
            unique.setdefault(payload['modelId'], payload)

    semaphore = asyncio.Semaphore(3)
    async with httpx.AsyncClient(timeout=10, headers={'Authorization': 'Bearer ' + key}) as client:
        async def quote(model, payload):
            async with semaphore:
                try:
                    response = await client.post(BASE_URL + '/image-gen/quote', json=payload)
                    response.raise_for_status()
                    price = Decimal(str(response.json()['priceUsd']))
                    return model, price if price.is_finite() and price >= 0 else None
                except (httpx.HTTPError, KeyError, ValueError, ArithmeticError):
                    return model, None
        return dict(await asyncio.gather(*(quote(model, payload) for model, payload in unique.items())))


async def generate(prompt, *, world=None, gender=None, appearance=None, race=None, level=None, model_id=None, exclusions=()):
    if not token():
        raise RuntimeError('Problembo token missing')
    payload = image_payload(prompt, world=world, gender=gender, appearance=appearance, race=race, level=level, model_id=model_id, exclusions=exclusions)
    headers = {'Authorization': 'Bearer ' + token()}
    async with httpx.AsyncClient(timeout=25) as client:
        response = await client.post(BASE_URL + '/image-gen/tasks', headers=headers, json=payload)
        response.raise_for_status()
        task_id = response.json()['taskId']
        for _ in range(80):
            await asyncio.sleep(3)
            response = await client.get(BASE_URL + '/tasks/' + task_id, headers=headers)
            response.raise_for_status()
            task = response.json()
            if task.get('ready'):
                if task.get('status') != 'END_SUCCESS':
                    raise ProviderError((task.get('error') or {}).get('key') or task.get('status') or 'generation_failed')
                url = task['result']['taskResult'][0]['url']
                async with client.stream('GET', url) as image:
                    image.raise_for_status()
                    raw = bytearray()
                    async for part in image.aiter_bytes():
                        raw.extend(part)
                        if len(raw) > 12 * 1024 * 1024:
                            raise RuntimeError('Image too large')
                raw = bytes(raw)
                ext = 'jpg' if raw.startswith(b'\xff\xd8\xff') else 'png' if raw.startswith(b'\x89PNG\r\n\x1a\n') else 'webp' if raw[:4] == b'RIFF' and raw[8:12] == b'WEBP' else None
                if not ext:
                    raise ProviderError('invalid_image','download')
                return raw, ext
        raise TimeoutError('Image generation timed out')


async def edit(prompt, references):
    """Two ordered identity references; the image-edit contract accepts public HTTPS URLs.

    This is deliberately separate from the solo image-gen payload, whose negative
    prompt forbids couples. The default editor is documented as multi-reference.
    """
    if not token():raise RuntimeError('Problembo token missing')
    if len(references)!=2 or any(not isinstance(url,str) or not url.startswith('https://') for url in references):
        raise ValueError('Two HTTPS references required')
    headers={'Authorization':'Bearer '+token()}
    async with httpx.AsyncClient(timeout=25) as client:
        response=await client.post(BASE_URL+'/image-edit/tasks',headers=headers,json={
            'modelId':os.getenv('PROBLEMBO_COUPLE_MODEL_ID','image-gpt-v3.6'),
            'prompt':prompt,'sourceImageFileIds':references,'imageCount':1})
        response.raise_for_status()
        task_id=response.json()['taskId']
        for _ in range(100):
            await asyncio.sleep(3)
            response=await client.get(BASE_URL+'/tasks/'+task_id,headers=headers)
            response.raise_for_status();task=response.json()
            if not task.get('ready'):continue
            if task.get('status')!='END_SUCCESS':raise RuntimeError('Image editing failed')
            url=task['result']['taskResult'][0]['url']
            async with client.stream('GET',url) as image:
                image.raise_for_status();raw=bytearray()
                async for part in image.aiter_bytes():
                    raw.extend(part)
                    if len(raw)>12*1024*1024:raise RuntimeError('Image too large')
            raw=bytes(raw)
            ext='jpg' if raw.startswith(b'\xff\xd8\xff') else 'png' if raw.startswith(b'\x89PNG\r\n\x1a\n') else 'webp' if raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' else None
            if not ext:raise ProviderError('invalid_image','download')
            return raw,ext
        raise TimeoutError('Image editing timed out')
