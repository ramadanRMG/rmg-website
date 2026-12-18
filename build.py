#!/usr/bin/env python3
"""Build the RMG static site (prototype) into ./site from data/projects.json.
Run:  python3 build.py   then serve ./site with any static web server."""
import json, os, re, shutil, html, datetime
from pathlib import Path
import yaml
try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None

ROOT = Path(__file__).parent
OUT = ROOT / 'site'
# PREVIEW=1 (trial copy on GitHub Pages): hide from search engines so it doesn't compete with the live site
PREVIEW = os.environ.get('PREVIEW') == '1'
# Where the site is served, for social preview images (og:image). Set SITE_URL in deploy.yml while on the trial address.
SITE_URL = os.environ.get('SITE_URL', 'https://rmg-eg.com').rstrip('/')
ST = yaml.safe_load(open(ROOT / 'content/settings.yml', encoding='utf-8'))
import hashlib as _h
CSSV = _h.md5((ROOT / 'assets/css/site.css').read_bytes()).hexdigest()[:8]  # cache-buster
YEARS = datetime.date.today().year - int(ST['founded_year'])
CLIENTS = ST['clients_count']
P = []
for f in sorted((ROOT / 'content/projects').glob('*.yml')):
    d = yaml.safe_load(open(f, encoding='utf-8')) or {}
    if d.get('draft'): continue
    P.append(dict(slug=f.stem, te=d.get('title_en', ''), ta=d.get('title_ar') or d.get('title_en', ''),
                  sec=d.get('section', 'automation'), type=d.get('type', 'wwtp'), order=d.get('order') or 0,
                  featured=bool(d.get('featured')), cover=d.get('cover') or '', gallery=d.get('gallery') or [],
                  year=int(d['year']) if str(d.get('year') or '').isdigit() else None, gov=d.get('governorate') or '',
                  xe=d.get('body_en') or '', xa=d.get('body_ar') or d.get('body_en') or ''))
P.sort(key=lambda o: (-(o['year'] or 0), -o['order'], o['te']))  # newest start year first
# The 4 generic "RMG logo" placeholder covers (by content). A project whose cover is
# still a placeholder uses its first real gallery photo instead; placeholders are
# never shown in the gallery.
import hashlib
PLACEHOLDERS = {'4f6b86e80bb2fa7e4c500979d7c92370', 'feb1ec77e339e3ceec0e6a7568c713ab',
                'e4bd9e80b7d7666829772d5a18fa6cfb', 'b3758f6ca6ce33f3c3556cabb6751562'}
def is_placeholder(src):
    f = ROOT / src.lstrip('/')
    return f.is_file() and hashlib.md5(f.read_bytes()).hexdigest() in PLACEHOLDERS
for o in P:
    o['gallery'] = [g for g in o['gallery'] if not is_placeholder(g)]
    if o['gallery'] and (not o['cover'] or is_placeholder(o['cover'])):
        o['cover'] = o['gallery'].pop(0)
    o['ph'] = not o['cover'] or is_placeholder(o['cover'])   # no real photo yet
    o['img'] = f"assets/p/{o['slug']}.jpg"
    o['gal'] = [f"assets/p/{o['slug']}-{k+1}.jpg" for k in range(len(o['gallery']))]

SECTIONS = ['automation', 'electromechanical']
GOV = {  # key used in content files: (English, Arabic)
 'cairo': ('Cairo', 'القاهرة'), 'giza': ('Giza', 'الجيزة'), 'qalyubia': ('Qalyubia', 'القليوبية'),
 'alexandria': ('Alexandria', 'الإسكندرية'), 'new-capital': ('New Administrative Capital', 'العاصمة الإدارية الجديدة'),
 'sharqia': ('Sharqia', 'الشرقية'), 'dakahlia': ('Dakahlia', 'الدقهلية'), 'damietta': ('Damietta', 'دمياط'),
 'gharbia': ('Gharbia', 'الغربية'), 'menoufia': ('Menoufia', 'المنوفية'), 'kafr-el-sheikh': ('Kafr El-Sheikh', 'كفر الشيخ'),
 'beheira': ('Beheira', 'البحيرة'), 'port-said': ('Port Said', 'بورسعيد'), 'ismailia': ('Ismailia', 'الإسماعيلية'),
 'suez': ('Suez', 'السويس'), 'north-sinai': ('North Sinai', 'شمال سيناء'), 'south-sinai': ('South Sinai', 'جنوب سيناء'),
 'matrouh': ('Matrouh', 'مطروح'), 'red-sea': ('Red Sea', 'البحر الأحمر'), 'fayoum': ('Fayoum', 'الفيوم'),
 'beni-suef': ('Beni Suef', 'بني سويف'), 'minya': ('Minya', 'المنيا'), 'assiut': ('Assiut', 'أسيوط'),
 'sohag': ('Sohag', 'سوهاج'), 'qena': ('Qena', 'قنا'), 'luxor': ('Luxor', 'الأقصر'), 'aswan': ('Aswan', 'أسوان'),
 'new-valley': ('New Valley', 'الوادي الجديد'),
}
def gname(k, lang): return GOV[k][0 if lang == 'en' else 1] if k in GOV else ''

SEC_OF = {'Automation': 'automation', 'Electromechanical': 'electromechanical'}
TYPES = ['wwtp', 'wtp', 'lifting']

