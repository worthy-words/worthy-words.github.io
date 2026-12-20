#!/usr/bin/env python3
"""Share each article version over BitTorrent and magnet links.

Run from the repository root after the owner has approved (merged) an article:
    python3 scripts/torrent.py            # make bundles for article versions that have none yet
    python3 scripts/torrent.py --check    # only list versions that still lack a bundle

For every article (all languages, linked by translationKey) and version it makes, once:
  static/torrent/<bundle>/<lang>/<slug>.html   the page as one self-contained file (styles and script inlined)
  static/torrent/<bundle>/<lang>/<slug>.txt    plain text
  static/torrent/<bundle>/<lang>/<slug>.md     the Markdown master
  static/torrent/<bundle>/README.txt
  static/torrent/<bundle>.torrent              with the site as web seed (BEP 19)
  data/torrent.json                            magnet links, read by the page templates
Existing bundles are never changed, so a published torrent and magnet link stay valid for good.

Safety: nothing is seeded from anyone's own computer. The web seed is the public site itself,
so a download works even with no peers, and no personal IP address has to join the swarm.
The torrent carries no personal data: fixed "created by", the article's own date, no comment beyond the site name.
"""
import datetime, json, os, re, shutil, subprocess, sys, tempfile, tomllib, urllib.parse

import torf  # pip install torf==4.3.1 (open source, GPL-3.0)

