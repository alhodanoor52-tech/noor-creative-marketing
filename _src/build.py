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
<script async src="https://www.googletagmanager.com/gtag/js?id=G-0MWS78J2BC"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-0MWS78J2BC');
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
        (r"<title>.*?</title>", "<title>Digital Marketing Agency in Amman, Jordan &amp; the Gulf | Noor Creative Marketing</title>"),
        (r'<meta name="description" content="[^"]*">',
         '<meta name="description" content="Digital marketing agency in Amman: social media management, web design in Jordan, branding and Meta ads for businesses in Jordan, Saudi Arabia and the Gulf: content plans, design, reels and Meta ads, reviewed weekly. Message us on WhatsApp.">'),
        (r'<link rel="canonical" href="[^"]*">', hreflang + '\n<link rel="canonical" href="%sen/">' % BASE),
        (r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%sen/">' % BASE),
        (r'<meta property="og:locale" content="[^"]*">\n<meta property="og:locale:alternate" content="[^"]*">',
         '<meta property="og:locale" content="en_US">\n<meta property="og:locale:alternate" content="ar_JO">'),
        (r'<meta property="og:title" content="[^"]*">',
         '<meta property="og:title" content="Digital Marketing Agency in Amman, Jordan &amp; the Gulf | Noor Creative Marketing">'),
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
        "title": "إدارة حسابات التواصل الاجتماعي شهرياً في الأردن والخليج | Noor",
        "desc": "إدارة حسابات التواصل الاجتماعي للشركات (فيسبوك وإنستغرام): خطة محتوى أسبوعية، تصميم، ريلز، متابعة الرسائل والتعليقات، وإعلانات ممولة عند الحاجة. راسلونا على واتساب.",
        "h1": "خدمة إدارة صفحات فيسبوك وإنستغرام للشركات",
        "lead": "نتولّى إدارة حسابات التواصل الاجتماعي لشركتكم على فيسبوك وإنستغرام بالكامل، من خطة المحتوى حتى الرد على الرسائل، ونراجع النتائج معكم كل أسبوع.",
        "extra": [
            ("ماذا تستلمون كل شهر", [
                "خطة محتوى للشهر مقسّمة على الأسابيع، فيها أفكار المنشورات ومواعيدها، ترونها وتوافقون عليها قبل التنفيذ.",
                "منشورات مصمّمة بهوية علامتكم: ألوانكم وخطوطكم ولوغوكم، لتبقى الصفحة متّسقة ومعروفة.",
                "ريلز وفيديوهات قصيرة، منها ريلز بالذكاء الاصطناعي لا تحتاج تصويراً، وهي أكثر ما يصل لجمهور جديد.",
                "كتابة النصوص والهاشتاغات بلهجة تناسب جمهوركم في الأردن أو الخليج.",
                "نشر منتظم في الأوقات المناسبة على فيسبوك وإنستغرام.",
                "متابعة الرسائل والتعليقات حتى لا يضيع استفسار عميل.",
                "تقرير مختصر بالأرقام: الوصول والتفاعل والرسائل، وما نغيّره في الشهر التالي.",
            ]),
            ("باقات مرنة حسب حجم مشروعكم", [
                "باقة البداية: تصميم المنشورات وكتابة النصوص والنشر، لمن يريد حضوراً منتظماً ومرتباً.",
                "باقة النمو: كل ما سبق مع ريلز شهرية ومتابعة الرسائل والتعليقات.",
                "الإدارة الكاملة: كل ما سبق مع إدارة الإعلانات الممولة على ميتا ومراجعة أسبوعية للنتائج.",
                "عدد المنشورات والريلز يُحدد حسب نشاطكم وميزانيتكم، والسعر يصلكم على واتساب بعد التعرّف على مشروعكم.",
            ]),
            ("من أعمالنا: أوج وستوب اند شوب", [
                "أوج لتجارة الألبسة المهنية: ندير الصفحة بالكامل، من المحتوى الأسبوعي والتصاميم والريلز حتى الإعلانات الممولة، بمحتوى يخاطب الشركات والمدارس والمستشفيات في الأردن والسعودية.",
                "سوبرماركت ستوب اند شوب: إدارة كاملة للصفحة بمحتوى يعرّف بأقسام السوبرماركت ومنتجاته وعروضه، مع التصميم والإعلانات الممولة.",
            ]),
        ],
        "includes": ["خطة محتوى أسبوعية واضحة ترونها قبل التنفيذ", "تصميم المنشورات بهوية علامتكم",
                     "ريلز وفيديو، ومنها ريلز بالذكاء الاصطناعي دون تصوير", "نشر منتظم على فيسبوك وإنستغرام",
                     "متابعة الرسائل والتعليقات", "إعلانات ممولة على ميتا عند الحاجة", "مراجعة النتائج أسبوعياً وتطوير الخطة"],
        "examples": ["awj", "sns"],
        "faq": [
            ("ماذا تشمل إدارة صفحات السوشال ميديا؟", "خطة محتوى أسبوعية، تصميم المنشورات، الريلز، النشر المنتظم على فيسبوك وإنستغرام، متابعة الرسائل والتعليقات، والإعلانات الممولة عند الحاجة، مع مراجعة النتائج كل أسبوع."),
            ("هل تديرون صفحات شركات خارج الأردن؟", "نعم. نعمل من عمّان عن بُعد مع شركات في الأردن والسعودية ودول الخليج، والتواصل كله عبر واتساب."),
            ("هل يُنشر شيء دون موافقتنا؟", "لا. ترون الخطة والتصاميم قبل النشر، ولا نصرف أي ميزانية إعلانية قبل موافقتكم."),
            ("هل ميزانية الإعلانات من ضمن سعر الإدارة؟", "لا. أتعاب الإدارة مقابل التخطيط والتصميم والنشر والمتابعة، وميزانية الإعلان تُدفع لميتا مباشرة ويُتفق عليها منفصلة."),
            ("كم منشوراً في الشهر؟", "يحدده نشاطكم وأهدافكم. نقترح العدد المناسب في الخطة، ويمكن زيادته أو تقليله من شهر لآخر."),
        ],
        "wa": "مرحباً، أرغب بالاستفسار عن إدارة صفحات السوشال ميديا لمشروعي",
    },
    {
        "slug": "branding",
        "name": "تصميم المنشورات والهوية البصرية",
        "title": "تصميم هوية بصرية وتصميم شعار في عمّان | Noor",
        "desc": "تصميم شعار وهوية بصرية كاملة: لوغو وألوان وقوالب منشورات جاهزة تجعل علامتكم معروفة من أول نظرة، وتبقى متّسقة في كل منشور وإعلان. راسلونا على واتساب.",
        "h1": "تصميم هوية بصرية وتصميم شعار",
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
        "title": "دعوة زفاف الكترونية بتصميم خاص وتصميم مواقع | Noor",
        "desc": "دعوة زفاف الكترونية بتصميم خاص بموسيقى وتفاصيل الحفل وزر تأكيد حضور، ومواقع تعريفية بكتالوج وزر واتساب. دعوات مناسبات تفاعلية تُفتح من رابط واحد. شاهدوا أمثلة وراسلونا على واتساب.",
        "h1": "دعوة زفاف الكترونية بتصميم خاص، ومواقع تعريفية",
        "lead": "مواقع تعريفية بكتالوج وزر طلب عبر واتساب، ودعوات مناسبات تفاعلية تُرسل برابط واحد.",
        "includes": ["موقع تعريفي سريع على الجوال", "كتالوج للمنتجات أو الأقسام", "زر طلب أو استفسار عبر واتساب",
                     "دعوة زفاف الكترونية بتصميم خاص بأسماء العروسين وألوانكم", "موسيقى وعدّ تنازلي وموقع القاعة على الخريطة", "زر تأكيد حضور يصلكم على واتساب", "دعوات خطوبة وتخرّج وأعياد ميلاد ومناسبات الشركات"],
        "examples": ["awjsite", "invite"],
        "faq": [
            ("هل يعمل الموقع جيداً على الجوال؟", "نعم، نصمم المواقع والدعوات للجوال أولاً لأن معظم الزوار يفتحونها منه."),
            ("كيف يتواصل العملاء من الموقع؟", "بزر واتساب برسالة جاهزة، فيصلكم الاستفسار مباشرة."),
            ("كيف تصل الدعوة الإلكترونية للمعازيم؟", "برابط واحد ترسلونه على واتساب أو أي تطبيق، ويفتح على الجوال مباشرة دون تحميل أي تطبيق."),
            ("هل الدعوة قالب جاهز؟", "لا، نصمم كل دعوة خاصة بكم: الأسماء والألوان والموسيقى والصور وتفاصيل الحفل."),
            ("كم تحتاج الدعوة من وقت؟", "نتفق على الموعد حسب التفاصيل المطلوبة، ونعرض عليكم المسودة قبل التسليم."),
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
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in svc["faq"]]},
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
    rel = [a for a in ARTICLES if a["service"] == slug]
    related = ('\n  <section class="sec">\n    <div class="wrap">\n      <h2 class="display">اقرأوا أيضاً</h2>\n' + "".join('      <p><a class="svc-more" href="../blog/%s/">%s ←</a></p>\n' % (a["slug"], html.escape(a["h1"])) for a in rel) + '    </div>\n  </section>') if rel else ""
    extra = "".join('\n  <section class="sec%s">\n    <div class="wrap">\n      <h2 class="display">%s</h2>\n      <ul class="checks">\n%s\n      </ul>\n    </div>\n  </section>\n' % (" band tint" if i % 2 else "", esc(h), "\n".join("        <li>%s</li>" % esc(x) for x in items)) for i, (h, items) in enumerate(svc.get("extra", [])))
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
{extra}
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