T = {
 'en': dict(
   dir='ltr', other='ar', other_label='العربية', font='Montserrat:wght@400;500;600;700;800',
   brand='RMG for Supplying and Contracting',
   nav=[('home','Home'),('about','About'),('services','Services'),('projects','Projects'),('contact','Contact')],
   cta_nav='Request a quote',
   hero_eye='Schneider Electric Alliance System Integrator',
   hero_h='Automation &amp; electromechanical works for <em>water and wastewater</em>',
   hero_p='Since 2014 we design, build, program and commission control systems, SCADA and electromechanical works for water and wastewater plants and pumping stations across Egypt.',
   hero_b1='View our projects', hero_b2='About RMG',
   st=[('Projects delivered',None),('Years of experience',f'{YEARS}+'),('Clients',f'{CLIENTS}+'),('Largest plant (m³/day)',ST['largest_plant_en'])],
   about_eye='About us', about_h='Engineering control from the panel shop to the SCADA screen',
   about_p='RMG was founded in 2014; our founders’ experience goes back to 2007. We serve governmental bodies and private contractors in the water and wastewater sector, with our own facility for building control panels.',
   about_li=['Own manufacturing facility for MCP, LCP and RIO control panels','Schneider Electric Alliance Certified Industrial Automation System Integrator','Member of the AVEVA Partner Ecosystem','Design, supply, installation, programming, training and commissioning'],
   badge=(f'{YEARS}+','years delivering water and wastewater automation'),
   more_about='More about RMG',
   svc_eye='What we do', svc_h='Three lines of work, one team',
   svc=[('Automation','Control panels, PLC programming, SCADA, instrumentation and communication networks for treatment plants and pumping stations.',['MCP, LCP, RIO and filter control desks','AVEVA / Schneider SCADA systems','Instrumentation and fibre networks'],'panel-hmi'),
        ('Electromechanical','Supply, installation and commissioning of pumping stations, treatment plants and pipelines.',['Pumps, valves and pipework','MEP installation','Testing and handover'],'engineer-plant'),
        ('Services','Rehabilitation, maintenance, operation and training for infrastructure assets.',['Rehabilitation of existing stations','Operation and maintenance','Operator training'],'scada-operator')],
   proj_eye='Selected projects', proj_h='Plants we have put into operation', all_proj='All projects',
   band_eye='Inside the workshop', band_h='Panels built and tested in-house',
   band_p='Every control panel is assembled, wired and factory-tested at our own facility before it reaches site, so commissioning starts on schedule.',
   feat=[('MCP · LCP · RIO','Panel types'),('FAT','Factory acceptance test before delivery'),('M340 · M580','Schneider PLC families'),('AVEVA','SCADA platform')],
   part_h='Schneider Electric Alliance Certified Industrial Automation System Integrator',
   part_p='Our work earned the trust of Schneider Electric, who admitted RMG to its Alliance System Integrator Program for automation and digitalization. RMG is also a member of the AVEVA Partner Ecosystem.',
   cli_eye='Clients and partners', cli_h='Trusted by contractors and water authorities',
   cta_h='Planning a treatment plant or pumping station? Talk to our engineers.', cta_b='Contact us',
   f_about='Automation, monitoring, electromechanical works and services for water and wastewater infrastructure.',
   f_links='Company', f_proj='Projects', f_contact='Contact',
   cairo=ST['address_cairo_en'], riyadh=ST['address_riyadh_en'], hours=ST['hours_en'], rights='All rights reserved.', slogan='Empowering Progress, Sustaining Tomorrow.',
   sec={'automation':('Automation projects','Control systems, SCADA and instrumentation'),'electromechanical':('Electromechanical projects','Supply, installation and commissioning')},
   typ={'wwtp':'Wastewater treatment plants','wtp':'Water treatment plants','lifting':'Pumping stations'},
   typ_short={'wwtp':'Wastewater treatment','wtp':'Water treatment','lifting':'Pumping station'},
   all_types='All', search='Search projects…', n_proj='projects', empty='No projects match your search.',
   proj_title='Projects', proj_lead='Our track record in water and wastewater, grouped by line of work and plant type.',
   read='View project', back='All projects', related='More in this category', home='Home',
   d_section='Section', d_type='Type', d_year='Start year', d_gov='Governorate', all_years='All years', all_govs='All governorates',
   ch_eye='Our growth', ch_h='New projects every year', ch_p='Projects by the year they started. Each pumping station counts as one project.', ch_since='projects since {y}', ch_growth='{a} projects in {p1} vs {b} in {p0}', d_quote='Have a similar project?', d_quote_p='Send us the scope and our engineers will get back to you.',
   title_home='RMG | Water & Wastewater Automation and SCADA Contractor, Egypt',
   desc_home='RMG designs, builds and commissions control panels, SCADA and electromechanical works for water and wastewater plants and pumping stations in Egypt. Schneider Electric Alliance System Integrator.',
 ),
 'ar': dict(
   dir='rtl', other='en', other_label='English', font='Cairo:wght@400;500;600;700;800',
   brand='RMG للتوريدات والمقاولات',
   nav=[('home','الرئيسية'),('about','من نحن'),('services','خدماتنا'),('projects','المشاريع'),('contact','تواصل معنا')],
   cta_nav='اطلب عرض سعر',
   hero_eye='شريك Schneider Electric المعتمد لتكامل أنظمة الأتمتة',
   hero_h='أعمال الأتمتة والكهروميكانيكا لمحطات <em>المياه والصرف الصحي</em>',
   hero_p='منذ 2014 نصمم أنظمة التحكم والإشراف (SCADA) والأعمال الكهروميكانيكية لمحطات المياه والصرف الصحي ومحطات الرفع في مصر، ونصنّعها ونبرمجها ونشغّلها.',
   hero_b1='تصفح مشاريعنا', hero_b2='تعرّف على RMG',
   st=[('مشروعًا منفذًا',None),('سنة خبرة',f'+{YEARS}'),('عميلًا',f'+{CLIENTS}'),('أكبر محطة (م³/يوم)',ST['largest_plant_ar'])],
   about_eye='من نحن', about_h='من ورشة تصنيع اللوحات حتى شاشة SCADA',
   about_p='تأسست RMG عام 2014، وتمتد خبرة مؤسسيها إلى عام 2007. نخدم الجهات الحكومية ومقاولي القطاع الخاص في قطاع المياه والصرف الصحي، ولدينا مصنع خاص لتجميع لوحات التحكم.',
   about_li=['مصنع خاص للوحات التحكم MCP وLCP وRIO','شريك معتمد من Schneider Electric لتكامل أنظمة الأتمتة الصناعية','عضو في منظومة شركاء AVEVA','تصميم وتوريد وتركيب وبرمجة وتدريب وتشغيل'],
   badge=(f'+{YEARS}','سنة في أتمتة محطات المياه والصرف الصحي'),
   more_about='المزيد عن RMG',
   svc_eye='ماذا نقدّم', svc_h='ثلاثة مجالات عمل وفريق واحد',
   svc=[('الأتمتة','لوحات التحكم وبرمجة PLC وأنظمة SCADA وأجهزة القياس وشبكات الاتصال لمحطات المعالجة والرفع.',['لوحات MCP وLCP وRIO ومكاتب تحكم المرشحات','أنظمة SCADA من AVEVA وSchneider','أجهزة القياس وشبكات الألياف الضوئية'],'panel-hmi'),
        ('الكهروميكانيكا','توريد وتركيب وتشغيل محطات الرفع ومحطات المعالجة وخطوط المواسير.',['الطلمبات والمحابس والمواسير','الأعمال الكهربائية والميكانيكية','الاختبار والتسليم'],'engineer-plant'),
        ('الخدمات','إعادة التأهيل والصيانة والتشغيل والتدريب لمشروعات البنية التحتية.',['إعادة تأهيل المحطات القائمة','التشغيل والصيانة','تدريب المشغّلين'],'scada-operator')],
   proj_eye='مشاريع مختارة', proj_h='محطات شغّلناها', all_proj='كل المشاريع',
   band_eye='داخل المصنع', band_h='لوحات نصنّعها ونختبرها بأنفسنا',
   band_p='نجمّع كل لوحة تحكم ونوصّلها ونختبرها في مصنعنا قبل وصولها للموقع، فيبدأ التشغيل في موعده.',
   feat=[('MCP · LCP · RIO','أنواع اللوحات'),('FAT','اختبار القبول في المصنع قبل التسليم'),('M340 · M580','عائلات PLC من Schneider'),('AVEVA','منصة SCADA')],
   part_h='شريك Schneider Electric المعتمد لتكامل أنظمة الأتمتة الصناعية',
   part_p='بفضل أعمالنا انضمت RMG إلى برنامج Schneider Electric لشركاء تكامل الأنظمة في مجال الأتمتة والتحول الرقمي، كما أنها عضو في منظومة شركاء AVEVA.',
   cli_eye='العملاء والشركاء', cli_h='يثق بنا كبار المقاولين وشركات المياه',
   cta_h='تخطط لمحطة معالجة أو محطة رفع؟ تحدّث مع مهندسينا.', cta_b='تواصل معنا',
   f_about='الأتمتة والمراقبة والأعمال الكهروميكانيكية والخدمات لمشروعات المياه والصرف الصحي.',
   f_links='الشركة', f_proj='المشاريع', f_contact='تواصل معنا',
   cairo=ST['address_cairo_ar'], riyadh=ST['address_riyadh_ar'], hours=ST['hours_ar'], rights='جميع الحقوق محفوظة.', slogan='Empowering Progress, Sustaining Tomorrow.',
   sec={'automation':('مشروعات الأتمتة','أنظمة التحكم وSCADA وأجهزة القياس'),'electromechanical':('مشروعات الكهروميكانيكا','التوريد والتركيب والتشغيل')},
   typ={'wwtp':'محطات المعالجة','wtp':'محطات التنقية','lifting':'محطات الرفع (الروافع)'},
   typ_short={'wwtp':'محطة معالجة','wtp':'محطة تنقية','lifting':'محطة رفع'},
   all_types='الكل', search='ابحث في المشاريع…', n_proj='مشروع', empty='لا توجد مشاريع تطابق البحث.',
   proj_title='المشاريع', proj_lead='سجل أعمالنا في قطاع المياه والصرف الصحي، مقسّمًا حسب مجال العمل ونوع المحطة.',
   read='تفاصيل المشروع', back='كل المشاريع', related='مشاريع أخرى من نفس النوع', home='الرئيسية',
   d_section='القسم', d_type='النوع', d_year='سنة البدء', d_gov='المحافظة', all_years='كل السنوات', all_govs='كل المحافظات',
   ch_eye='نموّ أعمالنا', ch_h='مشروعات جديدة كل عام', ch_p='عدد المشروعات حسب سنة البدء، وكل محطة رفع محسوبة مشروعًا مستقلًا.', ch_since='مشروعًا منذ {y}', ch_growth='{a} مشروعًا في {p1} مقابل {b} في {p0}', d_quote='عندك مشروع مشابه؟', d_quote_p='أرسل لنا نطاق العمل وسيتواصل معك مهندسونا.',
   title_home='RMG | مقاول أتمتة وأنظمة SCADA لمحطات المياه والصرف الصحي في مصر',
   desc_home='تصمم RMG لوحات التحكم وأنظمة SCADA والأعمال الكهروميكانيكية لمحطات المياه والصرف الصحي ومحطات الرفع في مصر وتنفذها وتشغّلها. شريك Schneider Electric المعتمد.',
 ),
}