ROOT0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = tomllib.load(open(os.path.join(ROOT0, 'hugo.toml'), 'rb'))
NAME = CFG['title']                       # the site's name, from hugo.toml only
SITE = CFG['params']['adresse']           # public address, from hugo.toml only
SHORT = CFG['params']['kortnavn']         # short name for file names, from hugo.toml only
TRACKERS = [  # open public trackers; they only help readers find each other, DHT works too
    'udp://tracker.opentrackr.org:1337/announce',
    'udp://open.stealth.si:80/announce',
    'udp://tracker.torrent.eu.org:451/announce',
]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'static', 'torrent')
DATA = os.path.join(ROOT, 'data', 'torrent.json')
README = """{name}
{line}

HOW TO READ: open a language folder and double-click the .html file.
It opens in any web browser and works without internet.

{titles}

Version {ver}. Each language folder holds the same article three ways:
  .html  the page as one file, with contents list and scripture panel
  .txt   plain text, for any device or screen reader
  .md    the Markdown master text

Original site: {site}
License: {lic}
Other places the site can be found: {site}speil.txt


SLIK LESER DU: åpne en språkmappe og dobbeltklikk på .html-filen.
Den åpnes i en vanlig nettleser og virker uten internett.
Mappene har også ren tekst (.txt) og Markdown-originalen (.md).


CÓMO LEER: abra una carpeta de idioma y haga doble clic en el archivo .html.
Se abre en cualquier navegador y funciona sin internet.
Las carpetas tienen también texto plano (.txt) y el original en Markdown (.md).


КАК ЧИТАТЬ: откройте папку нужного языка и дважды щёлкните по файлу .html.
Он открывается в любом браузере и работает без интернета.
В папках есть также простой текст (.txt) и оригинал в Markdown (.md).


阅读方法：打开一个语言文件夹，双击 .html 文件。
任何浏览器都能打开，不上网也可以阅读。
文件夹里还有纯文本（.txt）和 Markdown 原文（.md）。


COMO LER: abra a pasta de um idioma e clique duas vezes no arquivo .html.
Ele abre em qualquer navegador e funciona sem internet.
As pastas também têm texto simples (.txt) e o original em Markdown (.md).


कैसे पढ़ें: किसी भाषा का फ़ोल्डर खोलें और .html फ़ाइल पर दो बार क्लिक करें।
यह किसी भी ब्राउज़र में खुलती है और बिना इंटरनेट के भी चलती है।
फ़ोल्डरों में सादा पाठ (.txt) और Markdown में मूल (.md) भी है।


SO LESEN SIE: Öffnen Sie den Ordner einer Sprache und doppelklicken Sie auf die .html-Datei.
Sie öffnet sich in jedem Browser und funktioniert ohne Internet.
Die Ordner enthalten auch reinen Text (.txt) und das Original in Markdown (.md).


COMMENT LIRE : ouvrez le dossier d’une langue et double-cliquez sur le fichier .html.
Il s’ouvre dans n’importe quel navigateur et fonctionne sans internet.
Les dossiers contiennent aussi le texte brut (.txt) et l’original en Markdown (.md).


COME LEGGERE: apri la cartella di una lingua e fai doppio clic sul file .html.
Si apre in qualsiasi browser e funziona senza internet.
Le cartelle contengono anche il testo semplice (.txt) e l’originale in Markdown (.md).


JAK CZYTAĆ: otwórz folder wybranego języka i kliknij dwukrotnie plik .html.
Otwiera się w dowolnej przeglądarce i działa bez internetu.
Foldery zawierają też zwykły tekst (.txt) i oryginał w Markdown (.md).


CUM SE CITEȘTE: deschide dosarul unei limbi și dă dublu clic pe fișierul .html.
Se deschide în orice browser și funcționează fără internet.
Dosarele conțin și textul simplu (.txt) și originalul în Markdown (.md).


ZO LEES JE HET: open de map van een taal en dubbelklik op het .html-bestand.
Het opent in elke browser en werkt zonder internet.
De mappen bevatten ook de platte tekst (.txt) en het origineel in Markdown (.md).


JAK ČÍST: otevřete složku jazyka a dvakrát klikněte na soubor .html.
Otevře se v jakémkoli prohlížeči a funguje bez internetu.
Složky obsahují také prostý text (.txt) a originál v Markdownu (.md).


SÅ HÄR LÄSER DU: öppna ett språks mapp och dubbelklicka på .html-filen.
Den öppnas i vilken webbläsare som helst och fungerar utan internet.
Mapparna innehåller också ren text (.txt) och originalet i Markdown (.md).


ÍGY OLVASD: nyisd meg egy nyelv mappáját, és kattints duplán a .html fájlra.
Bármely böngészőben megnyílik, és internet nélkül is működik.
A mappákban a sima szöveg (.txt) és a Markdown eredeti (.md) is megtalálható.


ΠΩΣ ΝΑ ΔΙΑΒΑΣΕΤΕ: ανοίξτε τον φάκελο μιας γλώσσας και κάντε διπλό κλικ στο αρχείο .html.
Ανοίγει σε οποιονδήποτε περιηγητή και λειτουργεί και χωρίς σύνδεση στο διαδίκτυο.
Οι φάκελοι περιέχουν επίσης απλό κείμενο (.txt) και το πρωτότυπο σε Markdown (.md).


COMO LER (Portugal): abra a pasta de uma língua e faça duplo clique no ficheiro .html.
Abre em qualquer navegador e funciona sem internet.
As pastas também têm texto simples (.txt) e o original em Markdown (.md).

LUKUOHJE: avaa jonkin kielen kansio ja kaksoisnapsauta .html-tiedostoa.
Se aukeaa millä tahansa selaimella ja toimii ilman internetyhteyttä.
Kansioissa on myös pelkkä teksti (.txt) ja alkuperäinen Markdown-tiedosto (.md).

LÆSEVEJLEDNING: åbn mappen for et sprog, og dobbeltklik på .html-filen.
Den åbner i en hvilken som helst browser og virker uden internetforbindelse.
Mapperne indeholder også ren tekst (.txt) og den originale Markdown-fil (.md).

NÁVOD NA ČÍTANIE: otvorte priečinok niektorého jazyka a dvakrát kliknite na súbor .html.
Otvorí sa v ľubovoľnom prehliadači a funguje bez internetu.
V priečinkoch je aj čistý text (.txt) a pôvodný súbor Markdown (.md).

УКАЗАНИЯ ЗА ЧЕТЕНЕ: отворете папката на някой език и щракнете два пъти върху файла .html.
Той се отваря във всеки браузър и работи без интернет.
В папките има и чист текст (.txt) и оригиналния файл Markdown (.md).

UPUTE ZA ČITANJE: otvorite mapu nekog jezika i dvaput kliknite na datoteku .html.
Otvara se u bilo kojem pregledniku i radi bez interneta.
U mapama je i čisti tekst (.txt) i izvorna datoteka Markdown (.md).

SKAITYMO NURODYMAI: atidarykite kalbos aplanką ir dukart spustelėkite .html failą.
Jis atsidaro bet kurioje naršyklėje ir veikia be interneto.
Aplankuose taip pat yra paprastas tekstas (.txt) ir originalus Markdown failas (.md).

NAVODILA ZA BRANJE: odprite mapo jezika in dvakrat kliknite datoteko .html.
Odpre se v katerem koli brskalniku in deluje brez interneta.
V mapah sta tudi navadno besedilo (.txt) in izvorna datoteka Markdown (.md).

LASĪŠANAS NORĀDĪJUMI: atveriet valodas mapi un divreiz noklikšķiniet uz .html faila.
Tas atveras jebkurā pārlūkprogrammā un darbojas bez interneta.
Mapēs ir arī vienkāršs teksts (.txt) un oriģinālais Markdown fails (.md).

LUGEMISJUHEND: ava keele kaust ja tee .html-failil topeltklõps.
See avaneb igas brauseris ja töötab ilma internetita.
Kaustades on ka lihttekst (.txt) ja algne Markdown-fail (.md).

CONAS É A LÉAMH: oscail fillteán na teanga agus déchliceáil ar an gcomhad .html.
Osclaíonn sé in aon bhrabhsálaí agus oibríonn sé gan idirlíon.
Tá gnáth-théacs (.txt) agus an bunchomhad Markdown (.md) sna fillteáin freisin.

KIF TAQRA: iftaħ il-folder tal-lingwa u agħfas darbtejn fuq il-fajl .html.
Jinfetaħ fi kwalunkwe browser u jaħdem mingħajr internet.
Fil-folders hemm ukoll test sempliċi (.txt) u l-fajl Markdown oriġinali (.md).

PAANO BASAHIN: buksan ang folder ng wika at i-double-click ang .html file.
Bumubukas ito sa anumang browser at gumagana kahit walang internet.
Nasa mga folder din ang payak na teksto (.txt) at ang orihinal na Markdown file (.md).

እንዴት እንደሚነበብ፦ የቋንቋውን አቃፊ ይክፈቱና የ.html ፋይሉን ሁለት ጊዜ ይጫኑ።
በማንኛውም አሳሽ ይከፈታል፤ ያለ ኢንተርኔትም ይሠራል።
በአቃፊዎቹ ውስጥ ቀላል ጽሑፍ (.txt) እና የመጀመሪያው የMarkdown ፋይል (.md) ደግሞ አሉ።

JINSI YA KUSOMA: fungua folda ya lugha na ubofye mara mbili faili la .html.
Linafunguka katika kivinjari chochote na linafanya kazi hata bila intaneti.
Katika folda kuna pia maandishi ya kawaida (.txt) na faili la asili la Markdown (.md).

پڑھنے کا طریقہ: زبان کا فولڈر کھولیں اور .html فائل پر دو بار کلک کریں۔
یہ کسی بھی براؤزر میں کھلتی ہے اور انٹرنیٹ کے بغیر بھی کام کرتی ہے۔
فولڈروں میں سادہ متن (.txt) اور اصل Markdown فائل (.md) بھی موجود ہیں۔

কীভাবে পড়বেন: ভাষার ফোল্ডারটি খুলুন এবং .html ফাইলে দুবার ক্লিক করুন।
এটি যেকোনো ব্রাউজারে খোলে এবং ইন্টারনেট ছাড়াও কাজ করে।
ফোল্ডারগুলিতে সাধারণ পাঠ (.txt) এবং মূল Markdown ফাইল (.md)-ও আছে।

Nasıl okunur: dil klasörünü açın ve .html dosyasına çift tıklayın.
Herhangi bir tarayıcıda açılır ve internet olmadan da çalışır.
Klasörlerde düz metin (.txt) ve özgün Markdown dosyası (.md) da vardır.

読み方：言語のフォルダーを開き、.html ファイルをダブルクリックしてください。
どのブラウザでも開き、インターネットがなくても動きます。
フォルダーにはプレーンテキスト（.txt）と元の Markdown ファイル（.md）もあります。

Cara membaca: buka folder bahasa dan klik dua kali berkas .html.
Berkas itu terbuka di peramban mana pun dan berfungsi tanpa internet.
Di dalam folder juga ada teks polos (.txt) dan berkas Markdown asli (.md).

طريقة القراءة: افتح مجلّد اللغة وانقر نقرًا مزدوجًا على ملف ‎.html.
يفتح في أي متصفّح ويعمل بلا إنترنت.
في المجلّدات أيضًا نص عادي (‎.txt) وملف Markdown الأصلي (‎.md).

Mmene mungawerengere: tsegulani foda ya chiyankhulo ndipo dinani kawiri pa fayilo ya .html.
Imatseguka mu msakatuli uliwonse ndipo imagwira ntchito popanda intaneti.
Mʼmafodawo mulinso malemba okha (.txt) ndi fayilo yoyambirira ya Markdown (.md).
"""


