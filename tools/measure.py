# Mengukur beban aplikasi saat tidak disentuh: berapa kali timer membangunkan prosesor
# dan berapa kali isi layar berubah. Ini hitungan di simulasi, bukan persentase baterai.
import datetime, pathlib, re, sys, tempfile
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sim

def measure(browser, dev, hemat=False):
    now = int(datetime.datetime(2026, 1, 10, 10).timestamp() * 1000)
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'sim.html'
    tmp.write_text(sim.document(dev, now), encoding='utf-8')
    keys = sorted(set(re.findall(r'\{\{(\w+)\}\}', (sim.ROOT / dev / 'src/pages/index/index.ux').read_text().split('<script>')[0])))
    page = browser.new_page()
    page.goto(tmp.as_uri())
    return page.evaluate('''([keys, hemat]) => {
        vm.pet.ketuk = 3; vm.pet.hemat = hemat; vm.pet.kunjung = '2026-1-10'
        vm.onHide(); vm.onShow()
        const snap = () => JSON.stringify(keys.map(k => vm[k]))
        let last = snap(), changes = 0
        ONWAKE = () => { const s = snap(); if (s !== last) { changes++; last = s } }
        const out = []
        for (const minutes of [1, 4]) {
            WAKE = 0; changes = 0
            run_(minutes * 60000)
            out.push([Math.round(WAKE / minutes), Math.round(changes / minutes)])
        }
        return out
    }''', [keys, hemat])

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        for dev in sim.RADIUS:
            for label, hemat in (('normal', False), ('mode hemat', True)):
                first, later = measure(b, dev, hemat)
                print(f'{dev:14} {label:11} menit 1: timer {first[0]}, gambar ulang {first[1]} | '
                      f'menit 2-5 (per menit): timer {later[0]}, gambar ulang {later[1]}')
        b.close()