ICON = {
 'automation': '<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M7 12l3-3 2 2 4-4"/></svg>',
 'electromechanical': '<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/></svg>',
}
CLIENTS = {
 'c4_01':'Greater Cairo Water Company','c4_02':'Giza Water and Wastewater Company','c4_03':'Menoufia Water and Wastewater Company',
 'c4_04':'Beheira Water and Wastewater Company','c4_05':'Dakahlia Water and Wastewater Company','c4_06':'Armed Forces Engineering Authority',
 'c4_07':'Arab Organization for Industrialization','c4_08':'Factory 999','c4_09':'Military Production Company for Projects',
 'c4_10':'EGYCO','c4_11':'Badr Construction','c4_12':'Egyptian Nederland Company','c4_13':'EGCT Engineering Group for Contracting and Trading',
 'c4_14':'Electromica for Engineering Projects','c4_15':'El Shorouk','c4_16':'MASA for Urban Development','c4_17':'International Construction',
 'c4_18':'The Engineering Institution for Civil Works (EICW)','c4_19':'MIC','c4_20':'El Amana','c4_21':'Alshams for Contracting',
 'c5_01':'Arab Contractors','c5_02':'Orascom Construction','c5_03':'Hassan Allam Construction','c5_04':'Kharafi National',
 'c5_05':'Elsewedy Electric','c5_06':'Metito','c5_07':'Veolia Water','c5_08':'WABAG','c5_09':'BAMAG','c5_10':'Schneider Electric',
 'c5_11':'Misr Engineering Company','c5_12':'Fine Peak','c5_13':'Architecture House','c5_14':'EPCON Contracting',
 'c5_15':'Development and Housing Company for Utilities (DHCU)','c5_16':'Summit Contracting','c5_17':'Cairomatic',
 'c5_18':'Nasr City Company for Trading and Contracting','c5_19':'Samcrete','c5_20':'IETOS','c5_21':'ProService',
}

ARROW = '<svg class="arrow" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def count(n, lang):
    if lang == 'en': return f"{n} project" + ('' if n == 1 else 's')
    if n == 1: return 'مشروع واحد'
    if n == 2: return 'مشروعان'
    if 3 <= n % 100 <= 10: return f'{n} مشاريع'
    return f'{n} مشروعًا'

def tel(p): return re.sub(r'[^0-9+]', '', str(p))

def slug(s):
    s = re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-').lower()
    return s[:70].rstrip('-')