{related}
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


# ------------------------------------------------------------------ articles
FACTORS_SVG = """<svg viewBox="0 0 720 430" role="img" aria-labelledby="fx-t" style="width:100%;height:auto;display:block">
<title id="fx-t">سبعة عوامل تحدد سعر إدارة صفحات السوشال ميديا</title>
<rect width="720" height="430" rx="24" fill="#EDE9DD"/>
<g font-family="IBM Plex Sans Arabic, sans-serif" text-anchor="middle">
<circle cx="360" cy="215" r="78" fill="#44413C"/>
<text x="360" y="208" fill="#fff" font-size="21" font-weight="700">سعر الإدارة</text>
<text x="360" y="236" fill="#EDE9DD" font-size="16">الشهرية</text>
{nodes}
</g></svg>"""


def factors_svg(labels):
    import math
    out = []
    cx, cy, rx, ry = 360, 215, 255, 160
    for i, lab in enumerate(labels):
        a = -math.pi / 2 + i * 2 * math.pi / len(labels)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        lx, ly = cx + 82 * math.cos(a), cy + 82 * math.sin(a)
        col = "#A3B18A" if i % 2 == 0 else "#A9A4C2"
        out.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" stroke="%s" stroke-width="3"/>' % (lx, ly, x, y, col))
        out.append('<rect x="%.0f" y="%.0f" width="190" height="46" rx="23" fill="#fff" stroke="%s" stroke-width="2.5"/>' % (x - 95, y - 23, col))
        out.append('<text x="%.0f" y="%.0f" fill="#44413C" font-size="17" font-weight="600">%s</text>' % (x, y + 6, lab))
    return FACTORS_SVG.replace("{nodes}", "\n".join(out))


