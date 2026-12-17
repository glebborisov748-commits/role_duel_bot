"""Farm, simple photo preview, editable photo reference and hidden collection in Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE='http://127.0.0.1:8901';ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 def control(**kw):return p.request.post(BASE+'/audit/control',data={'mode':'chat',**kw}).json()
 control(farm_full_fixture=True)
 p.goto(BASE+'/work?game=farm')
 p.locator('.garden-album summary').click()
 assert '0/10' in p.locator('.garden-album summary').inner_text()
 assert p.locator('.garden-album li').count()==10
 assert not p.locator('.fertilizer-dock').count()
 p.locator('.farm-plot[data-slot="0"]').click()
 p.wait_for_function("document.querySelector('.garden-album summary').textContent.includes('1/10')")
 assert 'Тыква' in p.locator('.garden-album .is-collected').inner_text()
 assert p.locator('.garden-album').evaluate('(e)=>e.open')
 p.reload()
 p.locator('.garden-album summary').click()
 assert 'Тыква' in p.locator('.garden-album .is-collected').inner_text()
 for width in (320,390,430):
  p.set_viewport_size({'width':width,'height':844});control(avatar_pending=True);p.goto(BASE+'/shop?wardrobe=1');p.wait_for_selector('.wardrobe-photo');assert p.locator('#wardrobe-generate').is_disabled();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  control(avatar_ready=True);p.wait_for_selector('.wardrobe-result',timeout=6000);p.wait_for_function("document.querySelector('.wardrobe-result').naturalWidth>0");assert '1 фото' in p.locator('#wardrobe-generate').inner_text();p.wait_for_timeout(1900)
  if width==390:p.locator('.wardrobe-photo').screenshot(path='/tmp/remaining-stage.png')
 control();p.goto(BASE+'/app');p.wait_for_selector('#nav');p.evaluate("window.rdOpenTab('profile')");p.wait_for_selector('.photo-reference-button:not(:disabled)')
 with p.expect_file_chooser() as chooser:p.locator('.photo-reference-button').click()
 chooser.value.set_files(str(ROOT/'assets/fitting_catalog_female___base__.webp'));p.wait_for_selector('#photo-reference-description');p.locator('#photo-reference-description').fill('Короткая стрижка и светлые глаза.');p.locator('#apply-photo-reference').click();p.wait_for_selector('#sheet.on',state='detached');report=p.request.get(BASE+'/audit/report').json();assert report['app']['character']['photo_reference_description']=='Короткая стрижка и светлые глаза.';assert report['app']['stats']['bucks']==100000;assert report['photos']==1;assert not report['avatar']
 control(level=9,inventory={});p.goto(BASE+'/shop?wardrobe=1');p.wait_for_selector('#tabs');assert not p.locator('.collection-favorite').count();assert not p.get_by_role('button',name='🔞 Игрушки 18+',exact=True).count();assert not errors,errors
 b.close();print('Remaining browser: persistent harvest album; 320/390/430 photo pending/result; real file selection + editable extraction without photo spend; collection hidden passed')