def plain(h, n=155):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'

def e(s): return html.escape(s, quote=True)

def page(lang, path, title, desc, body, active, alt_path, depth, og_img='assets/img/hero.jpg'):
    t = T[lang]; up = '../' * depth
    canon = f"https://rmg-eg.com/{lang}/{path}"
    alt = f"https://rmg-eg.com/{t['other']}/{alt_path}"
    nav = ''.join(f'<a href="{up}{lang}/{href(k)}" class="{"on" if k==active else ""}">{lbl}</a>' for k, lbl in t['nav'])
    hl = {'en': canon if lang=='en' else alt, 'ar': canon if lang=='ar' else alt}
    return f'''<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#ffffff">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex,nofollow">' if PREVIEW else ''}
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{hl['en']}"><link rel="alternate" hreflang="ar" href="{hl['ar']}"><link rel="alternate" hreflang="x-default" href="{hl['en']}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE_URL}/{lang}/{path}"><meta property="og:image" content="{SITE_URL}/{og_img}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}assets/img/rmg-logo.svg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={t['font']}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/css/site.css?v={CSSV}">
</head>
<body>
<a class="skip" href="#main">{'Skip to content' if lang=='en' else 'انتقل إلى المحتوى'}</a>
<div class="top"><div class="wrap"><span><a href="mailto:{ST['email']}">{ST['email']}</a><a href="tel:{tel(ST['phone_1'])}" dir="ltr">{ST['phone_1']}</a></span><span>{t['hours']}</span></div></div>
<header class="nav"><div class="wrap">
<a class="logo" href="{up}{lang}/"><img src="{up}assets/img/rmg-logo.svg" alt="{e(t['brand'])}" width="110" height="52"></a>
<nav class="menu" id="menu">{nav}</nav>
<div class="nav-end"><a class="lang" href="{up}{t['other']}/{alt_path}" hreflang="{t['other']}">{t['other_label']}</a>
<a class="btn btn-primary" href="{up}{lang}/#quote" style="padding:10px 20px;font-size:14px">{t['cta_nav']}</a>
<a class="call" href="tel:{tel(ST['phone_1'])}" aria-label="{'Call us' if lang=='en' else 'اتصل بنا'}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg></a>
<button class="burger" type="button" aria-label="{'Menu' if lang=='en' else 'القائمة'}" aria-controls="menu" aria-expanded="false" onclick="this.setAttribute('aria-expanded',document.getElementById('menu').classList.toggle('open'))"><span></span><span></span><span></span></button></div>
</div></header>
<main id="main" tabindex="-1">
{body}
</main>
{footer(lang, up)}
</body></html>'''

def href(k):
    return {'home':'', 'about':'#about', 'services':'#services', 'projects':'projects/', 'contact':'#contact'}[k]

def footer(lang, up):
    t = T[lang]
    links = ''.join(f'<li><a href="{up}{lang}/{href(k)}">{l}</a></li>' for k, l in t['nav'])
    projs = ''.join(f'<li><a href="{up}{lang}/projects/#{s}">{t["sec"][s][0]}</a></li>' for s in SECTIONS)
    projs += ''.join(f'<li><a href="{up}{lang}/projects/#automation/{ty}">{t["typ"][ty]}</a></li>' for ty in TYPES)
    return f'''<footer id="contact"><div class="wrap">
<div class="foot">
<div><img class="fl" src="{up}assets/img/rmg-logo-white-t.png" alt="RMG" width="480" height="230"><p>{t['f_about']}</p><p style="margin-top:14px;color:#7CC4FF;font-weight:600" dir="ltr">{t['slogan']}</p></div>
<div><h4>{t['f_links']}</h4><ul>{links}</ul></div>
<div><h4>{t['f_proj']}</h4><ul>{projs}</ul></div>
<div><h4>{t['f_contact']}</h4><ul>
<li>{t['cairo']}</li><li>{t['riyadh']}</li>
<li><a href="mailto:{ST['email']}">{ST['email']}</a></li>
<li><a href="tel:{tel(ST['phone_1'])}" dir="ltr">{ST['phone_1']}</a></li><li><a href="tel:{tel(ST['phone_2'])}" dir="ltr">{ST['phone_2']}</a></li>
<li>{t['hours']}</li>{f'<li><a href="{ST["linkedin"]}" rel="noopener">LinkedIn</a></li>' if ST.get('linkedin') else ''}</ul></div>
</div>
<div class="copy"><span>© 2026 {t['brand']}. {t['rights']}</span></div>
</div></footer>'''

CAPACITY = re.compile(r'm³|م³|l/s|ل/ث|/day|/يوم', re.I)
def ph_name(title):
    """Station name and place, without capacity: 'El-Hamouly WWTP – 10,000 m³/day, Fayoum' -> 'El-Hamouly WWTP – Fayoum'."""
    name, sep, rest = title.partition(' – ')
    if not sep: return title
    parts = [x.strip() for x in re.split(r'،\s*|,\s+', rest) if x.strip() and not CAPACITY.search(x)]
    return name + ('\u00a0– ' + '، '.join(parts) if parts else '') if re.search('[\u0600-\u06FF]', title) else \
           name + ('\u00a0– ' + ', '.join(parts) if parts else '')

def ph_cover(o, lang, up, title):
    """Card cover for a project with no photo yet: logo, small type label, project name."""
    t = T[lang]
    em = ' em' if o['sec'] == 'electromechanical' else ''
    name = ph_name(title)
    return (f'<div class="im ph"><img class="ph-logo" src="{up}assets/img/rmg-logo-white-t.png" alt="" width="480" height="230">'
            f'<span class="tag{em}">{t["typ_short"][o["type"]]}</span><span class="ph-name">{e(name)}</span></div>')

def card(o, lang, up, lazy=True):
    t = T[lang]
    title = o['te'] if lang == 'en' else o['ta']
    em = ' em' if o['sec'] == 'electromechanical' else ''
    lz = 'loading="lazy"' if lazy else ''
    im = ph_cover(o, lang, up, title) if o['ph'] else \
        f'''<div class="im"><img src="{up}{o['img']}" alt="{e(title)}" {lz} width="720" height="576"><span class="tag{em}">{t['typ_short'][o['type']]}</span></div>'''
    return f'''<a class="card" href="{up}{lang}/projects/{o['slug']}.html" data-s="{o['sec']}" data-t="{o['type']}" data-y="{o['year'] or ''}" data-g="{o['gov']}" data-q="{e((o['te']+' '+o['ta']).lower())}">
{im}
<div class="body"><h3>{e(title)}</h3><span class="more">{t['read']} {ARROW}</span></div></a>'''