ARTICLES = [
    {
        "slug": "social-media-management-cost-jordan",
        "date": "2026-12-06",
        "title": "كم تكلفة إدارة صفحات السوشال ميديا في الأردن؟ 7 عوامل تحدد السعر | Noor",
        "desc": "كم تكلفة التسويق الإلكتروني في الأردن؟ ما الذي يحدد سعر إدارة صفحات فيسبوك وإنستغرام شهرياً في الأردن والخليج؟ سبعة عوامل، والفرق بين الشركة والفريلانسر والموظف، وأسئلة تسألها قبل التعاقد.",
        "h1": "كم تكلفة إدارة صفحات السوشال ميديا في الأردن؟ 7 عوامل تحدد السعر",
        "service": "social-media-management",
        "cover": ("images/blog/smm-cost-cover.jpg", "كم تكلفة إدارة صفحات السوشال ميديا في الأردن؟ 7 عوامل تحدد السعر"),
        "wa": "مرحباً، قرأت مقال تكلفة إدارة السوشال ميديا وأرغب بعرض سعر لمشروعي",
        "faq": [
            ("هل ميزانية الإعلانات جزء من سعر إدارة الصفحة؟", "في أغلب العروض لا. أتعاب الإدارة مقابل التخطيط والتصميم والنشر والمتابعة، أما ميزانية الإعلان فتُدفع لميتا مباشرة ويُتفق عليها منفصلة."),
            ("لماذا تختلف الأسعار كثيراً بين مسوّق وآخر؟", "لأن المقصود بكلمة «إدارة» يختلف: عدد المنشورات، ونوعها، والريلز، والرد على الرسائل، والإعلانات، والتقارير. قارنوا ما يشمله كل عرض، لا الرقم وحده."),
            ("هل يمكن البدء بخدمة واحدة فقط؟", "نعم. يمكن البدء بالتصميم أو الريلز أو الإعلانات، ثم التوسع للإدارة الكاملة عندما تتضح النتائج."),
        ],
        "body": """
<p class="lead">إذا كنتم تسألون: كم تكلفة التسويق الإلكتروني في الأردن؟ فإدارة صفحات السوشال ميديا هي الجزء الأكبر منها غالباً، ولا يوجد لها سعر واحد. السعر يتحدد بما تشمله الإدارة فعلاً: كم منشوراً، وأي نوع من المحتوى، ومن يرد على الرسائل، وهل تدخل الإعلانات ضمنها. في هذا المقال نشرح العوامل السبعة التي تصنع الفرق، حتى تقارنوا العروض بوضوح.</p>

<h2>ماذا تشمل إدارة الصفحة الشهرية عادةً؟</h2>
<p>قبل الحديث عن السعر، اتفقوا على معنى «الإدارة». في الإدارة الكاملة تجدون غالباً:</p>
<ul>
<li>خطة محتوى شهرية أو أسبوعية تُعرض عليكم قبل التنفيذ.</li>
<li>تصميم المنشورات بهوية علامتكم.</li>
<li>ريلز وفيديوهات قصيرة.</li>
<li>النشر المنتظم على فيسبوك وإنستغرام.</li>
<li>الرد على الرسائل والتعليقات أو متابعتها.</li>
<li>الإعلانات الممولة، إن كانت ضمن الاتفاق.</li>
<li>مراجعة النتائج وتطوير الخطة.</li>
</ul>
<figure class="art-fig two">
<img src="../../images/awj/medical.jpg" alt="تصميم منشور لأوج للألبسة المهنية: زي طبي" loading="lazy">
<img src="../../images/awj/hotel.jpg" alt="تصميم منشور لأوج للألبسة المهنية: زي فنادق" loading="lazy">
<figcaption>مثال من محتوى شهري: سلسلة منشورات لأوج تعرض زيّاً لكل قطاع، بتصميم موحّد.</figcaption>
</figure>

<h2>7 عوامل تحدد سعر إدارة السوشال ميديا</h2>
<figure class="art-fig">{factors}
<figcaption>كلما زاد ما تشمله الإدارة في هذه العوامل، زاد الجهد الشهري والسعر.</figcaption></figure>

<h3>1. عدد المنصات</h3>
<p>إدارة فيسبوك وإنستغرام معاً تختلف عن إضافة تيك توك أو لينكدإن أو سناب شات، لأن لكل منصة مقاسات وأسلوباً وجمهوراً.</p>

<h3>2. عدد المنشورات والريلز في الشهر</h3>
<p>هذا أكبر عامل غالباً. اسألوا عن العدد بالضبط: كم منشوراً، وكم ريلز، وكم ستوري.</p>

<h3>3. نوع المحتوى</h3>
<p>التصميم الثابت أقل جهداً من الفيديو. والفيديو قد يحتاج تصويراً في موقعكم، أو يُنتج بالذكاء الاصطناعي دون تصوير، ولكل خيار تكلفة مختلفة.</p>
<figure class="art-fig two">
<img src="../../images/ameed/reel-poster.jpg" alt="لقطة من إعلان بن العميد التخيّلي المُنتج بالذكاء الاصطناعي" loading="lazy">
<img src="../../images/sns/02.jpg" alt="تصميم منشور قسم الخضار والفواكه لستوب اند شوب" loading="lazy">
<figcaption>ريلز سينمائي بالذكاء الاصطناعي (فكرة تخيّلية من إنتاجنا) مقابل تصميم منشور ثابت: جهدان مختلفان.</figcaption>
</figure>

<h3>4. الإعلانات الممولة</h3>
<p>إدارة الحملات على ميتا عمل مستقل: تحديد الجمهور، وتصميم الإعلان، والمتابعة والتحسين. وميزانية الإعلان نفسها تُدفع لميتا عادةً، منفصلة عن أتعاب الإدارة.</p>

<h3>5. الرد على الرسائل والتعليقات</h3>
<p>متابعة الرسائل يومياً، خاصة إذا كانت كثيرة أو تحتاج ردوداً على أسعار وطلبات، جهد إضافي يجب أن يكون واضحاً في الاتفاق.</p>

<h3>6. وجود هوية بصرية جاهزة</h3>
<p>إذا كان لديكم لوغو وألوان وخطوط واضحة، يبدأ العمل مباشرة. وإذا لم تكن موجودة، فقد تحتاجون تصميم الهوية أولاً.</p>

<h3>7. السوق واللغة</h3>
<p>المحتوى لجمهور أردني يختلف عن محتوى لجمهور سعودي أو خليجي في اللهجة والمواسم والمراجع. ومحتوى بلغتين يعني جهداً أكبر.</p>

<h2>شركة تسويق أم فريلانسر أم موظف داخلي؟</h2>
<div class="tbl"><table>
<thead><tr><th>الخيار</th><th>متى يناسبكم</th><th>ما يجب الانتباه له</th></tr></thead>
<tbody>
<tr><td>موظف داخلي</td><td>محتوى يومي كثير وحاجة لوجود دائم في المكان</td><td>راتب ثابت، وقد يحتاج مصمماً أو مونتيراً إضافياً</td></tr>
<tr><td>فريلانسر</td><td>مهمة محددة مثل تصميم أو ريلز</td><td>تأكدوا من الاستمرارية ومن يتابع الصفحة يومياً</td></tr>
<tr><td>مسوّق أو فريق بإدارة شهرية</td><td>خطة كاملة: محتوى وتصميم وإعلانات ومتابعة</td><td>اطلبوا تفصيل ما يشمله الشهر وطريقة الموافقة والتقارير</td></tr>
</tbody></table></div>

<h2>أسئلة اسألوها قبل التعاقد</h2>
<ul class="art-checks">
<li>كم منشوراً وريلز وستوري في الشهر بالضبط؟</li>
<li>هل أرى الخطة والتصاميم قبل النشر؟</li>
<li>من يرد على الرسائل والتعليقات؟</li>
<li>هل ميزانية الإعلانات ضمن السعر أم منفصلة؟ ومن يوافق على صرفها؟</li>
<li>هل يوجد تقرير دوري؟ وماذا يقيس؟</li>
<li>هل الحسابات والتصاميم تبقى ملكي إذا توقفنا؟</li>
</ul>

<h2>كيف نسعّر في Noor Creative Marketing؟</h2>
<p>نبدأ بالتعرّف على مشروعكم وجمهوركم وما تريدون تحقيقه، ثم نقترح خطة واضحة بما تشمله. ترون الخطة والتصاميم قبل التنفيذ، ولا ننشر ولا نصرف أي ميزانية إعلانية قبل موافقتكم.</p>
<p>تعرّفوا على تفاصيل <a href="../../social-media-management/">خدمة إدارة صفحات السوشال ميديا</a>، أو على <a href="../../meta-ads/">إعلانات ميتا</a> و<a href="../../reels/">الريلز بالذكاء الاصطناعي</a>.</p>
""",
    },
    {
        "slug": "manage-saudi-social-media-from-jordan",
        "date": "2026-12-08",
        "title": "هل يمكن إدارة حسابات مشروع سعودي من الأردن؟ التواصل والدفع واللهجة | Noor",
        "desc": "دليل لأصحاب المشاريع في السعودية والخليج: كيف تنجح إدارة السوشال ميديا عن بُعد من الأردن، من التوقيت والتواصل إلى الدفع واللهجة ومواسم السعودية.",
        "h1": "هل يمكن إدارة حسابات مشروع سعودي من الأردن؟ التواصل، الدفع، واللهجة",
        "service": "social-media-management",
        "cover": ("images/blog/saudi-remote-cover.jpg", "إدارة حسابات مشروعك السعودي من الأردن: التواصل والدفع واللهجة"),
        "wa": "مرحباً، قرأت مقال إدارة حسابات مشروع سعودي من الأردن وأرغب بالاستفسار",
        "faq": [
            ("هل يحتاج المسوّق أن يكون في السعودية ليدير حساباتي؟", "لا في أغلب الحالات. التخطيط والتصميم والنشر والإعلانات والمتابعة كلها تتم عن بُعد. ما يحتاج حضوراً هو التصوير في موقعكم فقط، ويمكن تعويضه بمواد تصوّرونها أنتم أو بفيديو مُنتج بالذكاء الاصطناعي."),
            ("هل الفرق في التوقيت مشكلة؟", "لا. توقيت عمّان والرياض واحد طوال السنة (UTC+3)، فساعات العمل والرد متطابقة."),
            ("كيف يتم الدفع من السعودية إلى الأردن؟", "يتم الدفع عادةً بحوالة مالية، بنكية أو عبر شركات الحوالات، ويُتفق على المبلغ وعملته وموعده قبل البدء."),
        ],
        "body": """
<p class="lead">نعم، يمكن، وكثير من المشاريع في السعودية والخليج تدير حساباتها اليوم مع مسوّقين عن بُعد. الذي يصنع الفرق ليس المكان، بل وضوح التواصل، وفهم الجمهور السعودي، واتفاق صريح على الدفع والموافقات. في هذا المقال نشرح كيف ينجح هذا العمل، وما الذي تسألون عنه قبل أن تبدؤوا.</p>

<h2>لماذا يختار مشروع سعودي مسوّقاً من الأردن؟</h2>
<ul>
<li><b>نفس التوقيت:</b> عمّان والرياض على التوقيت نفسه (UTC+3) طوال السنة، فلا انتظار ولا فرق ساعات.</li>
<li><b>لغة وثقافة قريبة:</b> المحتوى العربي يُكتب بفهم للسياق، لا بترجمة حرفية.</li>
<li><b>كل شيء يتم عن بُعد:</b> الخطة والتصميم والنشر والإعلانات والتقارير لا تحتاج حضوراً في المكان.</li>
</ul>

<h2>كيف يمشي الشهر عن بُعد؟</h2>
<figure class="art-fig">{workflow}
<figcaption>دورة شهرية بسيطة: لا يُنشر شيء ولا تُصرف ميزانية قبل موافقتكم.</figcaption></figure>
<p>أهم ما في هذه الدورة أن ترى الخطة والتصاميم قبل النشر. بهذه الطريقة يبقى القرار عندكم، حتى لو كان المسوّق في بلد آخر.</p>

<h2>التواصل: قناة واحدة ومواعيد واضحة</h2>
<p>أكثر ما يُفشل العمل عن بُعد هو تشتت التواصل. اتفقوا من البداية على:</p>
<ul>
<li>قناة واحدة للتواصل، وواتساب هو الأسهل لمعظم أصحاب المشاريع.</li>
<li>من يوافق على الخطة والتصاميم من طرفكم.</li>
<li>موعد ثابت لإرسال خطة الأسبوع، وموعد لمراجعة النتائج.</li>
<li>من يرد على رسائل العملاء في الصفحة، وبأي سرعة.</li>
</ul>

<h2>اللهجة والجمهور السعودي</h2>
<p>الجمهور في السعودية يتفاعل مع محتوى يشبهه: كلمات قريبة من لهجته، ومراجع من حياته اليومية، وأسلوب يناسب المنصات التي يستخدمها. لذلك اطلبوا أمثلة على محتوى كُتب لجمهور سعودي أو خليجي، واسألوا كيف يختار المسوّق اللهجة ونبرة الكلام.</p>
<figure class="art-fig two">
<img src="../../images/awj/industrial.jpg" alt="تصميم منشور لأوج للألبسة المهنية: زي القطاع الصناعي" loading="lazy">
<img src="../../images/awj/chef.jpg" alt="تصميم منشور لأوج للألبسة المهنية: زي الطهاة" loading="lazy">
<figcaption>من محتوى أوج للألبسة المهنية، وهي صفحة نديرها وتخاطب الشركات في الأردن والسعودية.</figcaption>
</figure>

<h2>مواسم السعودية في خطة المحتوى</h2>
<p>خطة المحتوى لمشروع سعودي تُبنى حول مواسمه، لا مواسم بلد المسوّق. من أهمها:</p>
<ul>
<li>رمضان والعيدان.</li>
<li>العودة إلى المدارس.</li>
<li>يوم التأسيس (22 فبراير).</li>
<li>اليوم الوطني السعودي (23 سبتمبر).</li>
<li>مواسم العروض والتخفيضات الخاصة بنشاطكم.</li>
</ul>
<p>جهّزوا هذه المواسم قبلها بأسابيع، خاصة إذا كانت ستُدعم بإعلانات ممولة.</p>

<h2>الدفع والعقد: اتفقوا عليه قبل البدء</h2>
<p>لا توجد طريقة واحدة صحيحة للدفع، لكن يجب أن تكون واضحة قبل أول منشور. تأكدوا أن الاتفاق يذكر:</p>
<ul class="art-checks">
<li>ما الذي يشمله الشهر بالضبط: عدد المنشورات والريلز والمنصات.</li>
<li>المبلغ وعملته وموعد الدفع وطريقته.</li>
<li>أن ميزانية الإعلانات منفصلة، ومن يوافق على صرفها.</li>
<li>أن الحسابات والتصاميم ملككم.</li>
<li>طريقة إنهاء الاتفاق إذا احتجتم لذلك.</li>
</ul>
<p>في Noor Creative Marketing نستقبل الدفع بالحوالات المالية، بنكية أو عبر شركات الحوالات، ونتفق على المبلغ وموعده قبل البدء.</p>
<p>إذا كانت لديكم أسئلة قانونية أو ضريبية عن التعاقد مع جهة خارج السعودية، اسألوا محاسبكم أو مستشاركم، لأنها تختلف حسب وضع كل مشروع.</p>

<h2>متى لا يكون العمل عن بُعد مناسباً؟</h2>
<p>إذا كان محتواكم يعتمد على تصوير يومي في موقعكم، كمطعم يصوّر أطباقه كل يوم، فستحتاجون شخصاً يصوّر عندكم. الحل الشائع أن تصوّروا أنتم بالجوال، ويتولى المسوّق الفكرة والمونتاج والنشر. أو أن تعتمدوا جزئياً على <a href="../../reels/">ريلز مُنتجة بالذكاء الاصطناعي</a> لا تحتاج تصويراً.</p>

<h2>كيف نعمل مع المشاريع في السعودية والخليج؟</h2>
<p>نعمل من عمّان عن بُعد، والتواصل كله عبر واتساب. نبدأ بالتعرّف على مشروعكم وجمهوركم، ثم نرسل خطة واضحة ترونها قبل التنفيذ، ولا ننشر ولا نصرف أي ميزانية إعلانية قبل موافقتكم.</p>
<p>تعرّفوا على <a href="../../social-media-management/">خدمة إدارة صفحات السوشال ميديا</a> و<a href="../../meta-ads/">إعلانات ميتا</a>، واقرأوا أيضاً: <a href="../social-media-management-cost-jordan/">كم تكلفة إدارة صفحات السوشال ميديا؟ 7 عوامل تحدد السعر</a>.</p>
""",
    },
]


