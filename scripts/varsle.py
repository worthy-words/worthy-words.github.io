#!/usr/bin/env python3
"""Tell search engines and the Internet Archive that the site has been published.

Runs in GitHub Actions after each publish. Reads the address and the IndexNow key
from hugo.toml (no name or address is written here), fetches the live sitemap, then
  1. sends every address to IndexNow (Bing, Yandex, Seznam, Naver and others share it),
  2. asks the Wayback Machine (Internet Archive, "Save Page Now") to keep a copy of each page.
No account is needed for either. Nothing here can fail the publish: errors are printed and skipped.
"""
import json, os, re, sys, time, tomllib, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = tomllib.load(open(os.path.join(ROOT, 'hugo.toml'), 'rb'))
SITE = CFG['params']['adresse'].rstrip('/') + '/'
KEY = CFG['params'].get('indexnow', '')
UA = {'User-Agent': 'static-site-publisher/1.0'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode('utf-8')


def addresses():
    index = get(SITE + 'sitemap.xml')
    urls = []
    for child in re.findall(r'<loc>([^<]+)</loc>', index):
        urls += re.findall(r'<url><loc>([^<]+)</loc>', re.sub(r'\s+', '', get(child)))
    return sorted(set(urls))


def indexnow(urls):
    host = re.sub(r'^https?://', '', SITE).split('/')[0]
    body = json.dumps({'host': host, 'key': KEY, 'keyLocation': f'{SITE}{KEY}.txt', 'urlList': urls}).encode()
    req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, method='POST',
                                 headers={**UA, 'Content-Type': 'application/json; charset=utf-8'})
    with urllib.request.urlopen(req, timeout=60) as r:
        print('IndexNow:', r.status)


def wayback(urls):
    for u in urls:
        try:
            with urllib.request.urlopen(urllib.request.Request('https://web.archive.org/save/' + u, headers=UA), timeout=120) as r:
                print('Wayback', r.status, u)
        except Exception as e:
            print('Wayback skipped', u, e)
        time.sleep(8)  # be gentle; Save Page Now limits anonymous requests


def main():
    for attempt in range(6):  # GitHub Pages may need a moment before the new sitemap is served
        try:
            urls = addresses()
            break
        except Exception as e:
            print('Sitemap not ready:', e)
            time.sleep(20)
    else:
        return
    print(len(urls), 'addresses')
    if KEY:
        try:
            indexnow(urls)
        except Exception as e:
            print('IndexNow skipped:', e)
    if '--no-wayback' not in sys.argv:
        wayback(urls)


if __name__ == '__main__':
    main()