def front(path):
    s = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---\n', s, re.S)
    fm = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(':')
        v = v.strip()
        if v.startswith('"'):
            v = json.loads(v)
        fm[k.strip()] = v
    return fm, s


def articles():
    """{translationKey: {'ver', 'date', 'langs': {lang: (md_path, url_path, title, version)}}}
    A translation may follow an older version than the default language (owner's rule, 19 Dec 2026);
    'ver' is the default language's version."""
    out = {}
    default = CFG.get('defaultContentLanguage', 'en')
    for lang in sorted(os.listdir(os.path.join(ROOT, 'content'))):
        for dirpath, _, files in os.walk(os.path.join(ROOT, 'content', lang)):
            for f in files:
                if not f.endswith('.md') or f.startswith('_') or f == 'index.md':
                    continue
                p = os.path.join(dirpath, f)
                fm, _ = front(p)
                if not fm.get('translationKey') or not fm.get('versjon'):
                    continue
                section = os.path.relpath(dirpath, os.path.join(ROOT, 'content', lang))
                url = f'{lang}/{section}/{f[:-3]}/'
                a = out.setdefault(fm['translationKey'], {'ver': None, 'date': fm['date'], 'langs': {}})
                a['langs'][lang] = (p, url, fm['title'], fm['versjon'])
    for a in out.values():
        a['ver'] = a['langs'][default][3] if default in a['langs'] else next(iter(a['langs'].values()))[3]
    return out