def workflow_svg():
    steps = ["رسالة واتساب", "خطة الشهر", "موافقتكم", "نشر ومتابعة", "مراجعة أسبوعية"]
    out = ['<svg viewBox="0 0 760 210" role="img" aria-labelledby="wf-t" style="width:100%;height:auto;display:block">',
           '<title id="wf-t">دورة العمل الشهرية عن بُعد</title><rect width="760" height="210" rx="24" fill="#EDE9DD"/>',
           '<g font-family="Tajawal, sans-serif" text-anchor="middle">']
    n = len(steps)
    for i, lab in enumerate(steps):
        x = 760 - 80 - i * 150  # right to left
        col = "#A3B18A" if i % 2 == 0 else "#A9A4C2"
        if i < n - 1:
            out.append('<line x1="%d" y1="90" x2="%d" y2="90" stroke="#44413C" stroke-width="2.5" stroke-dasharray="6 6"/>' % (x - 38, x - 112))
        out.append('<circle cx="%d" cy="90" r="36" fill="%s"/>' % (x, col))
        out.append('<text x="%d" y="101" fill="#fff" font-size="30" font-weight="700">%d</text>' % (x, i + 1))
        out.append('<text x="%d" y="160" fill="#44413C" font-size="19" font-weight="700">%s</text>' % (x, lab))
    out.append('</g></svg>')
    return "".join(out)

