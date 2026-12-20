"""Private Telegram dispatcher, persistent owner settings and mocked ordinary generation."""
import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
workspace = tempfile.TemporaryDirectory()
os.environ.update(BOT_TOKEN='123456:TEST_ONLY',PROVOD_API_KEY='mock',DATA_DIR=workspace.name)
import app
import generation_style as gs
from aiogram.types import Update


async def run():
    owner = app.MAIN_ADMIN_ID
    replies = []
    async def request(bot, method, **kwargs):
        replies.append(method.text)
        return True
    async def send(text, uid=owner, group=False, reply=None):
        msg = dict(message_id=7,date=int(time.time()),text=text,
                   chat=dict(id=-100123 if group else uid,type='supergroup' if group else 'private'))
        msg['from'] = dict(id=uid,first_name='Test',is_bot=False)
        if reply is not None:
            msg['reply_to_message'] = dict(msg,text=reply,message_id=6)
        replies.clear()
        await app.dp.feed_update(app.bot,Update.model_validate(dict(update_id=1,message=msg)))
        return ''.join(replies)

    data = app.user_data
    def saved():
        return json.loads(Path(app.DATA_FILE).read_text())['__settings__'].get(gs.KEY,{})
    app.bot.session.make_request=request
    app.ai_model_catalog=AsyncMock(return_value=[dict(id='text-1'),dict(id='off',available=False),
                                               dict(id='not-text',text_output=False)])
    for key in ('set_text_prompt','set_image_prompt','show_prompts','reset_prompts','image_model','text_model'):
        assert not await send('/'+key,uid=app.ADMIN_IDS[1])
        assert not await send('/'+key,group=True)
    assert not app.ai_model_catalog.await_count
    assert gs.KEY not in data['__settings__']
    assert 'animake-v1.1' in await send('/image_model')
    models = await send('/text_model')
    assert 'text-1' in models and 'not-text' not in models
    await send('/text_model text-1')
    await send('/image_model animake-v1.1')
    before=saved()
    await send('/text_model off')
    await send('/image_model invalid')
    assert saved()==before==dict(text_model='text-1',image_model='animake-v1.1')
    slots = '{level}|{privacy}|{location}|{scene}'
    text='  Тон {style}\n{char_name} — {char_desc}. {user_name}\n{memory}\n{history}\n'+slots+'\n{raw_prompt}  '
    image='  Мягкий свет.\n'+slots+'\n{raw_prompt}  '
    await send('/set_text_prompt')
    await send(text)
    await send('/set_image_prompt',reply=image)
    assert saved()['text']==text and saved()['image']==image
    app.user_data=app.load_data()
    show=await send('/show_prompts')
    assert text in show and image in show and gs.MANDATORY_BASE['text'] in show
    await send('/set_text_prompt',reply='   ')
    await send('/set_image_prompt')
    await send('/cancel_prompt')
    assert not app._prompt_waiting and saved()['text']==text
    with patch.object(app,'save_data',side_effect=OSError('/private/key')):
        assert '/private' not in await send('/reset_prompts')
        assert gs.read(app.user_data['__settings__'])==saved()
    assert gs.render('{user_name} {other} 100% {style.upper}',{'user_name':'{style}'})=='{style} {other} 100% {style.upper}'
    for bad in (None, SimpleNamespace(choices=[]),SimpleNamespace(choices=[None])):
        try:
            gs.response_text(bad)
            raise AssertionError('malformed response accepted')
        except ValueError:
            pass
    calls=[]
    def provider(*args,**kwargs):
        calls.append(kwargs)
        value='Эм… я… ну… привет' if 'chat_plan_model' in kwargs else '{"allowed":true,"setting":"studio","lighting":"soft"}'
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=value))])
    app.call_ai=provider
    user=app.get_user(901)
    deadline = int(time.time()) + 600
    user.update(personality_ready=True,gender='female',world='anime',char_name='Аля',player_name='Саша',
                lang='ru',style='warm',history=[dict(role='user',content='Привет, как дела?')],
                xp=app.LEVEL_XP_THRESHOLD[4],chat_location='restaurant',meeting_until=deadline)
    await app.ai_chat_answer(user)
    assert calls[-1]['chat_plan_model']=='text-1'
    system=calls[-1]['messages'][0]['content']
    assert 'Не имитируй заикание' not in system and 'не ставь многоточия' not in system
    expected = dict(privacy='semi_private', location='restaurant', scene='live', meeting_until=deadline)
    context = json.loads(system.split('Текущий контекст сцены: ', 1)[1].splitlines()[0])
    assert context == {'level': 4, **expected}
    assert app.chat_context.generation_scene(dict(user, chat_location='visit'))['privacy'] == 'private'
    assert app.chat_context.generation_scene(dict(user, chat_location='park'))['privacy'] == 'public'
    assert app.chat_context.generation_scene(dict(user, illness='cold')) == {
        'scene': 'phone', 'location': None, 'privacy': 'public', 'meeting_until': None}
    assert app.chat_context.generation_scene(dict(user, journey={'destination':'visit'})) == {
        'scene': 'live', 'location': None, 'privacy': 'public', 'meeting_until': None}
    assert user['history'][-1]['content']=='Эм… я… ну… привет'
    last=calls[-1]['messages'][-1]
    assert last['role']=='user' and 'Тон warm' not in system
    assert 'Тон warm\nАля' in last['content'] and 'Саша' in last['content'] and 'Привет, как дела?' in last['content']
    assert '4|semi_private|restaurant|live' in last['content']
    app.photo_generation.generate=AsyncMock(return_value=(b'fake','jpg'))
    app.photo_generation.token=lambda:'mock'
    app.photo_wallet.grant(user,2)
    await app.app_photo_generate(901,user,'Портрет')
    frame = calls[-1]['messages'][-1]['content']
    payload = json.loads(frame.splitlines()[0])
    assert payload == {'conversation': app.photo_context.recent(user), 'request': 'Портрет',
                       'character_level': 4, **expected}
    assert frame.endswith('Мягкий свет.\n4|semi_private|restaurant|live\nПортрет  ')
    assert app.photo_generation.generate.call_args.kwargs['model_id']=='animake-v1.1'
    image_prompt = app.photo_generation.generate.call_args.args[0]
    assert 'Мягкий свет.' not in image_prompt
    assert image_prompt.endswith(gs.FIXED_RULES['image'])
    payload=app.photo_generation.image_payload('shirt', world='realism',model_id='animake-v1.1')
    assert payload['modelId']=='animake-v1.1' and payload['imageCount']==1
    user['avatar_job']={'id':'test'}
    await app.generate_profile_avatar(user,'test')
    assert app.photo_generation.generate.await_count==2
    assert calls[-1]['messages'][-1]['content'].endswith('Мягкий свет.\n4|semi_private|restaurant|live\nProfile portrait  ')
    assert app.photo_generation.generate.call_args.kwargs['model_id']=='animake-v1.1'
    await send('/reset_prompts')
    assert saved()==before
    assert 'Не имитируй заикание' in app.build_prompt(user)
    await send('/image_model reset')
    await send('/text_model reset')
    assert saved()=={}
    fixed = '  Допускается мягкий свет.\nБез резкого бокового света.  '
    assert 'config/fixed_rules.json' in await send('/set_fixed_rules image',reply=fixed)
    assert 'fixed_image' not in saved()
    display = await send('/show_fixed_rules')
    for rule in gs.FIXED_RULES.values():
        assert rule in display
    await send('/reset_prompts')
    assert 'fixed_image' not in saved()
    report=await send('/show_prompts')
    for key in ('text','image'):
        assert gs.MANDATORY_BASE[key] in report and gs.FIXED_RULES[key] in report
    assert 'grok-4.5 · 8 в день, затем deepseek-v4.1-flash' in report
    assert 'grok-4.5 · 10 в день, затем deepseek-v4-pro' in report
    offers = {item['payload']: item['perks'] for item in app.app_sub_offers(user)}
    assert any('до 8 запросов в день' in perk for perk in offers['subscribe_super'])
    assert any('до 10 запросов в день' in perk for perk in offers['subscribe_elite'])
    assert 'openai-gpt-image-2-generate' in report
    for kind in ('text', 'image'):
        assert gs.assemble(kind,'base',None,{},[],'').count(gs.FIXED_RULES[kind]) == 1
    assert gs.FIXED_RULES['text'] in last['content']
    assert gs.FIXED_RULES['image'] in calls[-1]['messages'][-1]['content']
    app.photo_wallet.grant(user, 2)
    await app.app_photo_generate(901, user, 'Портрет у окна с мягким светом', mode='description')
    description_frame = json.loads(calls[-1]['messages'][-1]['content'].splitlines()[0])
    assert description_frame['conversation'] == []
    assert description_frame['request'] == 'Портрет у окна с мягким светом'
    assert app.photo_generation.generate.await_count == 3
    print('Private owner commands, JSON persistence, chat and portrait routing passed')


asyncio.run(run())
