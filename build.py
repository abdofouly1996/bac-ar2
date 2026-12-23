import importlib.util, os, glob, json, html, re

BASE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(BASE, 'content')
SITE = 'منهج الثانوي'
SUB = 'شرح مناهج مصر · 2026 / 2027'
SUBJ = 'اللغة العربية'
CLS = 'الصف الثاني الثانوي · البكالوريا المصرية'

def load():
    lessons = []
    for f in sorted(glob.glob(os.path.join(CONTENT, '*.py'))):
        name = os.path.basename(f)[:-3]
        spec = importlib.util.spec_from_file_location('m_' + name, f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        lessons.extend(m.LESSONS)
    lessons.sort(key=lambda x: x['n'])
    return lessons

HEAD = '''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0d3b66">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="styles.css">
</head>
<body>
'''

APPSUB = '''<header class="appbar">
  <a class="back" href="index.html" aria-label="رجوع">›</a>
  <span class="ttl">{subj} · تانية بكالوريا</span>
  <div class="crumbs">{crumbs}</div>
</header>
'''

PLAYER = '''  <section class="player">
    <div class="top">
      <span class="ic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h2.5a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1zM20 14h-2.5a1 1 0 0 0-1 1v4a1 1 0 0 0 1 1H19a1 1 0 0 0 1-1z"/></svg></span>
      <div>
        <b>الشرح الصوتي</b>
        <small>صوت مدرس مصري · نفس الدرس بالعامية المصرية</small>
      </div>
    </div>
    <div class="row">
      <button class="pbtn" id="playBtn" aria-label="تشغيل">▶</button>
      <div class="pbody">
        <div class="bars" id="bars"></div>
        <input type="range" id="seek" min="0" max="100" value="0" step="0.1" aria-label="موضع التشغيل">
        <div class="ptime"><span id="cur">0:00</span><span id="dur">--:--</span></div>
      </div>
      <button class="speed" id="speed">1×</button>
    </div>
    <audio id="audio" src="audio/lesson{n}.mp3" preload="metadata"></audio>
  </section>
'''

QUIZ_BLOCK = '''  <section class="quiz" id="quiz">
    <div class="quiz-head">
      <h2>اختبر نفسك</h2>
      <span class="cnt" id="cnt">0 / 5</span>
    </div>
    <p class="quiz-sub">5 أسئلة اختيار من متعدد · التصحيح فوري مع تفسير لكل إجابة</p>
    <div id="qlist"></div>
    <div class="result" id="result">
      <div class="ring" id="ring"><b id="score">0/5</b></div>
      <h3 id="rTitle">خلصت الأسئلة</h3>
      <p id="rText"></p>
      <div class="actions">
        <button class="btn primary" id="again">أعد المحاولة</button>
        <button class="btn ghost" id="review">راجع الدرس</button>
      </div>
    </div>
  </section>
'''

def lesson_page(l, prev_l, next_l):
    qz = json.dumps(l['quiz'], ensure_ascii=False)
    nav = []
    if prev_l: nav.append('<a class="btn ghost" href="lesson%d.html">الدرس السابق</a>' % prev_l['n'])
    if next_l: nav.append('<a class="btn primary" href="lesson%d.html">الدرس التالي</a>' % next_l['n'])
    navhtml = '<div class="actions" style="margin-top:14px">%s</div>' % ''.join(nav) if nav else ''
    meta = '<div class="meta-chips"><span>%s</span><span>%s</span>%s</div>' % (
        html.escape(l['type']), html.escape(l['unit_title']),
        ('<span>%s</span>' % html.escape(l['author']) if l.get('author') else ''))
    out = HEAD.format(title='%s | %s — %s' % (l['title'], SUBJ, CLS),
                      desc=html.escape(l.get('tagline', l['title'])))
    out += APPSUB.format(subj=SUBJ, crumbs='%s / <b>%s</b>' % (html.escape(l['unit_title'].split(':')[0]), html.escape(l['label'])))
    out += '<main class="container">\n'
    out += '  <h1>%s</h1>\n' % html.escape(l['title'])
    out += '  ' + meta + '\n'
    if l.get('tagline'):
        out += '  <p class="tagline">%s</p>\n' % html.escape(l['tagline'])
    import os as _os
    _v = ''
    _ap = _os.path.join(BASE, 'audio', 'lesson%d.mp3' % l['n'])
    if _os.path.exists(_ap):
        _v = '?v=%d' % _os.path.getsize(_ap)
    out += PLAYER.format(n=l['n']).replace('audio/lesson%d.mp3' % l['n'], 'audio/lesson%d.mp3%s' % (l['n'], _v))
    out += '  <article>\n' + l['body'] + '\n  </article>\n'
    out += QUIZ_BLOCK
    out += '  <p class="credit">تم التصميم بواسطة Abdulrahman El-Fouly</p>\n'
    out += '  <p class="foot"><b>الشرح من تأليفنا</b> مبني على كتاب الطالب الرسمي لمادة اللغة العربية — الصف الثاني الثانوي، البكالوريا المصرية 2026 / 2027 (وزارة التربية والتعليم).<br>النص مش منقول من الكتاب، والموقع مش بينشر ملفات الوزارة.</p>\n'
    out += navhtml + '\n</main>\n<script>window.QUIZ = %s;</script>\n<script src="player.js"></script>\n<script src="quiz.js"></script>\n</body>\n</html>\n' % qz
    return out

AR_ICON = '<path d="M12 6.5c-1.6-1.5-3.7-2.1-6.2-2.1v12.4c2.5 0 4.6.6 6.2 2.1 1.6-1.5 3.7-2.1 6.2-2.1V4.4c-2.5 0-4.6.6-6.2 2.1z"/><path d="M12 6.5v12.4"/>'

def index_page(lessons):
    units = {}
    for l in lessons:
        units.setdefault(l['unit'], []).append(l)
    out = HEAD.format(title='%s — %s | %s' % (SUBJ, CLS, SITE),
                      desc='شرح كل دروس اللغة العربية للصف الثاني الثانوي البكالوريا المصرية: شرح مكتوب بالعامية، صوت، وخمس أسئلة لكل درس.')
    out += '''<header class="appbar">
  <div class="brand">
    <span class="logo">م</span>
    <div>
      <strong>منهج الثانوي</strong>
      <small>شرح مناهج مصر · 2026 / 2027</small>
    </div>
  </div>
</header>
<main class="container">
  <section class="subj-hero">
    <div class="subj-top">
      <span class="bigico"><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">''' + AR_ICON + '''</svg></span>
      <div>
        <h1>اللغة العربية</h1>
        <div class="cls">''' + CLS + '''</div>
      </div>
    </div>
    <div class="meta">
      <span class="pill">منهج 2026 / 2027</span>
      <span class="pill">كل المسارات</span>
      <span class="pill">6 وحدات · 18 درس</span>
      <span class="pill">كتاب القصة · 10 موضوعات</span>
    </div>
  </section>
'''
    for uname, ls in units.items():
        out += '  <h2 class="unit">%s</h2>\n  <div class="lessons">\n' % html.escape(uname)
        for l in ls:
            out += '''    <a class="lesson now" href="lesson%d.html">
      <span class="num">%d</span>
      <span class="body"><b>%s</b><span>%s · 5 أسئلة</span></span>
      <span class="go">ابدأ</span>
    </a>
''' % (l['n'], l['n'], html.escape(l['title']), html.escape(l.get('card', l['type'])))
        out += '  </div>\n'
    out += '''  <section class="trust" style="margin-top:22px">
    <b>الموقع مفتوح مجانًا دلوقتي</b>
    <p>كل الدروس والأسئلة مفتوحة للقراءة والمذاكرة من غير تسجيل ولا دفع. الاشتراك هيتفتح بعد كده، وهنعلن هنا لما يبقى جاهز.</p>
  </section>
  <p class="credit">تم التصميم بواسطة Abdulrahman El-Fouly</p>
  <p class="note">الترتيب والفهرس مبنيين على كتاب الطالب الرسمي للغة العربية (الجزء الأول والجزء الثاني + كتاب القصة) — البكالوريا المصرية 2026 / 2027.<br>الشرح من تأليفنا، وليس منقولًا من كتاب الوزارة، والموقع مش بينشر ملفات الوزارة.</p>
</main>
</body>
</html>
'''
    return out

def main():
    lessons = load()
    open(os.path.join(BASE, 'index.html'), 'w').write(index_page(lessons))
    for i, l in enumerate(lessons):
        prev_l = lessons[i-1] if i > 0 else None
        next_l = lessons[i+1] if i < len(lessons)-1 else None
        open(os.path.join(BASE, 'lesson%d.html' % l['n']), 'w').write(lesson_page(l, prev_l, next_l))
    print('built', len(lessons), 'lessons')

if __name__ == '__main__':
    main()