def bundle_name(key, ver, langs=None):
    # A version gets a new bundle when a language is added ("-3lang" etc.; older two-language bundles keep their names),
    # and when a translation follows an older version, that is in the name too ("-es9.01"), so every mix gets its own bundle.
    langs = langs or {}
    n = len(langs)
    older = ''.join(f'-{l}{v[3]}' for l, v in sorted(langs.items()) if v[3] != ver)
    return f'{SHORT}-{key}-v{ver}' + (f'-{n}lang' if n > 2 else '') + older


def standalone(html, page_url, built):
    """Inline our CSS and JS and make every other relative link absolute, so the file works on its own."""
    def inline_css(m):
        return '<style>\n' + open(os.path.join(built, 'css', 'side.css'), encoding='utf-8').read() + '\n</style>'
    def inline_js(m):
        js = open(os.path.join(built, 'js', 'lesing.js'), encoding='utf-8').read()
        return "<script>\ndocument.addEventListener('DOMContentLoaded', function () {\n" + js + "\n});\n</script>"
    html = re.sub(r'<link rel="stylesheet" href="[^"]*css/side\.css(?:\?v=[0-9a-f]+)?">', inline_css, html)   # ?v= is the cache-busting hash
    html = re.sub(r'<script src="[^"]*js/lesing\.js(?:\?v=[0-9a-f]+)?" defer></script>', inline_js, html)
    def absolute(m):
        attr, url = m.group(1), m.group(2)
        if url.startswith(('#', 'http:', 'https:', 'mailto:', 'data:')):
            return m.group(0)
        full = urllib.parse.urljoin(page_url, url)
        if full.startswith(page_url + '#'):          # a link within this same page stays a local anchor
            return f'{attr}="{full[len(page_url):]}"'
        return f'{attr}="{full}"'
    return re.sub(r'\b(href|src)="([^"]*)"', absolute, html)


