#!/usr/bin/env python3
"""Aggiunge al sito generato le pagine e i vecchi indirizzi del sito Wix (QR code).
Uso: python3 vecchi_indirizzi.py CARTELLA_DEL_SITO   (dopo gen.py e build_menu.py; si puo' rilanciare)
"""
import sys, re, os, json, html, posixpath, unicodedata
SITE = sys.argv[1] if len(sys.argv) > 1 else '.'
LANGS = ['', 'fr/', 'en/']
PRENOTA = 'https://pnssm.pro/ze2ole3'

def rd(p): return open(os.path.join(SITE, p), encoding='utf-8').read()
def wr(p, s):
    f = os.path.join(SITE, p); os.makedirs(os.path.dirname(f) or '.', exist_ok=True)
    open(f, 'w', encoding='utf-8').write(s)

# ---------- reindirizzamenti (uguali in IT, FR, EN) ----------
RED = {
 # reindirizzamenti gia' attivi su Wix
 'contact-8':'contatti/', 'contact-8-1':'prenotazioni/', 'services-4':'eventi/', 'lunch-box':'delivery/',
 'gin-party':'prenotazioni/', 'mercredi':'prenotazioni/',
 # rotti su Wix, ora con una destinazione
 'menus':'menucompleto/', 'menu1':'menucompleto/', 'afterwork':'eventi/', 'inauguration':'eventi/',
 'copia-di-mercredi':'eventi/', '14fevrier':'eventi/', '5agosto':'prenotazioni/', 'blank-1':'', 'prevendita':'',
 'copia-di-prenotazioni':'prenotazioni/',
 # pagine Wix superate
 'christmas':'prenotazioni/', 'book-online':'prenotazioni/', 'confermaprenotazione':'prenotazioni/',
 'post/mercredi_al21':'eventi/', 'post/il-tuo-titolo-come-chiameresti-la-tua-ricetta':'',
 'category/all-products':'menucompleto/',
}
for p in ['questo-è-un-prodotto','questo-è-un-prodotto-1','questo-è-un-prodotto-2','questo-è-un-prodotto-3',
          'salsiccia-friarielli','valtellina','rucola-e-pomodorini']:
    RED['product-page/' + unicodedata.normalize('NFC', p)] = 'menucompleto/'