def chart(lang):
    """Bar chart: number of projects by start year (HTML/CSS, no library)."""
    t = T[lang]
    by = {}
    for o in P:
        if o['year']: by[o['year']] = by.get(o['year'], 0) + 1
    if not by: return ''
    ys = list(range(min(by), max(by) + 1)); top = max(by.values())
    bars = ''.join(f'<div class="bar{" last" if y == ys[-1] else ""}" style="--h:{max(by.get(y, 0) / top, .015):.3f}"><b>{by.get(y, 0)}</b><i></i><span>{y}</span></div>' for y in ys)
    y1 = ys[-1]  # last 5 years vs the 5 before: steadier than comparing two single years
    a = sum(by.get(y, 0) for y in range(y1 - 4, y1 + 1)); b = sum(by.get(y, 0) for y in range(y1 - 9, y1 - 4))
    growth = t['ch_growth'].format(a=a, b=b, p1=f'{y1-4}–{y1}', p0=f'{y1-9}–{y1-5}')
    total = sum(by.values())
    return f"""<section class="growth"><div class="wrap">
<div class="head-row"><div><span class="eyebrow">{t['ch_eye']}</span><h2 class="title">{t['ch_h']}</h2><p class="lead" style="margin-top:10px">{t['ch_p']}</p></div>
<div class="g-kpi"><b>{total}</b><span>{t['ch_since'].format(y=ys[0])}</span><small>{growth}</small></div></div>
<div class="chart" dir="ltr" role="img" aria-label="{t['ch_h']}: {', '.join(f'{y}: {by.get(y, 0)}' for y in ys)}">{bars}</div>
</div></section>
<script>(function(){{var c=document.querySelector('.chart');if(!('IntersectionObserver' in window)){{c.classList.add('in');return}}
new IntersectionObserver(function(e,o){{if(e[0].isIntersecting){{c.classList.add('in');o.disconnect()}}}},{{threshold:.3}}).observe(c)}})();</script>"""


# Quote form backend: Web3Forms when an access key is set in settings (dashboard), else FormSubmit to the company email.
W3F_KEY = str(ST.get('web3forms_key') or '').strip()
Q = {
 'en': dict(eye='Request a quote', h='Tell us about your project', p='Send the scope and our engineers will reply within one working day. For drawings or tender documents, email them to {mail}.',
            name='Full name', company='Company', phone='Phone', email='Email', kind='Project type', msg='Scope of work',
            kinds=['Wastewater treatment plant', 'Water treatment plant', 'Pumping station', 'Automation / SCADA', 'Electromechanical works', 'Other'],
            choose='Choose…', ph_msg='e.g. 3 lifting stations, MCP + SCADA, Giza…', send='Send request', sending='Sending…',
            ok='Thank you. Your request has reached us and an engineer will contact you soon.',
            err='We couldn’t send your request online. Send it by email instead: your details are already filled in.', mailbtn='Email the request', req='Required',
            call='Prefer to talk?', subj='New quote request from the RMG website'),
 'ar': dict(eye='اطلب عرض سعر', h='احكِ لنا عن مشروعك', p='أرسل نطاق العمل وسيرد عليك مهندسونا خلال يوم عمل. لإرسال الرسومات أو كراسة الشروط، أرسلها إلى {mail}.',
            name='الاسم بالكامل', company='الشركة', phone='رقم الهاتف', email='البريد الإلكتروني', kind='نوع المشروع', msg='نطاق العمل',
            kinds=['محطة معالجة صرف صحي', 'محطة تنقية مياه', 'محطة رفع', 'أتمتة / SCADA', 'أعمال كهروميكانيكية', 'أخرى'],
            choose='اختر…', ph_msg='مثال: 3 محطات رفع، لوحات MCP ونظام SCADA، الجيزة…', send='أرسل الطلب', sending='جارٍ الإرسال…',
            ok='شكرًا لك. وصلنا طلبك وسيتواصل معك أحد مهندسينا قريبًا.',
            err='تعذّر إرسال الطلب من الموقع. أرسله بالبريد الإلكتروني بدلًا من ذلك، وبياناتك مكتوبة فيه جاهزة.', mailbtn='أرسل الطلب بالبريد', req='مطلوب',
            call='تفضّل الاتصال؟', subj='طلب عرض سعر جديد من موقع RMG'),
}

