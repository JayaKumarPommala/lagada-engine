"""Real Chromium checks against generated Python records. Run after scripts/build.py."""
import csv,json,sys,subprocess,time,logging
from fractions import Fraction as F
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import lagadha
import lagadha_rules as rules
from lagadha_logging import configure_logging,get_logger,emit
configure_logging();log=get_logger('browser')
server=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','--directory',str(root/'public')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    import urllib.request
    for i in range(50):
        try:
            urllib.request.urlopen('http://127.0.0.1:8765/docs/',timeout=1).close()
            break
        except OSError: time.sleep(.1)
    expected=[]
    for d in range(7320):
        s=lagadha.state(d)
        expected.append([str(s['yuga']+1),s['day_in_yuga'],s['ayana'],s['rtu'],s['amanta'],s['paksha'],str(s['tithi']),s['tithi_fraction'],str(s['half_tithi_index']),s['moon_nak'],s['sun_nak'],s['elongation_deg']+'°',s['daylight_muhurta']])
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':900})
        errors=[];failed_requests=[]
        page.on('response',lambda r:failed_requests.append(r.status) if r.url.startswith('http://127.0.0.1:8765/') and r.status>=400 else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8765/docs/')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('main > section:visible').count()==1
        assert page.locator('#overview').is_visible()
        page.locator('#atlas-nav a[data-section="wheel"]').click()
        expect(page.locator('#wheel')).to_be_visible()
        assert page.locator('#overview').is_hidden()
        expect(page.locator('#atlas-nav a[data-section="wheel"]')).to_have_attribute('aria-current','page')
        # React expand/collapse and menu search.
        page.get_by_role('button',name='Collapse all',exact=True).click()
        expect(page.locator('#atlas-nav a[data-section="wheel"]')).to_be_hidden()
        page.get_by_role('button',name='Expand all',exact=True).click()
        expect(page.locator('#atlas-nav a[data-section="wheel"]')).to_be_visible()
        page.locator('#nav-search').fill('Apollo')
        expect(page.locator('#atlas-nav a[href="#apollo-bidirectional"]')).to_be_visible()
        page.locator('#nav-search').fill('')
        page.locator('#sidebar-width-toggle').click()
        expect(page.locator('#atlas-nav')).to_be_hidden()
        page.locator('#sidebar-width-toggle').click()
        expect(page.locator('#atlas-nav')).to_be_visible()
        # Exercise the actual UI update callback for every day, then compare rendered table cells.
        actual=page.evaluate("""() => {const result=[]; for(let d=0;d<7320;d++){const x=document.getElementById('day');x.value=String(d);x.dispatchEvent(new Event('input'));result.push([...document.querySelectorAll('#state tr td')].map(e=>e.textContent));}return result}""")
        for d,(a,e) in enumerate(zip(actual,expected)):
            assert a==e,(d,a,e)
        assert len(actual)==len(expected)
        emit(log,logging.INFO,'browser.calendar_parity.passed',states=len(actual),fields_per_state=13)
        old=page.locator('#state').inner_text()
        page.locator('#day').fill('')
        assert page.locator('#day-validation').inner_text()
        assert page.locator('#state').inner_text()==old
        page.locator('#day').fill('7320')
        assert page.locator('#day-validation').inner_text()
        page.locator('#day').fill('183')
        assert not page.locator('#day-validation').inner_text()
        parsed=page.evaluate('''() => parseCSV('a,b\\n"a,b","c""d"\\n')''')
        assert parsed==[['a','b'],['a,b','c"d']]
        page.locator('#atlas-nav a[data-section="files"]').click()
        page.locator('#dataset').select_option('four_yuga_daily.csv')
        page.locator('#load').click()
        page.wait_for_function("document.getElementById('status').textContent.includes('7320 rows')")
        assert page.locator('#preview tr').count()==101
        page.locator('#atlas-nav a[data-section="difficult-readings"]').click()
        assert page.locator('#quarter-table tbody tr').count()==4
        q=rules.y14_quarter_table()[1:]
        from math import floor
        def mixed(v):
            v=F(v); return str(floor(v))+{F(0):'',F(1,4):'¼',F(1,2):'½',F(3,4):'¾'}[v%1]
        quarter_expected=[[str(x['P']),mixed(lagadha.event('parvan',x['P'])),str(x['day_parts']),mixed(x['elapsed_lunar_sectors']),str(x['lunar_parts'])] for x in q]
        assert page.locator('#quarter-table tbody tr').evaluate_all("(rows)=>rows.map(r=>[...r.cells].map(c=>c.textContent))")==quarter_expected
        # Check chart selectors and rendered sequence against Python.
        page.locator('#atlas-nav a[data-section="javadi-visuva"]').click()
        for j in range(1,28):
            page.locator('#javadi-index').evaluate("(e,j)=>{e.value=j;e.dispatchEvent(new Event('input'))}",j)
            assert page.locator('#javadi-value').inner_text()==str(j)
        assert page.locator('#visuva-table tr').count()==11
        page.locator('#atlas-nav a[data-section="difficult-readings"]').click()
        # Full-page width and table containment at desktop and mobile sizes.
        for width in (1440,768,390):
            page.set_viewport_size({'width':width,'height':900})
            box=page.locator('#y14-quarter').bounding_box()
            assert box['x']>=0 and box['x']+box['width']<=width+1,(width,box)
            assert page.locator('#quarter-table').evaluate("(e)=>e.parentElement.scrollWidth>=e.scrollWidth")
        # Verify mobile menu, selected content, deep links, and browser history.
        assert page.locator('#menu-toggle').is_visible()
        expect(page.locator('#atlas-nav')).to_be_hidden()
        page.locator('#menu-toggle').click()
        expect(page.locator('#atlas-nav')).to_be_visible()
        page.locator('#atlas-nav a[data-section="observations"]').click()
        expect(page.locator('#observations')).to_be_visible()
        assert page.locator('#atlas-nav').is_hidden()
        expect(page.locator('#menu-toggle')).to_have_attribute('aria-expanded','false')
        page.set_viewport_size({'width':1440,'height':900})
        # R34 external evidence worksheet uses the same outcome as the Python predicate.
        page.locator('#obs-sun').fill('2025-01-29T07:11:00+05:30')
        page.locator('#obs-moon').fill('2025-01-29T07:14:00+05:30')
        page.locator('#obs-tithi').fill('30')
        page.locator('#obs-tol').fill('10')
        page.locator('#obs-run').click()
        assert 'fails caturdashi' in page.locator('#obs-result').inner_text()
        page.locator('#obs-tithi').fill('29')
        page.locator('#obs-tol').fill('')
        page.locator('#obs-run').click()
        assert 'after sunrise tolerance unspecified' in page.locator('#obs-result').inner_text()
        page.locator('#obs-sun').fill('2025-02-30T07:11:00+05:30')
        page.locator('#obs-run').click()
        assert 'Invalid input' in page.locator('#obs-result').inner_text()
        diag=page.evaluate('window.LagadhaDiagnostics.entries()')
        assert any(x['event']=='calendar.invalid_day' for x in diag)
        assert any(x['event']=='observation.invalid_input' for x in diag)
        assert not any(x['level']=='error' for x in diag),diag
        page.locator('#atlas-nav a[data-section="corpus"]').click()
        page.locator('#verse-filter').fill('Y14')
        assert page.locator('#verse-count').inner_text().endswith('of 81 records')
        # Every menu item must resolve to exactly one visible panel.
        for section in page.locator('#atlas-nav [data-section]').evaluate_all('(es)=>es.map(e=>e.dataset.section)'):
            page.locator(f'#atlas-nav a[data-section="{section}"]').click()
            expect(page.locator(f'#{section}')).to_be_visible()
            assert page.locator('main > section:visible').count()==1,section
        page.goto('http://127.0.0.1:8765/docs/#capability-boundary')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        expect(page.locator('#world-use-cases')).to_be_visible()
        expect(page.locator('#atlas-nav a[data-section="world-use-cases"]')).to_have_attribute('aria-current','page')
        page.locator('#atlas-nav a[data-section="core"]').click()
        page.go_back()
        expect(page.locator('#world-use-cases')).to_be_visible()
        page.goto('http://127.0.0.1:8765/docs/corpus.html')
        page.wait_for_function("document.documentElement.dataset.reactReady==='true'")
        assert page.locator('.translation-text').count()==81
        page.get_by_role('button',name='संस्कृतम्',exact=True).click()
        expect(page.locator('#R1 .translation-column')).to_be_hidden()
        page.get_by_role('button',name='English',exact=True).click()
        expect(page.locator('#R1 .sanskrit-column')).to_be_hidden()
        page.get_by_role('button',name='Parallel',exact=True).click()
        expect(page.locator('#R1 .sanskrit-column')).to_be_visible()
        page.locator('#reader-recension').select_option('Y')
        expect(page.locator('#reader-count')).to_have_text('45 / 81 verses')
        page.locator('#reader-recension').select_option('all')
        page.locator('#reader-jump').select_option('Y14')
        expect(page).to_have_url('http://127.0.0.1:8765/docs/corpus.html#Y14')
        wanted=[f'R{i}' for i in range(1,37)]+[f'Y{i}' for i in range(1,5)]+['Y4-0']+[f'Y{i}' for i in range(5,43)]+['Y42-0','Y43']
        assert page.locator('[data-verse]').evaluate_all("(es)=>es.map(e=>e.dataset.verse)")==wanted
        expect(page.locator('#corpus-nav')).to_be_visible()
        page.set_viewport_size({'width':390,'height':844})
        expect(page.locator('#corpus-nav')).to_be_hidden()
        page.locator('#corpus-toggle').click()
        page.locator('#corpus-nav a[href="#yajus"]').click()
        assert page.locator('#corpus-nav').is_hidden()
        expect(page.locator('#Y1')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        emit(log,logging.INFO,'browser.react_ui.passed',translations=81)
        assert not errors,errors
        assert not failed_requests,failed_requests
        emit(log,logging.INFO,'browser.validation.passed',runtime_errors=len(errors),failed_http_responses=len(failed_requests))
        browser.close()
    print('PASS: 7,320 rendered browser states vs Python (13 fields each), Y14 table, chart controls, responsive containment and canonical corpus order, sidebar navigation, responsive menu, deep links and browser history')
except Exception as exc:
    emit(log,logging.ERROR,'browser.validation.failed',error_type=type(exc).__name__)
    raise
finally:
    server.terminate()
    server.wait()