def redirect(src, dst):
    rel = posixpath.relpath('/' + dst, '/' + src) + '/'
    wr(src + '/index.html', f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Al 21 Restaurant</title>
<link rel="canonical" href="https://www.21restaurant.com/{dst}">
<script>location.replace({json.dumps(rel)} + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0; url={rel}">
</head><body><a href="{rel}">Al 21 Restaurant</a></body></html>
''')

# ---------- pagine vere, con la grafica del sito ----------
def pagina(lang, slug, titolo, descr, main, alt):
    """alt: {codice lingua: percorso} per il selettore delle lingue"""
    base = lang + 'contatti/'
    t = rd(base + 'index.html')
    out = lang + slug + '/'
    t = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n?', '', t)
    t = re.sub(r'(?s)(<main id="contenuto">).*?(</main>)', lambda m: m[1] + '\n' + main + '\n' + m[2], t, count=1)
    def fix(m):
        a, u = m[1], m[2]
        if re.match(r'[a-z]+:|#|//', u): return m[0]
        path, q = (re.match(r'([^?#]*)(.*)', u).groups())
        absu = posixpath.normpath(posixpath.join('/' + base, path)) if not path.startswith('@') else '/' + path[1:]
        rel = posixpath.relpath(absu.rstrip('/') or '/', '/' + out.rstrip('/'))
        if path.endswith('/') or path == '@' : rel += '/'
        return f'{a}="{rel}{q}"'
    t = re.sub(r'<a\b[^>]*?>', lambda m: re.sub(r' aria-current="page"', '', m[0]), t)
    # selettore lingue
    def lingua(m):
        c = re.search(r'hreflang="([^"]+)"', m[0])[1]
        return re.sub(r'href="[^"]*"', 'href="@' + alt[c] + '"', m[0], count=1)
    t = re.sub(r'<a [^>]*hreflang="[^"]*"[^>]*>', lingua, t)
    t = re.sub(r'\b(href|src|poster)="([^"]*)"', fix, t)
    e = html.escape
    t = re.sub(r'<title>.*?</title>', lambda m: f'<title>{e(titolo)} | Al 21 Restaurant</title>', t)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + e(titolo) + ' | Al 21 Restaurant', t)
    t = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m[1] + e(descr), t)
    url = 'https://www.21restaurant.com/' + out
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + url, t)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + url, t)
    wr(out + 'index.html', t)

def testa(h1, p=''): return f'<section class="page-head"><div class="wrap"><h1>{h1}</h1>{"<p>"+p+"</p>" if p else ""}</div></section>'

# --- Allergeni: testo del registro pubblicato su Wix (IT, DE, EN, FR) ---
ALL = {
'it': ['Cereali contenenti glutine, vale a dire: grano (farro e grano khorasan), segale, orzo, avena o i loro ceppi ibridati e prodotti derivati','Crostacei e prodotti a base di crostacei','Uova e prodotti a base di uova','Pesce e prodotti a base di pesce','Arachidi e prodotti a base di arachidi','Soia e prodotti a base di soia','Latte e prodotti a base di latte (incluso il lattosio)','Frutta a guscio: mandorle (Amygdalus communis L.), nocciole (Corylus avellana), noci (Juglans regia), noci di acagiù (Anacardium occidentale), noci di pecan (Carya illinoinensis Wangenh. K. Koch), noci del Brasile (Bertholletia excelsa), pistacchi (Pistacia vera), noci macadamia o noci del Queensland (Macadamia ternifolia) e i loro prodotti','Sedano e prodotti a base di sedano','Senape e prodotti a base di senape','Semi di sesamo e prodotti a base di semi di sesamo','Anidride solforosa e solfiti &gt; 10 mg/kg o 10 mg/l SO2','Lupini e prodotti a base di lupini','Molluschi e prodotti a base di molluschi'],
'de': ['Glutenhaltiges Getreide, namentlich Weizen (wie Dinkel und Khorasan-Weizen), Roggen, Gerste, Hafer oder Hybridstämme davon, sowie daraus hergestellte Erzeugnisse','Krebstiere und daraus gewonnene Erzeugnisse','Eier und daraus gewonnene Erzeugnisse','Fische und daraus gewonnene Erzeugnisse','Erdnüsse und daraus gewonnene Erzeugnisse','Sojabohnen und daraus gewonnene Erzeugnisse','Milch und daraus gewonnene Erzeugnisse (einschließlich Laktose)','Schalenfrüchte, namentlich Mandeln (Amygdalus communis L.), Haselnüsse (Corylus avellana), Walnüsse (Juglans regia), Kaschunüsse (Anacardium occidentale), Pecannüsse (Carya illinoinensis Wangenh. K. Koch), Paranüsse (Bertholletia excelsa), Pistazien (Pistacia vera), Macadamia- oder Queenslandnüsse (Macadamia ternifolia) sowie daraus gewonnene Erzeugnisse','Sellerie und daraus gewonnene Erzeugnisse','Senf und daraus gewonnene Erzeugnisse','Sesamsamen und daraus gewonnene Erzeugnisse','Schwefeldioxid und Sulphite &gt; 10 mg/kg oder 10 mg/l SO2','Lupinen und daraus gewonnene Erzeugnisse','Weichtiere und daraus gewonnene Erzeugnisse'],
'en': ['Cereals containing gluten, namely: wheat (such as spelt and khorasan wheat), rye, barley, oats or their hybridised strains, and products thereof','Crustaceans and products thereof','Eggs and products thereof','Fish and products thereof','Peanuts and products thereof','Soybeans and products thereof','Milk and products thereof (including lactose)','Nuts, namely: almonds (Amygdalus communis L.), hazelnuts (Corylus avellana), walnuts (Juglans regia), cashews (Anacardium occidentale), pecan nuts (Carya illinoinensis Wangenh. K. Koch), Brazil nuts (Bertholletia excelsa), pistachio nuts (Pistacia vera), macadamia or Queensland nuts (Macadamia ternifolia), and products thereof','Celery and products thereof','Mustard and products thereof','Sesame seeds and products thereof','Sulphur dioxide and sulphites &gt; 10 mg/kg or 10 mg/l SO2','Lupin and products thereof','Molluscs and products thereof'],
'fr': ['Céréales contenant du gluten, à savoir : blé (comme épeautre et blé de Khorasan), seigle, orge, avoine ou leurs souches hybridées, et produits à base de ces céréales','Crustacés et produits à base de crustacés','Œufs et produits à base d’œufs','Poissons et produits à base de poissons','Arachides et produits à base d’arachides','Soja et produits à base de soja','Lait et produits à base de lait (y compris le lactose)','Fruits à coque : amandes (Amygdalus communis L.), noisettes (Corylus avellana), noix (Juglans regia), noix de cajou (Anacardium occidentale), noix de pécan (Carya illinoinensis Wangenh. K. Koch), noix du Brésil (Bertholletia excelsa), pistaches (Pistacia vera), noix de Macadamia ou du Queensland (Macadamia ternifolia), et produits à base de ces fruits','Céleri et produits à base de céleri','Moutarde et produits à base de moutarde','Graines de sésame et produits à base de graines de sésame','Anhydride sulfureux et sulfites &gt; 10 mg/kg ou 10 mg/l SO2','Lupin et produits à base de lupin','Mollusques et produits à base de mollusques'],
}
TXT = {
'it': ('Allergeni','Registro allergeni','Gli allergeni di ogni piatto sono indicati nel menu. Per qualsiasi dubbio chiedi al personale prima di ordinare.','Vedi il menu con gli allergeni'),
'fr': ('Allergènes','Registre des allergènes','Les allergènes de chaque plat sont indiqués dans le menu. En cas de doute, demandez à notre équipe avant de commander.','Voir le menu avec les allergènes'),
'en': ('Allergens','Allergens register','The allergens in each dish are listed in the menu. If in doubt, please ask our staff before ordering.','See the menu with allergens'),
'de': ('Allergene','Allergieregister','Die Allergene jedes Gerichts sind in der Speisekarte angegeben. Bei Fragen wenden Sie sich bitte vor der Bestellung an unser Team.','Speisekarte mit Allergenen ansehen'),
}
altA = {'it':'allergeni/','fr':'fr/allergeni/','en':'en/allergeni/','de':'de/allergeni/','zh-Hans':'zh/menucompleto/'}
for l, L in (('it',''),('fr','fr/'),('en','en/'),('de','de/')):
    t, h, p, b = TXT[l]
    li = '\n'.join(f'<li style="padding:14px 0 14px 8px;border-bottom:1px solid rgba(28,28,28,.15)">{x}</li>' for x in ALL[l])
    pagina(L, 'allergeni', t, h + ' – Al 21 Restaurant', testa(h, p) +
      f'<section class="section"><div class="wrap" style="max-width:820px"><ol style="padding-left:32px;margin:0;font-size:18px;line-height:1.55">\n{li}\n</ol>'
      f'<div class="btns" style="justify-content:center;margin-top:48px"><a class="btn btn-nero" href="@{L}menucompleto/">{b}</a></div></div></section>', altA)

# --- Blog: articoli originali (in italiano anche nelle versioni FR/EN, come su Wix) ---
P = lambda *a: ''.join(f'<p>{x}</p>' for x in a)
UL = lambda *a: '<ul style="margin:0;padding-left:24px">' + ''.join(f'<li>{x}</li>' for x in a) + '</ul>'
POST = [
 ('delivery-diretto-a-lussemburgo-il-nostro-ristorante-italiano-attiva-le-consegne-a-domicilio-con-pia-1','29/11/2025',
  'Delivery Diretto a Lussemburgo: il nostro ristorante italiano attiva le consegne a domicilio con piatti esclusivi',
  lambda L: P('Se sei alla ricerca di un <strong>delivery italiano a Lussemburgo</strong>, da oggi puoi ordinare pizze, pasta fresca e dolci artigianali direttamente dal nostro ristorante grazie al nuovo servizio di delivery diretto.','Un modo semplice, comodo e rapido per ricevere i tuoi piatti italiani preferiti direttamente a casa o in ufficio, con un menù dedicato e piatti disponibili solo online.')
  +'<h2>Perché scegliere il nostro delivery diretto?</h2>'+P('Abbiamo creato una selezione dedicata solo al delivery diretto, con:')+UL('pizze speciali','pasta fresca italiana','dolci artigianali preparati ogni giorno')+P('Sono ricette pensate per mantenere gusto, consistenza e qualità anche durante la consegna.')
  +'<h2>Consegna curata e professionale</h2>'+P('Il servizio è gestito con attenzione per garantire:')+UL('tempi rapidi','packaging resistente e di qualità','piatti mantenuti alla giusta temperatura')+P('Il nostro obiettivo è portarti a casa il vero sapore dell’Italia.')
  +'<h2>Ordinare è semplicissimo</h2>'+P('Il nostro sistema di ordine online è intuitivo, veloce e accessibile da qualsiasi dispositivo. In pochi secondi puoi:')+UL('scegliere pizze, pasta o dolci','inserire l’indirizzo','concludere l’ordine in sicurezza')
  +'<h2>Il gusto italiano a casa tua, quando vuoi</h2>'+P('Che tu voglia una cena veloce, un pranzo in ufficio o un piatto caldo da condividere in famiglia, il nostro delivery diretto ti permette di gustare pasta e pizza italiane autentiche, preparate al momento.')
  +f'<p><a class="btn btn-nero" href="@{L}delivery/">Ordina ora</a></p>'),
 ('cibo-musica-serata-italiana','22/10/2025','“Cibo &amp; Musica” – Serata italiana',
  lambda L: P('Cucina e musica, una combinazione perfetta per un’esperienza unica.','Ogni piatto sarà accompagnato dalla sua colonna sonora, pensata per esaltare i sapori, risvegliare le emozioni e creare un’atmosfera avvolgente.','Lasciati trasportare in un viaggio tra gusto e melodia, dove ogni boccone racconta una canzone… e ogni nota un’emozione. 🎶🍝')
  +f'<p><a class="btn btn-nero" href="{PRENOTA}" target="_blank" rel="noopener">Prenota il tuo tavolo</a></p>'),
 ('blockchain-cucina-italiana-la-partnership-tra-al21restaurant-offchain','23/04/2025','Blockchain &amp; Cucina Italiana: la partnership tra al21Restaurant &amp; Offchain',
  lambda L: P('Cosa succede quando il gusto autentico della cucina italiana incontra il mondo della blockchain? Nasce una collaborazione innovativa e tutta da vivere!','Nel video ti raccontiamo la nuova partnership tra al21Restaurant &amp; Offchain a Lussemburgo: un’iniziativa pensata per creare connessioni reali, davanti a un piatto di pasta fumante o una pizza appena sfornata.','<strong>L’obiettivo?</strong> Unire la community tech e crypto di Offchain in un ambiente informale ed accogliente, gustando piatti 100% italiani. Un luogo dove networking, innovazione e convivialità si incontrano.')
  +'<video controls preload="metadata" playsinline style="width:100%;max-height:640px;background:#1C1C1C" src="https://video.wixstatic.com/video/c89131_47b4df1b28484ad8a44a19301d9891df/480p/mp4/file.mp4"></video>'
  +P('Guarda il video per scoprire l’atmosfera unica che si respira durante questi incontri e vieni a vivere l’esperienza di persona!')),
]
BT = {'': ('Blog','Notizie dal ristorante','Tutti gli articoli','Leggi'), 'fr/': ('Blog','Les nouvelles du restaurant','Tous les articles','Lire'), 'en/': ('Blog','News from the restaurant','All articles','Read')}
def altB(s): return {'it':s,'fr':'fr/'+s,'en':'en/'+s,'de':'de/','zh-Hans':'zh/'}
for L in LANGS:
    t, sub, tutti, leggi = BT[L]
    card = ''.join(f'<article lang="it" style="padding:32px 0;border-bottom:1px solid rgba(28,28,28,.15)"><p style="font-size:15px;opacity:.7;margin:0 0 8px">{d}</p><h2 style="font-size:28px;margin:0 0 14px"><a href="@{L}post/{s}/" style="color:inherit;text-decoration:none">{h}</a></h2><a href="@{L}post/{s}/" lang="{L[:2] or "it"}" aria-label="{leggi}: {re.sub("<[^>]+>","",h)}"><strong>{leggi} →</strong></a></article>' for s,d,h,_ in POST)
    pagina(L, 'blog', t, sub, testa(t, sub) + f'<section class="section"><div class="wrap" style="max-width:820px">{card}</div></section>', altB('blog/'))
    for s, d, h, body in POST:
        pagina(L, 'post/' + s, html.unescape(h), html.unescape(h), testa(h, d) +
          f'<section class="section"><div class="wrap" style="max-width:820px"><div class="testo" lang="it">{body(L)}</div><p style="margin-top:48px"><a href="@{L}blog/"><strong>← {tutti}</strong></a></p></div></section>', altB('post/'+s+'/'))

for L in LANGS:
    for s, d in RED.items(): redirect(L + s, L + d)
    if L: redirect(L + 'menu', L + 'menucompleto/')

# ---------- pagina 404: maiuscole, PDF e sezioni sparite ----------
p404 = rd('404.html')
BASE = re.search(r'<a href="([^"]*)"><img', p404)[1]
noti = sorted(set(os.path.relpath(r, SITE).replace(os.sep,'/') for r,_,f in os.walk(SITE) if 'index.html' in f and '.git' not in r) - {'.'})
js = '''<script id="vecchi">(function(){var B=%s,N=%s;var p;try{p=decodeURIComponent(location.pathname)}catch(e){p=location.pathname}
if(p.toLowerCase().indexOf(B.toLowerCase())===0)p=p.slice(B.length);p=p.normalize('NFC').replace(/\\/+/g,'/').replace(/^\\/|\\/$/g,'').replace(/\\.html?$/i,'');
var q=p.toLowerCase(),L=(q.match(/^(fr|en|de|zh)(\\/|$)/)||['',''])[1];L=L?L+'/':'';var r=L?q.slice(L.length):q;
if(N.indexOf(q)>-1&&q!==p){location.replace(B+encodeURI(q)+'/'+location.search);return}
if(/^_files\\//.test(r)||/^(product-page|category|menu)/.test(r)){location.replace(B+L+'menucompleto/');return}
if(/^(post|blog)\\//.test(r)&&L!=='de/'&&L!=='zh/'){location.replace(B+L+'blog/')}})()</script>''' % (json.dumps(BASE), json.dumps(noti, ensure_ascii=False))
p404 = re.sub(r'(?s)<script id="vecchi">.*?</script>', '', p404).replace('</head>', js + '</head>', 1)
if 'data-menu' not in p404:
    p404 = p404.replace('margin-top:24px">', f'margin-top:24px"><a class="btn btn-giallo" data-menu href="{BASE}menucompleto/">Menu</a>', 1)
wr('404.html', p404)
print('ok:', len(noti), 'indirizzi')