def quote(lang):
    q = Q[lang]; t = T[lang]; mail = ST['email']
    ml = f'<a href="mailto:{mail}" dir="ltr">{mail}</a>'
    opts = ''.join(f'<option>{k}</option>' for k in q['kinds'])
    if W3F_KEY:
        backend = (f'<form class="q-form" action="https://api.web3forms.com/submit" method="POST" data-ajax="https://api.web3forms.com/submit" novalidate>'
                   f'<input type="hidden" name="access_key" value="{e(W3F_KEY)}"><input type="hidden" name="subject" value="{q["subj"]}">'
                   f'<input type="hidden" name="from_name" value="RMG website"><input type="checkbox" name="botcheck" tabindex="-1" class="hp" aria-hidden="true">')
    else:
        backend = (f'<form class="q-form" action="https://formsubmit.co/{mail}" method="POST" data-ajax="https://formsubmit.co/ajax/{mail}" novalidate>'
                   f'<input type="hidden" name="_subject" value="{q["subj"]}"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false">'
                   f'<input type="text" name="_honey" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">')
    def fld(n, lbl, typ='text', ac='', req=True, extra=''):
        star = f' <span class="req" aria-hidden="true">*</span>' if req else ''
        return (f'<label class="fld"><span>{lbl}{star}</span><input name="{n}" type="{typ}" autocomplete="{ac}" '
                f'{"required" if req else ""} {extra}></label>')
    return f"""<section id="quote" class="quote-sec"><div class="wrap quote">
<div class="q-info"><span class="eyebrow">{q['eye']}</span><h2 class="title">{q['h']}</h2><p class="lead">{q['p'].format(mail=ml)}</p>
<div class="q-call"><b>{q['call']}</b><a href="tel:{tel(ST['phone_1'])}" dir="ltr">{ST['phone_1']}</a><a href="tel:{tel(ST['phone_2'])}" dir="ltr">{ST['phone_2']}</a><span>{t['hours']}</span></div></div>
{backend}
<div class="row2">{fld('name', q['name'], ac='name')}{fld('company', q['company'], ac='organization', req=False)}</div>
<div class="row2">{fld('phone', q['phone'], 'tel', 'tel', extra='inputmode="tel" dir="ltr"')}{fld('email', q['email'], 'email', 'email', req=False, extra='spellcheck="false" dir="ltr"')}</div>
<label class="fld"><span>{q['kind']}</span><select name="project_type"><option value="">{q['choose']}</option>{opts}</select></label>
<label class="fld"><span>{q['msg']} <span class="req" aria-hidden="true">*</span></span><textarea name="message" rows="4" required placeholder="{q['ph_msg']}"></textarea></label>
<button class="btn btn-primary" type="submit">{q['send']} {ARROW}</button>
<p class="q-status" role="status" aria-live="polite"></p>
</form></div></section>
<script>(function(){{var f=document.querySelector('.q-form'),b=f.querySelector('button'),st=f.querySelector('.q-status'),lbl=b.innerHTML;
f.addEventListener('submit',function(ev){{ev.preventDefault();st.className='q-status';st.textContent='';
 var bad=[].filter.call(f.querySelectorAll('[required]'),function(i){{var v=!i.value.trim();i.setAttribute('aria-invalid',v);return v}});
 if(bad.length){{bad[0].focus();st.className='q-status err';st.textContent={json.dumps(q['req'])}+': '+bad.map(function(i){{return i.closest('label').querySelector('span').firstChild.textContent.trim()}}).join('، ');return}}
 b.disabled=true;b.textContent={json.dumps(q['sending'])};
 var ac=window.AbortController?new AbortController():null,tm=setTimeout(function(){{if(ac)ac.abort()}},20000);
 fetch(f.dataset.ajax,{{method:'POST',body:new FormData(f),headers:{{Accept:'application/json'}},signal:ac?ac.signal:undefined}}).then(function(r){{clearTimeout(tm);return r.json()}})
 .then(function(d){{if(String(d.success)!=='true')throw 0;f.reset();st.className='q-status ok';st.textContent={json.dumps(q['ok'])}}})
 .catch(function(){{clearTimeout(tm);st.className='q-status err';
  var body=[].map.call(f.querySelectorAll('.fld'),function(l){{var i=l.querySelector('input,select,textarea');return i&&i.value.trim()?l.querySelector('span').firstChild.textContent.trim()+': '+i.value.trim():''}}).filter(Boolean).join('\\n');
  var a=document.createElement('a');a.className='btn btn-outline q-mail';a.href='mailto:'+{json.dumps(mail)}+'?subject='+encodeURIComponent(f.querySelector('[name=subject],[name=_subject]').value)+'&body='+encodeURIComponent(body);a.textContent={json.dumps(q['mailbtn'])};
  st.textContent={json.dumps(q['err'])};st.appendChild(document.createElement('br'));st.appendChild(a)}})
 .then(function(){{b.disabled=false;b.innerHTML=lbl}})}});
f.addEventListener('input',function(ev){{if(ev.target.value.trim())ev.target.removeAttribute('aria-invalid')}})}})();</script>"""

def home(lang):
    t = T[lang]; up = '../'
    n = len(P)
    stats = ''.join(f'<div class="stat"><b>{v if v else n}</b><span>{l}</span></div>' for l, v in t['st'])
    lis = ''.join(f'<li>{x}</li>' for x in t['about_li'])
    svcs = ''.join(f'''<div class="svc"><img src="{up}assets/img/{img}.jpg" alt="{e(h)}" loading="lazy" width="1200" height="800"><div><span class="num">0{i+1}</span><h3>{h}</h3><p>{p}</p><ul>{''.join(f"<li>{x}</li>" for x in ul)}</ul></div></div>''' for i, (h, p, ul, img) in enumerate(t['svc']))
    feats = ''.join(f'<div><b>{b}</b><span>{s}</span></div>' for b, s in t['feat'])
    cards = ''.join(card(o, lang, up) for o in [x for x in P if x['featured']][:6])
    logos = sorted(os.listdir(ROOT / 'assets/clients'))
    lrow = ''.join(f'<img src="{up}assets/clients/{f}" alt="{e(CLIENTS.get(f.rsplit(".", 1)[0], ""))}" loading="lazy" width="130" height="130">' for f in logos)
    lrow2 = ''.join(f'<img src="{up}assets/clients/{f}" alt="" aria-hidden="true" loading="lazy" width="130" height="130">' for f in logos)
    body = f'''
<section class="hero" style="padding:0"><img src="{up}assets/img/hero.jpg" srcset="{up}assets/img/hero-800.jpg 800w, {up}assets/img/hero-1400.jpg 1400w, {up}assets/img/hero.jpg 2200w" sizes="100vw" alt="" fetchpriority="high" width="2200" height="1467">
<div class="wrap"><span class="eyebrow">{t['hero_eye']}</span><h1>{t['hero_h']}</h1><p>{t['hero_p']}</p>
<div class="ctas"><a class="btn btn-primary" href="{up}{lang}/projects/">{t['hero_b1']} {ARROW}</a><a class="btn btn-ghost" href="#about">{t['hero_b2']}</a></div></div></section>
<div class="wrap"><div class="stats">{stats}</div></div>

<section id="about"><div class="wrap split">
<div class="photo-stack"><img src="{up}assets/img/scada-room.jpg" alt="{'SCADA control room' if lang=='en' else 'غرفة تحكم SCADA'}" loading="lazy" width="1400" height="933"><div class="badge"><b>{t['badge'][0]}</b><span>{t['badge'][1]}</span></div></div>
<div><span class="eyebrow">{t['about_eye']}</span><h2 class="title">{t['about_h']}</h2><p class="lead">{t['about_p']}</p><ul class="checks">{lis}</ul>
<a class="btn btn-outline" href="#services">{t['more_about']} {ARROW}</a></div>
</div></section>

<section id="services" class="pale"><div class="wrap">
<span class="eyebrow">{t['svc_eye']}</span><h2 class="title">{t['svc_h']}</h2>
<div class="svc-grid">{svcs}</div></div></section>

<section><div class="wrap">
<div class="head-row"><div><span class="eyebrow">{t['proj_eye']}</span><h2 class="title">{t['proj_h']}</h2></div><a class="btn btn-outline" href="{up}{lang}/projects/">{t['all_proj']} {ARROW}</a></div>
<div class="grid" style="margin-top:36px">{cards}</div></div></section>
{chart(lang)}

<section class="band"><img src="{up}assets/img/workshop.jpg" alt="" loading="lazy" width="1400" height="1050"><div class="wrap band-grid">
<div><span class="eyebrow" style="color:#7CC4FF">{t['band_eye']}</span><h2 class="title">{t['band_h']}</h2><p class="lead" style="color:#DCE8FF">{t['band_p']}</p></div>
<div class="feat">{feats}</div></div></section>

<section class="pale"><div class="wrap">
<div class="partners"><img src="{up}assets/img/schneider-alliance-certified-logo.png" alt="Schneider Electric Alliance Certified Industrial Automation System Integrator" width="163" height="130" loading="lazy"><div><h3>{t['part_h']}</h3><p>{t['part_p']}</p></div></div>
<div style="margin-top:80px;text-align:center"><span class="eyebrow">{t['cli_eye']}</span><h2 class="title">{t['cli_h']}</h2></div>
<div class="logos"><div class="row">{lrow}{lrow2}</div></div>
</div></section>

{quote(lang)}
'''
    return page(lang, '', t['title_home'], t['desc_home'], body, 'home', '', 1)

