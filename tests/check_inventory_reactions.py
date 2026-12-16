"""Mobile UI checks against serve_repair_audit.py only. Intercept gift submissions."""
import os
from playwright.sync_api import sync_playwright

base = 'http://127.0.0.1:' + os.getenv('AUDIT_PORT', '8901')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':320,'height':720}, has_touch=True, is_mobile=True)
    errors, gifts = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))

    def inject(route):
        response = route.fetch()
        html = response.text().replace('function openPurchases(){',
            'window.audit={render,openInventory,get:()=>state};function openPurchases(){')
        route.fulfill(response=response, body=html)

    def send(route):
        gifts.append(route.request.post_data_json)
        route.fulfill(json={'ok': True})

    page.route('**/app', inject)
    page.route('**/api/app/gift', send)
    assert page.request.post(base+'/audit/control', data={'mode':'chat'}).ok
    page.goto(base+'/app')
    page.wait_for_selector('#input')
    for width in (320,390,430):
        page.set_viewport_size({'width':width,'height':720})
        for mode in ('chat','meeting'):
            page.evaluate("""mode=>{
              const s=audit.get();
              s.conversation={mode,label:'Музей',location:'museum',background:'/assets/location_museum.webp'};
              s.messages=['Рил','Я','О','Да'].map((text,i)=>({text,id:'check'+i,
                role:i%2?'assistant':'user',reaction:'😂',user_reaction:i>1?'❤️':null}));
              audit.render();
            }""",mode)
            page.wait_for_timeout(800)
            checks=page.evaluate("""()=>Array.from(document.querySelectorAll('#msgs .has-reactions'),w=>{
              const bar=w.querySelector('.message-reactions').getBoundingClientRect();
              const bubble=w.querySelector('.bub').getBoundingClientRect();
              const bounds=document.getElementById('msgs').getBoundingClientRect();
              return [bar.left>=bounds.left && bar.right<=bounds.right,
                w.closest('.me')?bar.right<=bubble.right:bar.left>=bubble.left,
                Array.from(w.querySelector('.message-reactions').children).every(e=>{
                  const r=e.getBoundingClientRect();
                  return r.left>=bar.left-1 && r.right<=bar.right+1;
                })];
            })""")
            assert len(checks)==4 and all(all(c) for c in checks), (width,mode,checks)
    page.set_viewport_size({'width':320,'height':640})
    for note in ('Для тебя',''):
        page.evaluate("""()=>{
          const s=audit.get();
          s.gift_inventory=[{name:'Цветы',key:'flowers',count:2},{name:'Духи',key:'perfume',count:1}];
          s.travel_tickets=[{key:'museum',label:'Музей',count:1}];
          audit.openInventory();
        }""")
        assert not page.locator('.inventory-go').count()
        page.locator('.inventory-item').first.tap()
        page.locator('.inventory-note').fill(note)
        page.locator('.inventory-back').tap()
        page.locator('.inventory-item').last.tap()
        assert page.locator('.inventory-note').input_value()==''
        page.locator('.inventory-back').tap()
        page.locator('.inventory-item').first.tap()
        assert page.locator('.inventory-note').input_value()==note
        assert page.locator('.inventory-panel').evaluate('e=>e.scrollWidth<=e.clientWidth')
        page.locator('.inventory-go').tap()
        page.wait_for_selector('#sheet.on',state='hidden')
        assert gifts[-1]=={'item':'flowers','note':note}
    assert len(gifts)==2 and not errors, (gifts,errors)
    browser.close()
    print('Reaction bounds and inventory passed')