def make(key, a, built):
    name = bundle_name(key, a['ver'], a['langs'])
    tmp = tempfile.mkdtemp()
    b = os.path.join(tmp, name)
    for lang, (md, url, title, lver) in a['langs'].items():
        os.makedirs(os.path.join(b, lang))
        slug = url.rstrip('/').split('/')[-1]
        page_url = SITE + url
        html = open(os.path.join(built, url, 'index.html'), encoding='utf-8').read()
        open(os.path.join(b, lang, slug + '.html'), 'w', encoding='utf-8').write(standalone(html, page_url, built))
        shutil.copy(os.path.join(built, url, 'index.txt'), os.path.join(b, lang, slug + '.txt'))
        shutil.copy(md, os.path.join(b, lang, slug + '.md'))
    titles = '\n'.join(f'  {lang}/  {t}' + (f'  (version {lv})' if lv != a['ver'] else '') for lang, (_, u, t, lv) in a['langs'].items())
    open(os.path.join(b, 'README.txt'), 'w', encoding='utf-8').write(
        README.format(name=NAME, line='=' * len(NAME), titles=titles, ver=a['ver'], site=SITE,
                      lic=(CFG['params'].get('lisens', '') + ' ' + CFG['params'].get('lisensURL', '')).strip() or '-'))
    when = datetime.datetime.combine(datetime.date.fromisoformat(a['date']), datetime.time(12, 0), datetime.timezone.utc)
    t = torf.Torrent(path=b, name=name, trackers=[[x] for x in TRACKERS], webseeds=[SITE + 'torrent/'],
                     created_by=NAME, creation_date=when, comment=SITE, private=False)
    t.generate()
    t.validate()
    shutil.copytree(b, os.path.join(OUT, name))
    t.write(os.path.join(OUT, name + '.torrent'))
    magnet = str(t.magnet()) + '&xs=' + urllib.parse.quote(SITE + 'torrent/' + name + '.torrent', safe='')
    infohash = t.infohash
    shutil.rmtree(tmp)
    return {'bundle': name, 'version': a['ver'], 'infohash': infohash,
            'torrent': 'torrent/' + name + '.torrent', 'magnet': magnet}


def main():
    check = '--check' in sys.argv
    data = json.load(open(DATA, encoding='utf-8')) if os.path.exists(DATA) else {}
    todo = {k: a for k, a in articles().items()
            if not os.path.exists(os.path.join(OUT, bundle_name(k, a['ver'], a['langs']) + '.torrent'))}
    if not todo:
        print('every article version already has its torrent')
        return
    if check:
        for k, a in todo.items():
            print('missing:', bundle_name(k, a['ver'], a['langs']))
        sys.exit(1)
    built = tempfile.mkdtemp()  # unminified build, so the files in the bundle stay readable
    subprocess.run(['hugo', '--quiet', '-d', built], cwd=ROOT, check=True)
    os.makedirs(OUT, exist_ok=True)
    for k, a in todo.items():
        data[k] = make(k, a, built)
        print('made', data[k]['torrent'], data[k]['infohash'])
    shutil.rmtree(built)
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    json.dump(data, open(DATA, 'w', encoding='utf-8'), indent=2, ensure_ascii=False, sort_keys=True)
    open(DATA, 'a').write('\n')


if __name__ == '__main__':
    main()