def projects(lang):
    t = T[lang]; up = '../../'
    secbtn = ''.join(f'''<button class="sec-btn" type="button" aria-pressed="false" data-s="{s}"><span class="ic">{ICON[s]}</span><span><b>{t['sec'][s][0]}</b><small>{count(sum(1 for o in P if o['sec']==s), lang)} · {t['sec'][s][1]}</small></span></button>''' for s in SECTIONS)
    groups = ''
    for s in SECTIONS:
        for ty in TYPES:
            items = [o for o in P if o['sec'] == s and o['type'] == ty]
            if not items: continue
            groups += f'''<div class="group" data-s="{s}" data-t="{ty}" id="{s}-{ty}"><div class="subhead"><h2>{t['typ'][ty]}</h2><span class="cnt">{count(len(items), lang)}</span></div>
<div class="grid">{''.join(card(o, lang, up) for o in items)}</div></div>'''
    chips = f'<button class="chip on" type="button" aria-pressed="true" data-t="*">{t["all_types"]}</button>' + ''.join(f'<button class="chip" type="button" aria-pressed="false" data-t="{ty}">{t["typ"][ty]} <i></i></button>' for ty in TYPES)
    yrs = sorted({o['year'] for o in P if o['year']}, reverse=True)
    govs = sorted({o['gov'] for o in P if o['gov'] in GOV}, key=lambda k: gname(k, lang))
    ysel = f'<select class="fsel" data-f="y" aria-label="{t["d_year"]}"><option value="">{t["all_years"]}</option>' + ''.join(f'<option value="{y}">{y}</option>' for y in yrs) + '</select>'
    gsel = f'<select class="fsel" data-f="g" aria-label="{t["d_gov"]}"><option value="">{t["all_govs"]}</option>' + ''.join(f'<option value="{k}">{gname(k, lang)}</option>' for k in govs) + '</select>'
    body = f"""
<div class="phero"><img src="{up}assets/img/engineer-plant.jpg" alt="" width="1400" height="933"><div class="wrap" style="padding-bottom:40px">
<div class="crumb"><a href="{up}{lang}/">{t['home']}</a> / {t['proj_title']}</div><h1>{t['proj_title']}</h1><p class="lead" style="color:#C9D4EA;margin-top:10px">{t['proj_lead']}</p></div></div>
<section style="padding-top:0"><div class="wrap">
<div class="sections">{secbtn}</div>
<div class="subs">{chips}</div>
<div class="filters">{gsel}{ysel}<div class="search"><input type="search" name="q" autocomplete="off" placeholder="{t['search']}" aria-label="{t['search']}"></div></div>
<div id="groups">{groups}</div><div class="empty">{t['empty']}</div><p class="sr" id="res" aria-live="polite"></p>
</div></section>
<script>
(function(){{
 var S='automation',Ty='*',Y='',G='',q='',L=document.documentElement.lang;
 function cnt(n){{if(L==='en')return n+' project'+(n===1?'':'s');if(n===1)return 'مشروع واحد';if(n===2)return 'مشروعان';var m=n%100;return n+(m>=3&&m<=10?' مشاريع':' مشروعًا')}}
 var secs=[].slice.call(document.querySelectorAll('.sec-btn')),chips=[].slice.call(document.querySelectorAll('.chip')),groups=[].slice.call(document.querySelectorAll('.group')),inp=document.querySelector('.search input'),
     ys=document.querySelector('.fsel[data-f=y]'),gs=document.querySelector('.fsel[data-f=g]');
 function hit(c){{return (!q||c.dataset.q.indexOf(q)>-1)&&(!Y||c.dataset.y===Y)&&(!G||c.dataset.g===G)}}
 function apply(push){{
  secs.forEach(function(b){{var on=b.dataset.s===S;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)}});
  ys.value=Y;gs.value=G;
  chips.forEach(function(c){{var on=c.dataset.t===Ty;c.classList.toggle('on',on);c.setAttribute('aria-pressed',on);
    if(c.dataset.t!=='*'){{var n=[].filter.call(document.querySelectorAll('.group[data-s="'+S+'"][data-t="'+c.dataset.t+'"] .card'),hit).length;c.style.display=n?'':'none';c.querySelector('i').textContent=n}}}});
  var shown=0;
  groups.forEach(function(g){{
    var ok=g.dataset.s===S&&(Ty==='*'||g.dataset.t===Ty),n=0;
    g.querySelectorAll('.card').forEach(function(c){{var m=hit(c);c.style.display=m?'':'none';if(m)n++}});
    g.querySelector('.cnt').textContent=cnt(n);g.style.display=ok&&n?'':'none';if(ok)shown+=n;
  }});
  document.querySelector('.empty').style.display=shown?'none':'block';
  if(push)document.getElementById('res').textContent=shown?cnt(shown):document.querySelector('.empty').textContent;
  if(push)history.replaceState(null,'',location.pathname+(q?'?q='+encodeURIComponent(q):'')+'#'+S+'/'+(Ty==='*'?'all':Ty)+(Y?'/'+Y:'')+(G?'/'+G:''));
 }}
 function fromHash(){{var h=location.hash.slice(1).split('/');if(h[0]==='automation'||h[0]==='electromechanical')S=h[0];Ty=['wwtp','wtp','lifting'].indexOf(h[1])>-1?h[1]:'*';Y='';G='';
   h.slice(2).forEach(function(x){{if(/^\d{{4}}$/.test(x))Y=x;else if(gs.querySelector('option[value="'+x+'"]'))G=x}});apply(false)}}
 secs.forEach(function(b){{b.onclick=function(){{S=b.dataset.s;Ty='*';apply(true)}}}});
 chips.forEach(function(c){{c.onclick=function(){{Ty=c.dataset.t;apply(true)}}}});
 ys.onchange=function(){{Y=ys.value;apply(true)}};gs.onchange=function(){{G=gs.value;apply(true)}};
 inp.oninput=function(){{q=inp.value.trim().toLowerCase();apply(true)}};
 var q0=new URLSearchParams(location.search).get('q');if(q0){{inp.value=q0;q=q0.trim().toLowerCase()}}
 window.addEventListener('hashchange',fromHash);fromHash();
}})();
</script>"""
    return page(lang, 'projects/', f"{t['proj_title']} | RMG", t['proj_lead'], body, 'projects', 'projects/', 2)

