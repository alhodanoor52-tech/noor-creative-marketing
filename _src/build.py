#!/usr/bin/env python3
"""Build the site pages from _src/.

Run from the repo root:  python3 -I _src/build.py

- _src/home.html (bilingual source)  ->  index.html (Arabic) and en/index.html (English)
- SERVICES below                      ->  <slug>/index.html (Arabic service pages)

Edit the source files here, then rebuild. Do not edit the generated pages by hand.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://alhodanoor52-tech.github.io/noor-creative-marketing/"
WA_NUMBER = "962788218638"

GTAG = """<!-- Google tag -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-5MSWQ8QN"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>"""


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        f.write(text)


def wa_link(msg):
    from urllib.parse import quote
    return "https://wa.me/%s?text=%s" % (WA_NUMBER, quote(msg))


# ---------------------------------------------------------------- home pages
def build_home():
    src = open(os.path.join(ROOT, "_src/home.html"), encoding="utf8").read()
    hreflang = (
        '<link rel="alternate" hreflang="ar" href="%s">\n'
        '<link rel="alternate" hreflang="en" href="%sen/">\n'
        '<link rel="alternate" hreflang="x-default" href="%s">' % (BASE, BASE, BASE)
    )

    # Arabic
    ar = re.sub(r'<span class="en">.*?</span>', "", src, flags=re.S)
    ar = ar.replace("{{OTHER_HREF}}", "en/").replace("{{OTHER_LANG}}", "en").replace("{{OTHER_LABEL}}", "EN")
    ar = ar.replace('<link rel="canonical"', hreflang + '\n<link rel="canonical"', 1)
    write("index.html", ar)

    # English
    en = re.sub(r'<span class="ar">.*?</span>', "", src, flags=re.S)
    en = en.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">', 1)
    en = en.replace("{{OTHER_HREF}}", "../").replace("{{OTHER_LANG}}", "ar").replace("{{OTHER_LABEL}}", "عربي")
    head_swaps = [
        (r"<title>.*?</title>", "<title>Social Media Management in Jordan &amp; the Gulf | Noor Creative Marketing</title>"),
        (r'<meta name="description" content="[^"]*">',
         '<meta name="description" content="Amman-based social media management for businesses in Jordan, Saudi Arabia and the Gulf: content plans, design, reels and Meta ads, reviewed weekly. Message us on WhatsApp.">'),
        (r'<link rel="canonical" href="[^"]*">', hreflang + '\n<link rel="canonical" href="%sen/">' % BASE),
        (r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%sen/">' % BASE),
        (r'<meta property="og:locale" content="[^"]*">\n<meta property="og:locale:alternate" content="[^"]*">',
         '<meta property="og:locale" content="en_US">\n<meta property="og:locale:alternate" content="ar_JO">'),
        (r'<meta property="og:title" content="[^"]*">',
         '<meta property="og:title" content="Social Media Management in Jordan &amp; the Gulf | Noor Creative Marketing">'),
        (r'<meta property="og:description" content="[^"]*">',
         '<meta property="og:description" content="We plant your brand on social media and tend it until it bears clients.">'),
    ]
    for pat, rep in head_swaps:
        en, n = re.subn(pat, lambda m, r=rep: r, en, count=1)
        assert n == 1, pat
    # English structured data
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', en, re.S).group(1))
    ld["description"] = "Social media management for businesses in Jordan and the Gulf: content plans, post design and visual identity, reels, Meta ads and SEO."
    ld["url"] = BASE + "en/"
    ld["hasOfferCatalog"]["name"] = "Digital marketing services"
    names = ["Social media management", "Post design and visual identity", "Meta ad campaigns",
             "AI-powered reels and video", "Search visibility (SEO)", "Websites and digital invitations"]
    for item, n in zip(ld["hasOfferCatalog"]["itemListElement"], names):
        item["itemOffered"]["name"] = n
    en = re.sub(r'(<script type="application/ld\+json">).*?(</script>)',
                lambda m: m.group(1) + "\n" + json.dumps(ld, ensure_ascii=False, indent=1) + "\n" + m.group(2), en, count=1, flags=re.S)
    # relative paths one level up
    en = re.sub(r'((?:src|href|poster|data-full)=")(?!https?:|#|mailto:|//|data:|\.\./)([^"]+")', r"\1../\2", en)
    write("en/index.html", en)


# ------------------------------------------------------------- service pages
EX = {
    "awj": ("images/awj/medical.jpg", "إدارة صفحة كاملة", "أوج لتجارة الألبسة المهنية",
            "محتوى أسبوعي وتصاميم وريلز وإعلانات ممولة لشركة زيّ موحّد تخاطب الشركات في الأردن والسعودية.",
            "https://www.instagram.com/uniform_awg_uniform/"),
    "sns": ("images/sns/02.jpg", "إدارة صفحة كاملة", "سوبرماركت ستوب اند شوب",
            "محتوى يعرّف بأقسام السوبرماركت ومنتجاته، مع التصميم والإعلانات الممولة.",
            "https://www.facebook.com/profile.php?id=100089222906176"),
    "ameed": ("images/ameed/reel-poster.jpg", "فكرة تخيّلية", "بن العميد: من أوّل حبّة لصباح عمّان",
              "إعلان سينمائي تخيّلي أنتجناه بالكامل بالذكاء الاصطناعي، بمونتاج على الإيقاع وموسيقى أصلية.",
              "https://www.instagram.com/reel/DfB67dAigcS/"),
    "shahwan": ("images/shahwan/reel-poster.jpg", "فكرة تخيّلية", "مفروشات شهوان: كتالوج بتطلع منه الكراسي",
                "إعلان منتج تخيّلي بالذكاء الاصطناعي، كل كرسي يطلع من صفحة الكتالوج ويصير حقيقياً.",
                "https://www.instagram.com/reel/DfGwfRhsbrh/"),
    "awjsite": ("images/shot-awj.jpg", "موقع إلكتروني", "موقع أوج وكتالوج المنتجات",
                "موقع تعريفي بكتالوج للأقسام وزر طلب عرض سعر عبر واتساب.", "awj/"),
    "invite": ("images/shot-invitation.jpg", "دعوة رقمية", "دعوة زفاف إلكترونية",
               "نموذج دعوة تفاعلية بموسيقى وتفاصيل الحفل، تُفتح من رابط واحد على الجوال.", "invitation/"),
}

SERVICES = [
    {
        "slug": "social-media-management",
        "name": "إدارة صفحات السوشال ميديا",
        "title": "إدارة صفحات السوشال ميديا شهرياً في الأردن والخليج | Noor",
        "desc": "إدارة صفحات فيسبوك وإنستغرام للشركات: خطة محتوى أسبوعية، تصميم، ريلز، متابعة الرسائل والتعليقات، وإعلانات ممولة عند الحاجة. راسلونا على واتساب.",
        "h1": "خدمة إدارة صفحات فيسبوك وإنستغرام للشركات",
        "lead": "نتولّى صفحتكم على فيسبوك وإنستغرام بالكامل، من خطة المحتوى حتى الرد على الرسائل، ونراجع النتائج معكم كل أسبوع.",
        "includes": ["خطة محتوى أسبوعية واضحة ترونها قبل التنفيذ", "تصميم المنشورات بهوية علامتكم",
                     "ريلز وفيديو، ومنها ريلز بالذكاء الاصطناعي دون تصوير", "نشر منتظم على فيسبوك وإنستغرام",
                     "متابعة الرسائل والتعليقات", "إعلانات ممولة على ميتا عند الحاجة", "مراجعة النتائج أسبوعياً وتطوير الخطة"],
        "examples": ["awj", "sns"],
        "faq": [
            ("ماذا تشمل إدارة صفحات السوشال ميديا؟", "خطة محتوى أسبوعية، تصميم المنشورات، الريلز، النشر المنتظم على فيسبوك وإنستغرام، متابعة الرسائل والتعليقات، والإعلانات الممولة عند الحاجة، مع مراجعة النتائج كل أسبوع."),
            ("هل تديرون صفحات شركات خارج الأردن؟", "نعم. نعمل من عمّان عن بُعد مع شركات في الأردن والسعودية ودول الخليج، والتواصل كله عبر واتساب."),
            ("هل يُنشر شيء دون موافقتنا؟", "لا. ترون الخطة والتصاميم قبل النشر، ولا نصرف أي ميزانية إعلانية قبل موافقتكم."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن إدارة صفحات السوشال ميديا لمشروعي",
    },
    {
        "slug": "branding",
        "name": "تصميم المنشورات والهوية البصرية",
        "title": "تصميم هوية بصرية ومنشورات سوشال ميديا | Noor",
        "desc": "لوغو وألوان وقوالب منشورات جاهزة تجعل علامتكم معروفة من أول نظرة، وتبقى متّسقة في كل منشور وإعلان. راسلونا على واتساب.",
        "h1": "تصميم الهوية البصرية والمنشورات",
        "lead": "هوية واضحة تجعل علامتكم معروفة من أول نظرة، وتبقى متّسقة في كل منشور وإعلان.",
        "includes": ["تصميم اللوغو", "ألوان وخطوط العلامة", "قوالب منشورات جاهزة للاستخدام",
                     "تصاميم منشورات السوشال ميديا", "بطاقات وتصاميم للمناسبات والعروض"],
        "examples": ["awj", "invite"],
        "faq": [
            ("هل يمكن طلب التصميم وحده دون إدارة الصفحة؟", "نعم. تختارون خدمة واحدة أو الإدارة الكاملة، والهوية تبقى متّسقة في كل الحالات."),
            ("كيف نبدأ بتصميم الهوية؟", "رسالة واتساب عن مشروعكم وجمهوركم تكفي، ونقترح عليكم الخطوة الأنسب."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن تصميم الهوية البصرية والمنشورات",
    },
    {
        "slug": "meta-ads",
        "name": "حملات إعلانات ميتا",
        "title": "إعلانات فيسبوك وإنستغرام الممولة | Noor",
        "desc": "حملات إعلانات ميتا تستهدف عملاءكم الفعليين في الأردن والسعودية والخليج، مع تحسين مستمر للميزانية ولا صرف قبل موافقتكم. راسلونا على واتساب.",
        "h1": "إعلانات فيسبوك وإنستغرام الممولة",
        "lead": "حملات إعلانية على ميتا تستهدف عملاءكم الفعليين، مع تحسين مستمر للميزانية، ولا نصرف أي مبلغ قبل موافقتكم.",
        "includes": ["تحديد الجمهور المستهدف حسب نشاطكم ومنطقتكم", "تصميم الإعلان وكتابة نصّه",
                     "تشغيل الحملة على فيسبوك وإنستغرام", "متابعة الأداء وتحسين الميزانية باستمرار",
                     "مراجعة النتائج معكم وتطوير الحملة"],
        "examples": ["awj", "sns"],
        "faq": [
            ("هل تُصرف ميزانية الإعلان دون موافقتنا؟", "لا. نعرض عليكم خطة الحملة أولاً، ولا يُصرف أي مبلغ قبل موافقتكم."),
            ("هل تستهدفون جمهوراً خارج الأردن؟", "نعم، نستهدف الجمهور المناسب لنشاطكم في الأردن والسعودية ودول الخليج."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن إعلانات فيسبوك وإنستغرام الممولة",
    },
    {
        "slug": "reels",
        "name": "ريلز وفيديو بالذكاء الاصطناعي",
        "title": "ريلز وفيديو إعلاني بالذكاء الاصطناعي | Noor",
        "desc": "فكرة وسكربت ومونتاج، وريلز وإعلانات سينمائية مولّدة بالذكاء الاصطناعي دون الحاجة لتصوير. شاهدوا أمثلة وراسلونا على واتساب.",
        "h1": "ريلز وفيديو إعلاني بالذكاء الاصطناعي",
        "lead": "من الفكرة والسكربت حتى المونتاج، ننتج ريلز وإعلانات سينمائية بالذكاء الاصطناعي دون الحاجة لتصوير.",
        "includes": ["فكرة الفيديو والسكربت", "توليد اللقطات بالذكاء الاصطناعي", "مونتاج على الإيقاع",
                     "موسيقى وموشن للوغو", "مقاسات جاهزة للريلز والستوري"],
        "examples": ["ameed", "shahwan"],
        "faq": [
            ("هل نحتاج إلى تصوير لإنتاج الريلز؟", "ليس بالضرورة. ننتج ريلز وفيديو إعلاني بالذكاء الاصطناعي دون الحاجة لتصوير."),
            ("هل الإعلانات المعروضة هنا لعملاء فعليين؟", "إعلانا بن العميد وشهوان فكرتان تخيّليتان من إنتاجنا لعرض أسلوبنا، وليسا حملتين بتكليف من العلامتين."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن إنتاج ريلز وفيديو إعلاني",
    },
    {
        "slug": "seo",
        "name": "تحسين الظهور في جوجل (SEO)",
        "title": "تحسين الظهور في جوجل (SEO) في الأردن والخليج | Noor",
        "desc": "نساعدكم على الظهور عندما يبحث العميل عن خدماتكم في جوجل: عناوين ووصف الصفحات، الربط مع Search Console وAnalytics، ومحتوى يجيب عن أسئلة العملاء.",
        "h1": "تحسين الظهور في جوجل (SEO)",
        "lead": "نساعدكم على الظهور عندما يبحث العميل عن خدماتكم، ونقيس ما يحدث بأدوات Google نفسها.",
        "includes": ["مراجعة عناوين الصفحات ووصفها وعناوينها الداخلية", "إضافة البيانات المنظّمة لتعريف Google بنشاطكم",
                     "ربط الموقع بـ Google Search Console وGoogle Analytics", "إرسال خريطة الموقع وطلب الفهرسة",
                     "محتوى وأسئلة شائعة تجيب عن أسئلة عملائكم"],
        "examples": ["awjsite"],
        "faq": [
            ("متى تظهر نتائج تحسين الظهور؟", "يحتاج Google عادةً من أيام إلى أسابيع لفهرسة التعديلات، والنتائج تُقاس في Search Console وليست مضمونة بترتيب معيّن."),
            ("هل تعملون على مواقع موجودة؟", "نعم، نبدأ بمراجعة الموقع الحالي ونقترح التعديلات قبل تنفيذها."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن تحسين ظهور موقعي في جوجل",
    },
    {
        "slug": "websites",
        "name": "مواقع ودعوات رقمية",
        "title": "تصميم مواقع تعريفية ودعوات إلكترونية | Noor",
        "desc": "مواقع تعريفية بكتالوج منتجات وزر طلب عبر واتساب، ودعوات مناسبات إلكترونية تفاعلية تُفتح من رابط واحد. شاهدوا أمثلة وراسلونا على واتساب.",
        "h1": "مواقع تعريفية ودعوات رقمية",
        "lead": "مواقع تعريفية بكتالوج وزر طلب عبر واتساب، ودعوات مناسبات تفاعلية تُرسل برابط واحد.",
        "includes": ["موقع تعريفي سريع على الجوال", "كتالوج للمنتجات أو الأقسام", "زر طلب أو استفسار عبر واتساب",
                     "دعوات مناسبات إلكترونية بموسيقى وتفاصيل الحفل"],
        "examples": ["awjsite", "invite"],
        "faq": [
            ("هل يعمل الموقع جيداً على الجوال؟", "نعم، نصمم المواقع والدعوات للجوال أولاً لأن معظم الزوار يفتحونها منه."),
            ("كيف يتواصل العملاء من الموقع؟", "بزر واتساب برسالة جاهزة، فيصلكم الاستفسار مباشرة."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن تصميم موقع أو دعوة رقمية",
    },
]

def _wa_symbol():
    src = open(os.path.join(ROOT, "_src/home.html"), encoding="utf8").read()
    return re.search(r'<symbol id="i-wa".*?</symbol>', src, re.S).group(0)


ICONS = None  # filled in build_services()


def service_page(svc):
    slug, url = svc["slug"], BASE + svc["slug"] + "/"
    esc = html.escape
    wa = wa_link(svc["wa"])
    ld = [
        {"@context": "https://schema.org", "@type": "Service", "name": svc["name"], "description": svc["desc"],
         "url": url, "serviceType": svc["name"], "inLanguage": "ar",
         "provider": {"@type": "ProfessionalService", "@id": BASE + "#business", "name": "Noor Creative Marketing", "url": BASE},
         "areaServed": [{"@type": "Country", "name": n} for n in ["Jordan", "Saudi Arabia", "United Arab Emirates", "Kuwait", "Qatar", "Bahrain", "Oman"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": svc["name"], "item": url}]},
    ]
    includes = "\n".join("        <li>%s</li>" % esc(x) for x in svc["includes"])
    exs = []
    for key in svc["examples"]:
        img, tag, title, text, link = EX[key]
        href = link if link.startswith("http") else "../" + link
        ext = ' target="_blank" rel="noopener"' if link.startswith("http") else ""
        exs.append('        <a class="ex" href="%s"%s><img src="../%s" alt="%s" loading="lazy"><div><span class="tag">%s</span><h3>%s</h3><p>%s</p></div></a>'
                   % (href, ext, img, esc(title), esc(tag), esc(title), esc(text)))
    faq = "\n".join('        <details class="qa"><summary><h3>%s</h3></summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in svc["faq"])
    others = "\n".join('        <a href="../%s/">%s</a>' % (o["slug"], esc(o["name"])) for o in SERVICES if o["slug"] != slug)
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
{GTAG}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(svc["title"])}</title>
<meta name="description" content="{esc(svc["desc"])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Noor Creative Marketing">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ar_JO">
<meta property="og:title" content="{esc(svc["title"])}">
<meta property="og:description" content="{esc(svc["desc"])}">
<meta property="og:image" content="{BASE}images/logo.png">
<meta name="twitter:card" content="summary">
<link rel="icon" href="../images/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@600;800&family=IBM+Plex+Sans+Arabic:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/site.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
{ICONS}
<header class="top">
  <div class="wrap">
    <a class="brand-logo" href="../" aria-label="Noor Creative Marketing"><img src="../images/logo.png" alt="Noor Creative Marketing"></a>
    <nav class="menu" id="menu">
      <a href="../#services">الخدمات</a>
      <a href="../#work">أعمالنا</a>
      <a href="../#faq">أسئلة شائعة</a>
      <a href="#contact">تواصلوا معنا</a>
    </nav>
    <div class="top-actions">
      <a class="top-wa wa" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>واتساب</a>
      <button class="burger" id="burger" type="button" aria-label="القائمة" aria-expanded="false"><i></i><i></i><i></i></button>
    </div>
  </div>
</header>

<main>
  <section class="page-hero">
    <div class="wrap">
      <nav class="crumbs" aria-label="مسار التنقل"><a href="../">الرئيسية</a> ‹ <a href="../#services">الخدمات</a> ‹ {esc(svc["name"])}</nav>
      <h1 class="display">{esc(svc["h1"])}</h1>
      <p class="lead">{esc(svc["lead"])}</p>
      <div class="hero-cta"><a class="btn btn-ink wa" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>راسلونا على واتساب</a></div>
    </div>
  </section>

  <section class="sec band tint">
    <div class="wrap">
      <h2 class="display">ماذا تشمل الخدمة</h2>
      <ul class="checks">
{includes}
      </ul>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <h2 class="display">أمثلة من أعمالنا</h2>
      <div class="ex-grid">
{chr(10).join(exs)}
      </div>
      <p style="margin-top:18px"><a class="svc-more" href="../#work">كل أعمالنا ←</a></p>
    </div>
  </section>

  <section class="sec band tint">
    <div class="wrap">
      <h2 class="display">كيف نبدأ معكم</h2>
      <ol class="steps-mini">
        <li><b>نتعرّف على مشروعكم</b>جمهوركم، منتجاتكم، وما تريدون تحقيقه.</li>
        <li><b>نجهّز الخطة</b>خطة واضحة ترونها قبل التنفيذ.</li>
        <li><b>ننفّذ بعد موافقتكم</b>لا ننشر ولا نصرف أي ميزانية قبل موافقتكم.</li>
        <li><b>نراجع النتائج</b>نقيس ما نجح ونطوّر الخطة باستمرار.</li>
      </ol>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <h2 class="display">أسئلة شائعة</h2>
      <div class="faq">
{faq}
      </div>
    </div>
  </section>

  <section class="sec band tint">
    <div class="wrap">
      <h2 class="display">خدمات أخرى</h2>
      <div class="other">
{others}
      </div>
    </div>
  </section>

  <section id="contact" style="padding-bottom:24px">
    <div class="wrap">
      <div class="contact">
        <div>
          <h2 class="display">احكولنا عن مشروعكم</h2>
          <p>رسالة واتساب واحدة تكفي، ونقترح عليكم الخطة الأنسب.</p>
        </div>
        <a class="btn wa" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>راسلونا على واتساب</a>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <img class="f-logo" src="../images/logo.png" alt="Noor Creative Marketing">
    <a href="../links/" style="color:inherit;font-weight:700;text-decoration:underline;text-underline-offset:4px">كل روابطنا</a>
    <small>© Noor Creative Marketing. عمّان، الأردن</small>
  </div>
</footer>
<script>
const menu = document.getElementById("menu"), burger = document.getElementById("burger");
burger.onclick = () => {{ const o = menu.classList.toggle("open"); burger.setAttribute("aria-expanded", o); }};
document.addEventListener("click", e => {{
  const a = e.target.closest("a.wa"); if (!a || !window.gtag) return;
  const where = a.closest("header") ? "header" : (a.closest("section") || {{}}).id || "page";
  gtag("event", "whatsapp_click", {{ link_location: where, service: "{slug}", page_language: "ar" }});
}});
</script>
</body>
</html>
"""


def build_services():
    global ICONS
    ICONS = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>\n%s\n</defs></svg>' % _wa_symbol()
    for svc in SERVICES:
        write(svc["slug"] + "/index.html", service_page(svc))


def build_sitemap():
    urls = ["", "en/"] + [s["slug"] + "/" for s in SERVICES] + ["awj/", "invitation/", "links/", "awj/links/"]
    body = "".join("  <url><loc>%s%s</loc></url>\n" % (BASE, u) for u in urls)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")


if __name__ == "__main__":
    build_home()
    build_services()
    build_sitemap()
    print("built")
