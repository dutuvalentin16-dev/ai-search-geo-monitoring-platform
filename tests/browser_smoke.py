from pathlib import Path
import os
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]

def main():
 artifacts=ROOT/'artifacts';artifacts.mkdir(exist_ok=True)
 with sync_playwright() as p:
  options={}
  if os.environ.get('CHROMIUM_PATH'):options['executable_path']=os.environ['CHROMIUM_PATH']
  browser=p.chromium.launch(**options)
  for w,h,name in [(1440,1000,'desktop'),(390,844,'mobile')]:
   page=browser.new_page(viewport={'width':w,'height':h},color_scheme='light',accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://fonts.googleapis.com/**',lambda r:r.abort())
   page.set_content((ROOT/'docs/index.html').read_text(encoding='utf-8'),wait_until='domcontentloaded');expect(page.locator('#quality')).to_have_text('✓ Verified snapshot');expect(page.locator('#kpis .card')).to_have_count(4)
   for theme in ['light','dark']:
    if theme=='dark':page.locator('#theme').click()
    expect(page.locator('html')).to_have_attribute('data-theme',theme);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');page.screenshot(path=str(artifacts/f'{name}-{theme}.png'),full_page=True)
   page.locator('#engine').select_option('Gemini');expect(page.locator('#scope')).to_contain_text('720');page.locator('#period').select_option('first');expect(page.locator('#scope')).to_contain_text('360');page.locator('#reset').click()
   page.locator('nav a[href="#prompts"]').click();page.locator('#search').fill('R00001');expect(page.locator('#obs-results tbody tr')).to_have_count(1);page.locator('[data-id="R00001"]').click();expect(page.locator('#obs-detail')).to_contain_text('Evidence · R00001')
   with page.expect_download() as download:page.locator('#export-obs').click()
   assert 'R00001' in Path(download.value.path()).read_text() and 'R00002' not in Path(download.value.path()).read_text()
   page.locator('nav a[href="#gsc"]').click();expect(page.locator('#engine')).to_be_disabled();page.locator('#dimension').select_option('page');expect(page.locator('#content tbody tr')).to_have_count(8);page.locator('#surface').select_option('discover_ai');expect(page.locator('#dimension option[value=device]')).to_be_disabled()
   with page.expect_download() as download:page.locator('#export-gsc').click()
   assert download.value.suggested_filename=='gsc-discover_ai-page.csv';page.screenshot(path=str(artifacts/f'{name}-gsc.png'),full_page=True)
   for route in ['competitors','citations','groups','referrals','opportunities','quality','guide']:
    page.locator(f'nav a[href="#{route}"]').click();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');expect(page.locator('#content .panel').first).to_be_visible()
    if route=='quality':expect(page.locator('.check-row .ok')).to_have_count(8)
    if route=='opportunities':page.screenshot(path=str(artifacts/f'{name}-opportunities.png'),full_page=True)
   assert not errors,errors;page.close()
  browser.close()
 print('Chromium desktop/mobile acceptance passed')
if __name__=='__main__':main()