def detail(o, lang):
    t = T[lang]; up = '../../'
    title = o['te'] if lang == 'en' else o['ta']
    rich = o['xe'] if lang == 'en' else o['xa']
    rel = [x for x in P if x['sec'] == o['sec'] and x['type'] == o['type'] and x['slug'] != o['slug']][:3]
    relh = ''.join(card(x, lang, up) for x in rel)
    body = f'''
<div class="phero"><img src="{up}{o['img']}" alt="" width="720" height="576"><div class="wrap">
<div class="crumb"><a href="{up}{lang}/">{t['home']}</a> / <a href="{up}{lang}/projects/">{t['proj_title']}</a> / <a href="{up}{lang}/projects/#{o['sec']}/{o['type']}">{t['typ'][o['type']]}</a></div>
<h1 style="font-size:clamp(26px,3.4vw,42px);text-transform:none;max-width:900px">{e(title)}</h1></div></div>
<section style="padding-top:60px"><div class="wrap detail">
<div><img class="cover" src="{up}{o['img']}" alt="{e(title)}" width="720" height="576"><div class="rich" style="margin-top:36px">{rich}</div>{gallery(o, up, title)}</div>
<aside class="side">
<div class="box"><ul class="facts"><li>{t['d_section']}: <b>{t['sec'][o['sec']][0]}</b></li><li>{t['d_type']}: <b>{t['typ'][o['type']]}</b></li>{f"<li>{t['d_gov']}: <b>{gname(o['gov'], lang)}</b></li>" if o['gov'] in GOV else ''}{f"<li>{t['d_year']}: <b>{o['year']}</b></li>" if o['year'] else ''}</ul></div>
<div class="box" style="background:var(--blue);color:#fff"><h4 style="color:#fff;font-size:20px">{t['d_quote']}</h4><p style="color:#DCE8FF;font-size:15px;margin-bottom:18px">{t['d_quote_p']}</p><a class="btn" style="background:#fff;color:var(--blue)" href="{up}{lang}/#quote">{t['cta_b']} {ARROW}</a></div>
<a class="btn btn-outline" href="{up}{lang}/projects/#{o['sec']}/{o['type']}">{t['back']}</a>
</aside></div></section>
{f'<section class="pale"><div class="wrap"><h2 class="title" style="font-size:28px">{t["related"]}</h2><div class="grid" style="margin-top:28px">{relh}</div></div></section>' if rel else ''}'''
    return page(lang, f"projects/{o['slug']}.html", f"{title} | RMG", plain(rich), body, 'projects', f"projects/{o['slug']}.html", 2, o['img'])

def photo(src, dst, w):
    src = ROOT / str(src).lstrip('/')
    if not src.is_file():
        src = ROOT / 'assets/img/placeholder.jpg'
    if Image is None:
        shutil.copy(src, dst); return
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    im.thumbnail((w, w))
    im.save(dst, quality=74, optimize=True, progressive=True)

def gallery(o, up, title):
    if not o['gal']: return ''
    imgs = ''.join(f'<a href="{up}{g}" target="_blank"><img src="{up}{g}" alt="{e(title)}" loading="lazy" width="1600" height="1200"></a>' for g in o['gal'])
    return f'<div class="gallery">{imgs}</div>'

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT).mkdir()
    shutil.copytree(ROOT / 'assets', OUT / 'assets', ignore=shutil.ignore_patterns('uploads'))
    for w in (800, 1400):  # smaller hero for phones and laptops
        photo('assets/img/hero.jpg', OUT / f'assets/img/hero-{w}.jpg', w)
    (OUT / 'assets/p').mkdir()
    for o in P:
        photo(o['cover'], OUT / o['img'], 900)
        for src, dst in zip(o['gallery'], o['gal']):
            photo(src, OUT / dst, 1600)
    for lang in ('en', 'ar'):
        d = OUT / lang / 'projects'; d.mkdir(parents=True)
        (OUT / lang / 'index.html').write_text(home(lang), encoding='utf-8')
        (d / 'index.html').write_text(projects(lang), encoding='utf-8')
        for o in P:
            (d / f"{o['slug']}.html").write_text(detail(o, lang), encoding='utf-8')
    (OUT / 'index.html').write_text('<!doctype html><meta charset="utf-8"><title>RMG</title><script>location.replace(((navigator.languages||[navigator.language||""])[0]||"").slice(0,2)==="ar"?"ar/":"en/")</script><a href="en/">English</a> · <a href="ar/">العربية</a>', encoding='utf-8')
    urls = [''] + ['projects/'] + [f"projects/{o['slug']}.html" for o in P]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u in urls:
        for lang in ('en', 'ar'):
            sm.append(f'<url><loc>https://rmg-eg.com/{lang}/{u}</loc><xhtml:link rel="alternate" hreflang="en" href="https://rmg-eg.com/en/{u}"/><xhtml:link rel="alternate" hreflang="ar" href="https://rmg-eg.com/ar/{u}"/></url>')
    sm.append('</urlset>')
    (OUT / 'sitemap.xml').write_text('\n'.join(sm), encoding='utf-8')
    (OUT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n' if PREVIEW else 'User-agent: *\nAllow: /\nSitemap: https://rmg-eg.com/sitemap.xml\n')
    print('built', sum(1 for _ in OUT.rglob('*.html')), 'pages')

if __name__ == '__main__':
    main()
