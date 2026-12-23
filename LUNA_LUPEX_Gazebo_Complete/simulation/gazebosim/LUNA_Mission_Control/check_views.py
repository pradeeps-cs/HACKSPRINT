"""Offline browser integration test. Requires Playwright and Chromium."""
import math
import shutil
from types import SimpleNamespace
from playwright.sync_api import sync_playwright
from dashboard import Handler, ThreadingHTTPServer, camera, scan, frames, threading, time


def main():
    rgb = SimpleNamespace(encoding='bgr8', width=2, height=2, step=8,
                          data=(bytes([10, 50, 200])*2+b'00')*2)
    laser = SimpleNamespace(angle_min=0, angle_increment=math.pi/2, range_min=.15,
                            range_max=25, ranges=[10,5,math.inf,math.nan])
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{server.server_port}')
        page.click('[data-view=both]')
        page.wait_for_selector('#cameraStatus:has-text("Waiting")')
        frames['/camera.jpg'] = time.monotonic(), camera(rgb)
        frames['/scan.json'] = time.monotonic(), scan(laser)
        page.wait_for_function('frontImage.naturalWidth===2 && document.querySelectorAll("#feeds .live").length===2', timeout=4000)
        assert page.evaluate('scanPlot.getContext("2d").getImageData(320,208,1,1).data[1]===214')
        assert page.evaluate('scanPlot.getContext("2d").getImageData(264,320,1,1).data[1]===214')
        page.evaluate("""() => {
          window.sent=[]; command=(...args)=>sent.push(args);
          linked=true;state={velocity:[0,0],tilt:[0,0],actual_rtf:1,ready:true,mode:'MANUAL'};stateAt=Date.now();
        }""")
        page.keyboard.press('w')
        assert page.evaluate('sent.some(([a,d])=>a==="manual"&&d.linear>0) && sent.at(-1)[1].linear===0')
        page.evaluate("""() => {
          setMode('SAMPLE',false);
          Object.assign(state,{mode:'SAMPLE',drill:{feedback:true,stage:'IDLE',
            feed_mm:20,rpm:0,target_mm:400,site:[-38,-28]}});
          stateAt=Date.now();render();
        }""")
        assert page.locator('#drillLocation').inner_text() == 'Drill axis · X -38.00 m · Y -28.00 m'
        page.click('#drillHere')
        assert page.evaluate('sent.some(([a])=>a==="sample_here")')
        page.evaluate("""() => {
          Object.assign(state.drill,{feed_mm:200,rpm:114.6,stage:'DRILLING'});
          state.sampling=true;render();
        }""")
        assert page.locator('#feedValue').inner_text() == '200'
        assert page.locator('#spinValue').inner_text() == '114.6'
        assert page.locator('#drillProgress').evaluate('el=>el.style.width') == '50%'
        assert page.locator('#drillHere').is_disabled()
        page.click('#cancelSample')
        assert page.evaluate('sent.some(([a])=>a==="cancel")')
        page.evaluate("setMode('MANUAL',false);linked=false;state=null")
        page.wait_for_selector('#frontImage',state='hidden',timeout=3500)
        for width in [1280,390]:
            page.set_viewport_size(dict(width=width,height=850))
            for name in ['camera','lidar','both','map']:
                page.click('[data-view='+name+']')
                assert page.is_visible('#brake') and page.is_visible('#estop')
                assert page.is_visible('#mapWrap') == (name=='map')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
        assert not errors, errors
        browser.close()
        server.shutdown()
        print('Dashboard checks passed')


if __name__ == '__main__':
    main()