BLOG_CSS_NOTE = ""


def article_page(a):
    esc = html.escape
    url = BASE + "blog/" + a["slug"] + "/"
    wa = wa_link(a["wa"])
    body = a["body"].replace("{factors}", factors_svg(["عدد المنصات", "عدد المنشورات والريلز", "نوع المحتوى",
                                                       "الإعلانات الممولة", "الرد على الرسائل", "الهوية البصرية", "السوق واللغة"])).replace("{workflow}", workflow_svg())
    cover_img, cover_alt = a["cover"]
    rel = [x for x in ARTICLES if x["slug"] != a["slug"]][:2]
    related = "".join('\n      <section class="art-faq"><h2>اقرأوا أيضاً</h2>' + "".join(
        '<p><a class="svc-more" href="../%s/">%s ←</a></p>' % (x["slug"], esc(x["h1"])) for x in rel) + '</section>') if rel else ""
    ld = [
        {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["h1"], "description": a["desc"],
         "image": BASE + cover_img, "datePublished": a["date"], "dateModified": a["date"], "inLanguage": "ar",
         "mainEntityOfPage": url,
         "author": {"@type": "Person", "name": "Noor Alsofryia", "alternateName": "نور سمير السفرية", "sameAs": "https://www.linkedin.com/in/noor-alsofryia-202329292"},
         "publisher": {"@type": "Organization", "@id": BASE + "#business", "name": "Noor Creative Marketing", "logo": {"@type": "ImageObject", "url": BASE + "images/logo.png"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": "المدوّنة", "item": BASE + "blog/"},
            {"@type": "ListItem", "position": 3, "name": a["h1"], "item": url}]},
    ]
    faq = "\n".join('        <details class="qa"><summary><h3>%s</h3></summary><p>%s</p></details>' % (esc(q), esc(x)) for q, x in a["faq"])
    d = a["date"].split("-")
    months = ["كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول", "تشرين الأول", "تشرين الثاني", "كانون الأول"]
    date_ar = "%d %s %s" % (int(d[2]), months[int(d[1]) - 1], d[0])
    return page_shell(
        depth="../../", title=a["title"], desc=a["desc"], url=url, ld=ld, wa=wa, track=a["slug"], og_image=BASE + cover_img, og_type="article",
        main=f"""
  <article class="art">
    <div class="wrap narrow">
      <nav class="crumbs" aria-label="مسار التنقل"><a href="../../">الرئيسية</a> ‹ <a href="../">المدوّنة</a></nav>
      <h1 class="display">{esc(a["h1"])}</h1>
      <p class="byline">بقلم نور سمير السفرية · <time datetime="{a["date"]}">{date_ar}</time></p>
      <figure class="art-cover"><img src="../../{cover_img}" alt="{esc(cover_alt)}"></figure>
      <div class="art-body">
{body}
      </div>
      <section class="art-faq">
        <h2>أسئلة شائعة</h2>
        <div class="faq">
{faq}
        </div>
      </section>
{related}
      <div class="contact art-cta">
        <div><h2 class="display">تريدون عرضاً لمشروعكم؟</h2><p>احكولنا عن مشروعكم في رسالة واتساب، ونقترح عليكم الخطة الأنسب.</p></div>
        <a class="btn wa" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>راسلونا على واتساب</a>
      </div>
    </div>
  </article>""")


def blog_index():
    esc = html.escape
    url = BASE + "blog/"
    cards = "\n".join(
        '        <a class="ex" href="%s/"><img src="../%s" alt="%s" loading="lazy"><div><span class="tag">مقال</span><h3>%s</h3><p>%s</p></div></a>'
        % (a["slug"], a["cover"][0], esc(a["cover"][1]), esc(a["h1"]), esc(a["desc"])) for a in ARTICLES)
    ld = [{"@context": "https://schema.org", "@type": "Blog", "name": "مدوّنة Noor Creative Marketing", "url": url, "inLanguage": "ar",
           "publisher": {"@id": BASE + "#business"}}]
    return page_shell(depth="../", title="مدوّنة التسويق الرقمي والسوشال ميديا | Noor Creative Marketing",
                      desc="مقالات عملية لأصحاب المشاريع في الأردن والخليج عن إدارة السوشال ميديا والإعلانات والمحتوى.",
                      url=url, ld=ld, wa=wa_link("مرحباً، أرغب بالاستفسار عن خدماتكم التسويقية"), track="blog",
                      og_image=BASE + "images/logo.png", og_type="website", main=f"""
  <section class="page-hero">
    <div class="wrap">
      <nav class="crumbs" aria-label="مسار التنقل"><a href="../">الرئيسية</a> ‹ المدوّنة</nav>
      <h1 class="display">مدوّنة التسويق الرقمي</h1>
      <p class="lead">مقالات عملية تجيب عن أسئلة أصحاب المشاريع في الأردن والخليج.</p>
    </div>
  </section>
  <section class="sec">
    <div class="wrap">
      <div class="ex-grid">
{cards}
      </div>
    </div>
  </section>""")


def page_shell(depth, title, desc, url, ld, wa, track, og_image, og_type, main, body_class="blog"):
    esc = html.escape
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
{GTAG}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Noor Creative Marketing">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ar_JO">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{depth}images/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{depth}assets/site.css">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body class="{body_class}">
{ICONS}
<header class="top">
  <div class="wrap">
    <a class="brand-logo" href="{depth}" aria-label="Noor Creative Marketing"><img src="{depth}images/logo.png" alt="Noor Creative Marketing"></a>
    <nav class="menu" id="menu">
      <a href="{depth}#services">الخدمات</a>
      <a href="{depth}#work">أعمالنا</a>
      <a href="{depth}blog/">المدوّنة</a>
      <a href="{depth}#faq">أسئلة شائعة</a>
    </nav>
    <div class="top-actions">
      <a class="top-wa wa" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>واتساب</a>
      <button class="burger" id="burger" type="button" aria-label="القائمة" aria-expanded="false"><i></i><i></i><i></i></button>
    </div>
  </div>
</header>
<main>{main}
</main>
<footer>
  <div class="wrap">
    <img class="f-logo" src="{depth}images/logo.png" alt="Noor Creative Marketing">
    <a href="{depth}links/" style="color:inherit;font-weight:700;text-decoration:underline;text-underline-offset:4px">كل روابطنا</a>
    <small>© Noor Creative Marketing. عمّان، الأردن</small>
  </div>
</footer>
<script>
const menu = document.getElementById("menu"), burger = document.getElementById("burger");
burger.onclick = () => {{ const o = menu.classList.toggle("open"); burger.setAttribute("aria-expanded", o); }};
document.addEventListener("click", e => {{
  const a = e.target.closest("a.wa"); if (!a || !window.gtag) return;
  const where = a.closest("header") ? "header" : (a.closest("section,article") || {{}}).className || "page";
  gtag("event", "whatsapp_click", {{ link_location: where, page_name: "{track}", page_language: "ar" }});
}});
</script>
</body>
</html>
"""


def build_blog():
    write("blog/index.html", blog_index())
    for a in ARTICLES:
        write("blog/%s/index.html" % a["slug"], article_page(a))


def build_sitemap():
    urls = ["", "en/"] + [s["slug"] + "/" for s in SERVICES] + ["blog/"] + ["blog/%s/" % a["slug"] for a in ARTICLES] + ["awj/", "invitation/", "links/", "awj/links/"]
    body = "".join("  <url><loc>%s%s</loc></url>\n" % (BASE, u) for u in urls)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")


if __name__ == "__main__":
    build_home()
    build_services()
    build_blog()
    build_sitemap()
    print("built")
