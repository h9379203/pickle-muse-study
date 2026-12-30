"""src/*.html 로 index.html 과 lessons/*.html 을, src/tips/*.json 으로 tips/*.html 을 만든다.  사용: python3 tools/build.py"""
import json
import re
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "AI 비서 교실: 피클과 뮤즈"
CHECKED = "2026년 12월 30일"

# 그림은 이 교안을 위해 그린 것이다. 실제 앱의 캐릭터나 상표를 쓰지 않는다.
PICKLE = """<svg viewBox="0 0 200 200" aria-hidden="true"><path d="M62 128q-26 4-30 26M138 122q28-4 32-32" fill="none" stroke="#0f5a2e" stroke-width="9" stroke-linecap="round"/><path d="M80 176v14M118 176v14" stroke="#0f5a2e" stroke-width="10" stroke-linecap="round"/><rect x="54" y="18" width="92" height="162" rx="46" fill="#35a85f"/><path d="M72 38q-8 18-6 40M128 158q10-16 8-40" fill="none" stroke="#7fdc9f" stroke-width="7" stroke-linecap="round"/><g fill="#7fdc9f"><circle cx="82" cy="150" r="5"/><circle cx="104" cy="162" r="5"/><circle cx="120" cy="38" r="5"/></g><circle cx="84" cy="84" r="8" fill="#1d1a3d"/><circle cx="118" cy="84" r="8" fill="#1d1a3d"/><path d="M88 106q13 14 26 0" fill="none" stroke="#1d1a3d" stroke-width="6" stroke-linecap="round"/><path d="M52 78q0-60 48-60t48 60" fill="none" stroke="#1d1a3d" stroke-width="8"/><rect x="40" y="70" width="20" height="34" rx="10" fill="#ff8a4c"/><rect x="140" y="70" width="20" height="34" rx="10" fill="#ff8a4c"/><path d="M50 104q2 24 30 24" fill="none" stroke="#1d1a3d" stroke-width="5" stroke-linecap="round"/></svg>"""
MUSE = """<svg viewBox="0 0 200 200" aria-hidden="true"><path d="M84 168v20M116 168v20" stroke="#3a2496" stroke-width="10" stroke-linecap="round"/><path d="M100 14c14 0 20 22 34 28s36-2 42 12-12 30-12 46 18 32 12 46-28 6-42 12-20 22-34 22-20-16-34-22-36 2-42-12 12-30 12-46S18 68 24 54s28-6 42-12 20-28 34-28z" fill="#8467f0"/><circle cx="82" cy="86" r="8" fill="#1d1a3d"/><circle cx="118" cy="86" r="8" fill="#1d1a3d"/><path d="M88 106q12 12 24 0" fill="none" stroke="#1d1a3d" stroke-width="6" stroke-linecap="round"/><rect x="112" y="112" width="58" height="66" rx="8" fill="#fff" stroke="#1d1a3d" stroke-width="6"/><path d="M124 130l5 5 9-10M124 150l5 5 9-10M146 132h12M146 152h12" fill="none" stroke="#157a40" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M52 52q8-10 20-10" fill="none" stroke="#c9bbff" stroke-width="7" stroke-linecap="round"/></svg>"""

ROBOT = """<svg viewBox="0 0 200 200" aria-hidden="true"><path d="M100 20v26" stroke="#1d1a3d" stroke-width="9" stroke-linecap="round"/><circle cx="100" cy="18" r="11" fill="#ff8a4c"/><rect x="30" y="46" width="140" height="116" rx="34" fill="#4aa3f0"/><rect x="48" y="66" width="104" height="70" rx="24" fill="#fff"/><circle cx="80" cy="94" r="9" fill="#1d1a3d"/><circle cx="120" cy="94" r="9" fill="#1d1a3d"/><path d="M86 114q14 11 28 0" fill="none" stroke="#1d1a3d" stroke-width="6" stroke-linecap="round"/></svg>"""


def scene(inner):
    return f'<svg viewBox="0 0 300 220" aria-hidden="true">{inner}</svg>'


def place(svg, x, y, s):
    return f'<svg x="{x}" y="{y}" width="{s}" height="{s}" ' + svg[len("<svg "):]


NOTE = '<g transform="rotate(-6 150 60)"><rect x="112" y="8" width="78" height="92" rx="8" fill="#fff" stroke="#1d1a3d" stroke-width="6"/><path d="M126 32h50M126 50h50M126 68h30" stroke="#1d1a3d" stroke-width="5" stroke-linecap="round"/></g>'
LENS = '<circle cx="176" cy="84" r="46" fill="#fff" stroke="#1d1a3d" stroke-width="10"/><path d="M210 118l44 46" stroke="#1d1a3d" stroke-width="18" stroke-linecap="round"/><path d="M156 84l14 14 28-30" fill="none" stroke="#157a40" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
LIGHT = '<rect x="164" y="10" width="84" height="196" rx="30" fill="#1d1a3d"/><circle cx="206" cy="48" r="24" fill="#ff5c77"/><circle cx="206" cy="108" r="24" fill="#ffd43b"/><circle cx="206" cy="168" r="24" fill="#4ccb7f"/>'
HAND = '<rect x="150" y="34" width="132" height="92" rx="20" fill="#fff" stroke="#1d1a3d" stroke-width="7"/><path d="M178 124l-14 26 40-24" fill="#fff" stroke="#1d1a3d" stroke-width="7" stroke-linejoin="round"/><rect x="170" y="82" width="42" height="26" rx="13" fill="#4ccb7f"/><rect x="220" y="82" width="42" height="26" rx="13" fill="#ff5c77"/><path d="M174 60h84" stroke="#1d1a3d" stroke-width="7" stroke-linecap="round"/>'
DOOR = '<rect x="150" y="14" width="106" height="192" rx="10" fill="#fff" stroke="#1d1a3d" stroke-width="8"/><circle cx="234" cy="112" r="8" fill="#1d1a3d"/><path d="M176 60l16 16 34-36" fill="none" stroke="#157a40" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
BOTH = place(PICKLE, 0, 24, 170) + place(MUSE, 136, 24, 170)

L = [
    dict(slug="01-agent", t="대답하는 AI, 일하는 AI", d="같은 부탁을 해도 결과가 달라요", c="sky", min=10, pic=scene(place(PICKLE, 0, 40, 160) + '<rect x="160" y="30" width="126" height="76" rx="22" fill="#fff" stroke="#1d1a3d" stroke-width="7"/><path d="M186 58h74M186 80h46" stroke="#1d1a3d" stroke-width="7" stroke-linecap="round"/><path d="M184 104l-18 24 40-24" fill="#fff" stroke="#1d1a3d" stroke-width="7" stroke-linejoin="round"/>'),
         lead="AI가 글로만 대답하지 않고 심부름까지 한다면 무엇이 달라질까요?"),
    dict(slug="02-two", t="피클과 뮤즈는 누구일까", d="잘하는 일, 쓸 수 있는 나이, AI 모델을 비교해요", c="", min=10, pic=scene(BOTH), lead="두 AI 비서를 나란히 놓고 닮은 점과 다른 점을 찾아봐요."),
    dict(slug="03-ask", t="똑똑하게 부탁하기", d="네 조각으로 부탁 쪽지를 만들어요", c="me", min=10, pic=scene(NOTE + place(MUSE, 0, 66, 150)), lead="부탁이 또렷하면 비서가 덜 헷갈려요. 쪽지를 직접 만들어 봐요."),
    dict(slug="04-watch", t="맡기고 지켜보기", d="모의 휴대폰으로 심부름을 이끌어요", c="p", min=10, pic=scene(place(ROBOT, 0, 56, 150) + HAND), lead="비서가 물어볼 때마다 허락할지 멈출지 정해요. 실수를 잡아낼 수 있을까요?"),
    dict(slug="05-check", t="결과를 확인하는 탐정", d="그럴듯한 표에서 틀린 곳을 찾아요", c="sky", min=10, pic=scene(place(MUSE, 0, 60, 150) + LENS), lead="자신 있게 말하는 답도 틀릴 수 있어요. 탐정이 되어 찾아봐요."),
    dict(slug="06-safe", t="안전하게 쓰기", d="맡길 일과 맡기지 않을 일을 나눠요", c="", min=15, pic=scene(place(PICKLE, 0, 46, 160) + LIGHT), lead="초록, 노랑, 빨강. 무엇을 맡기고 무엇을 맡기지 말아야 할까요?"),
    dict(slug="07-start", t="진짜로 시작하기", d="첫날 점검표와 교실 놀이가 있어요", c="m", min=15, pic=scene(place(MUSE, 0, 50, 156) + DOOR), lead="쓸 수 있는 나이라면 첫날 점검표를, 아직이라면 사람 비서 놀이를 해 봐요."),
]

S = dict(
    ptos=("피클 이용약관(2026-12-30 시행)", "https://pickle.com/ko/terms-of-service"),
    ppriv=("피클 개인정보 처리방침", "https://pickle.com/ko/privacy-policy"),
    papp=("App Store: 피클", "https://apps.apple.com/kr/app/id6795790129"),
    pguide=("Datapopcorn: 피클 사용기(강의실 세 곳 조사 포함, 영어)", "https://datapopcorn.ai/blog/en/pickle-ai-agent-guide"),
    pcall=("지피티쌤: 피클 사용기(유치원 15곳 전화 포함)", "https://gptssam.com/guides/pickle-ai-guide/"),
    mkr=("메타 뉴스룸: Muse 한국 출시(2026-12-10)", "https://about.fb.com/ko/news/2026/12/meta-muse-launch-in-korea/"),
    mctl=("메타 뉴스룸: Muse의 이용자 주도권 및 개인정보 보호 설계", "https://about.fb.com/ko/news/2026/12/muse-does-the-work-you-stay-in-control/"),
    msec=("Muse 보안과 개인정보 안내", "https://muse.ai/security-and-privacy"),
    mtos=("Muse 이용약관", "https://muse.ai/terms"),
    mapp=("App Store: Meta Muse", "https://apps.apple.com/kr/app/meta-muse/id6760173601"),
    mwiki=("위키백과: Muse (AI agent)(영어, 보도 출처 모음)", "https://en.wikipedia.org/wiki/Muse_(AI_agent)"),
    mus=("메타 뉴스룸: Introducing Muse(2026-09, 영어)", "https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/"),
    mwon=("메타 뉴스룸: Introducing Muse Wonder(2026-10, 영어)", "https://about.fb.com/news/2026/10/introducing-muse-wonder-models/"),
    her=("헤럴드경제: 피클, 국산 AI 모델 도입 검토(2026-12)", "https://biz.heraldcorp.com/article/10974218"),
    dd=("디지털데일리: 피클에 기업들 잇따라 빗장(2026-12-04)", "https://www.ddaily.co.kr/page/view/2026120411371998928"),
    t42=("테크42: ‘내 대신 일하는 AI’ 문은 누가 여나", "https://www.tech42.co.kr/%ED%94%BC%ED%81%B4%EC%9D%80-%EB%A7%89%ED%9E%88%EA%B3%A0-%EC%9C%A0%EB%82%98%EC%9D%B4%ED%8B%B0%EB%93%9C%EB%8A%94-%EA%B8%88%EC%A7%80%ED%96%88%EB%8B%A4%EB%82%B4-%EB%8C%80%EC%8B%A0/"),
)
SRC = {"01-agent": "papp mkr", "02-two": "ptos ppriv papp mkr mctl mtos mus mwon her dd", "03-ask": "ptos mctl", "04-watch": "papp mctl msec",
       "05-check": "pguide pcall", "06-safe": "ptos ppriv mtos dd t42 pcall mwiki", "07-start": "ptos ppriv papp mapp mctl mtos dd", "": "ptos mctl"}


def head(title, desc, up, cur=""):
    st = "".join(f'<li><a href="{up}lessons/{x["slug"]}.html" data-stamp="{x["slug"]}" title="{x["t"]}" aria-label="{i}단원 {x["t"]}"{" aria-current=page" if x["slug"] == cur else ""}>{i}</a></li>' for i, x in enumerate(L, 1))
    return f"""<!DOCTYPE html>
<html lang="ko" data-level="easy">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<script>try{{document.documentElement.dataset.level=JSON.parse(localStorage.getItem('pm-level'))||'easy'}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jua&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="icon" href="{up}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}assets/lesson.css">
</head>
<body>
<a class="skip" href="#main">본문으로 가기</a>
<nav class="bar" aria-label="단원"><div class="wrap"><a class="home" href="{up}index.html">AI 비서 교실</a><a class="tipnav" href="{up}tips/index.html"{" aria-current=page" if cur == "tips" else ""}>활용법</a><ol class="stamps">{st}</ol>
<div class="level" role="group" aria-label="설명 수준"><button data-v="easy" aria-pressed="true">쉽게</button><button data-v="deep" aria-pressed="false">자세히</button></div></div></nav>
"""


def foot(key, up, links=None, day=CHECKED):
    src = "".join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for t, u in (links or [S[k] for k in SRC[key].split()]))
    return f"""</main>
<footer><div class="wrap"><p><b>확인한 자료</b> ({day} 기준). 서비스는 자주 바뀌니 나이, 요금, 기능은 앱에서 다시 확인하세요.</p><ul>{src}</ul>
<p>이 교안은 피클과 메타가 만들거나 후원한 것이 아닙니다. 그림은 새로 그린 것이고, 모의 체험은 진짜 AI를 부르지 않습니다. 이름이나 답을 바깥으로 보내지 않고, 도장과 점검 표시는 이 브라우저에만 저장합니다.</p></div></footer>
<script src="{up}assets/play.js"></script>
</body>
</html>
"""


def check(txt, slug, n):
    o, q = "", None
    out = []
    for ln in txt.strip().splitlines():
        if ln.startswith("Q "):
            q = [ln[2:], []]; out.append(q)
        else:
            a, w = ln[2:].split(" | ")
            q[1].append(f'<button{" data-ok" if ln[0] == "+" else ""} data-why="{e(w)}">{e(a)}</button>')
    for t, b in out:
        assert sum("data-ok" in x for x in b) == 1, t
        o += f'<div class="quiz"><p class="q">{e(t)}</p><div class="opts">{"".join(b)}</div><p class="say" hidden aria-live="polite"></p></div>'
    last = n == len(L)
    return f'<section class="wrap check" data-lesson="{slug}"><h2>확인 문제</h2><p>둘 다 맞히면 {n}번 도장이 찍혀요.</p>{o}<div class="done" hidden role="status"><h3>{n}번 도장을 받았어요!</h3><p>{"일곱 단원을 끝까지 왔어요. 오늘 배운 것을 가족이나 친구에게 설명해 보세요." if last else "다음 단원으로 가 볼까요?"}</p></div></section>\n'


def lesson(i, x):
    body, chk = (ROOT / "src" / f'{x["slug"]}.html').read_text(encoding="utf8").split("@@CHECK")
    body = body.replace("{{pickle}}", PICKLE).replace("{{muse}}", MUSE).replace("{{robot}}", ROBOT)
    prev = f'<a href="{L[i-2]["slug"]}.html">이전: {L[i-2]["t"]}</a>' if i > 1 else '<a href="../index.html">처음으로</a>'
    nxt = f'<a class="next" href="{L[i]["slug"]}.html">다음: {L[i]["t"]}</a>' if i < len(L) else '<a class="next" href="../index.html">처음으로</a>'
    return (head(f'{i}. {x["t"]} · AI 비서 교실', x["lead"], "../", x["slug"])
            + f'<header class="hero {x["c"]}"><div class="wrap"><div><h1>{x["t"]}</h1><p>{x["lead"]}</p></div><div class="pic">{x["pic"]}</div></div></header>\n<main id="main">\n'
            + body + check(chk, x["slug"], i) + f'<div class="wrap pager">{prev}{nxt}</div>\n' + foot(x["slug"], "../"))


AGES = [
    ("만 15세까지", "easy", "<b>지금은 연습할 때예요.</b> 두 앱 모두 아직 가입할 수 없어요. 이 교안의 놀이는 가입 없이 모두 할 수 있으니 1단원부터 차례로 해 보세요."),
    ("만 16세, 17세", "deep", "<b>피클은 보호자 동의를 받고 쓸 수 있어요.</b> 뮤즈는 만 18세부터예요. 6단원 ‘안전하게 쓰기’를 보호자와 함께 본 뒤에 시작하세요."),
    ("만 18세", "deep", "<b>둘 다 쓸 수 있어요.</b> 다만 피클은 만 19세 미만이면 보호자 동의가 필요해요. 1~6단원을 먼저 보고 7단원의 점검표로 시작하세요."),
    ("만 19세부터", "deep", "<b>둘 다 쓸 수 있어요.</b> 바쁘면 3, 4, 6단원을 먼저 보고 7단원의 점검표로 시작하세요. 어린이와 함께라면 ‘쉽게’로 바꿔 보세요."),
]
WORDS = [("AI", "사람처럼 글을 읽고 쓰고 판단하도록 만든 컴퓨터 프로그램이에요."), ("AI 모델", "글을 읽고 답을 만들어 내는 AI의 머리예요. 앱은 그 머리를 담은 몸이에요."), ("에이전트", "대신 일해 주는 AI예요. 이 교안에서는 AI 비서라고 불러요."),
         ("프롬프트", "AI에게 하는 부탁이나 질문이에요. 3단원의 ‘부탁 쪽지’가 프롬프트예요."), ("권한", "무엇을 보고 무엇을 할 수 있는지 정한 것이에요. 열쇠와 같아요."),
         ("승인", "해도 된다고 허락하는 일이에요."), ("연결", "메일이나 달력 같은 다른 앱을 비서가 쓰게 이어 주는 일이에요. 뮤즈에서는 커넥터라고 해요."),
         ("환각", "AI가 없는 사실을 진짜처럼 지어내는 일이에요."), ("한도", "하루나 한 달에 쓸 수 있는 양이에요.")]


APP = dict(pickle=("피클", "p", "만 16세부터 쓸 수 있고, 만 19세 미만은 보호자 동의가 필요해요."), muse=("뮤즈", "m", "만 18세부터 쓸 수 있어요."),
           both=("피클과 뮤즈", "", "피클은 만 16세부터(만 19세 미만은 보호자 동의), 뮤즈는 만 18세부터 쓸 수 있어요."))
APPPIC = dict(pickle=scene(NOTE + place(PICKLE, 0, 66, 150)), muse=scene(NOTE + place(MUSE, 0, 66, 150)), both=scene(BOTH))
ASK = [("do", "할 일"), ("cond", "조건"), ("shape", "결과 모양"), ("stop", "멈출 곳")]


def kday(d):
    y, m, n = d.split("-")
    return f"{y}년 {int(m)}월 {int(n)}일"


def md(t):
    """AI가 쓴 답을 안전하게 보여 준다. 모두 이스케이프한 뒤 표, 목록, 굵은 글씨, 링크만 살린다."""
    def inl(x):
        x = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r"\1 (\2)", x)
        x = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", re.sub(r"&lt;br ?/?&gt;", "<br>", e(x)))
        return re.sub(r"https?://[^\s<)]+", lambda m: f'<a href="{m[0]}" rel="nofollow">{re.sub("^https?://(www[.])?", "", m[0])[:44]}</a>', x)
    out, rows, items = [], [], []

    def flush():
        if rows:
            h, *b = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\s:-]+", r)]
            out.append('<div class="scroll" tabindex="0"><table><thead><tr>' + "".join(f"<th>{inl(c)}</th>" for c in h) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inl(c)}</td>" for c in r) + "</tr>" for r in b) + "</tbody></table></div>")
            rows.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inl(x)}</li>" for x in items) + "</ul>"); items.clear()
    for ln in t.splitlines():
        if ln.strip().startswith("|"):
            if items: flush()
            rows.append(ln)
        elif m := re.match(r"\s*[-*] (.+)", ln):
            if rows: flush()
            items.append(m[1])
        else:
            flush()
            if m := re.match(r"#+ (.+)", ln): out.append(f"<p><b>{inl(m[1])}</b></p>")
            elif ln.strip() and not re.fullmatch(r"[-*_ ]{3,}", ln): out.append(f"<p>{inl(ln)}</p>")
    flush()
    return "".join(out)


def tips():
    out = []
    for p in sorted((ROOT / "src/tips").glob("*.json")):
        x = json.loads(p.read_text(encoding="utf8"))
        x["n"], x["file"] = int(p.stem[:3]), p.stem + ".html"
        out.append(x)
    return out


def tried():
    out = {}
    for ln in (ROOT / "src/tips/tried.txt").read_text(encoding="utf8").splitlines():
        if ln.strip() and ln[0] != "#":
            n, app, day, res, say = [c.strip() for c in ln.split("|", 4)]
            out.setdefault(int(n), []).append((app, day, res, say))
    return out


def card(x, up, real):
    a, c, _ = APP[x["app"]]
    return (f'<li data-kind="{e(x["kind"])}"><a href="{up}tips/{x["file"]}"><span class="n {c}">{x["n"]}</span><span><strong>{e(x["title"])}</strong>'
            f'<span class="d">{e(x["lead"])}</span></span><span class="t">{a}<br>{"앱에서 해 봄" if x["n"] in real else e(x["kind"])}</span></a></li>')


def tip(x, T, real):
    a, c, age = APP[x["app"]]
    i = T.index(x)
    note = "\n".join(e(x["ask"][k]) for k, _ in ASK)
    ok = sum(k["ok"] for k in x["checks"])
    got = "".join(f'<li><b>{e(p)}, {kday(d)}: {e(r)}</b> {e(s)}</li>' for p, d, r, s in real.get(x["n"], []))
    got = f"<ul>{got}</ul>" if got else "<p>아직 진짜 앱에서는 해 보지 않았어요. 앱에서는 결과가 다를 수 있어요.</p>"
    smp = f'<h3>함께 넣은 연습용 자료</h3><p>지어낸 자료예요. 진짜 이름이나 번호가 아니에요.</p><div class="paper" id="smp">{md(x["sample"])}</div>' if x.get("sample") else ""
    q = x["quiz"]
    opts = "".join(f'<button{" data-ok" if o["ok"] else ""} data-why="{e(o["why"])}">{e(o["t"])}</button>' for o in q["options"])
    prev = f'<a href="{T[i-1]["file"]}">이전: {e(T[i-1]["title"])}</a>' if i else '<a href="index.html">활용법 모두 보기</a>'
    nxt = f'<a class="next" href="{T[i+1]["file"]}">다음: {e(T[i+1]["title"])}</a>' if i + 1 < len(T) else '<a class="next" href="index.html">활용법 모두 보기</a>'
    return head(f'{x["title"]} · AI 비서 활용법', x["lead"], "../", "tips") + f"""<header class="hero {c}"><div class="wrap"><div><h1>{e(x["title"])}</h1><p>{e(x["lead"])}</p></div><div class="pic">{APPPIC[x["app"]]}</div></div></header>
<main id="main">
<section class="wrap"><h2>이럴 때 써요</h2><p>{e(x["why"])}</p>
<p><b>쓰는 앱:</b> {a}. {age}</p>
<div class="deep"><p>{e(x["found"])}</p></div></section>

<section class="wrap"><h2>부탁 쪽지</h2><p>복사한 뒤 내 상황에 맞게 바꿔 쓰세요.</p>
<div class="note" id="ask">{note}</div><button class="main" data-copy="#ask">쪽지 복사하기</button>
{smp}</section>

<section class="wrap"><h2>따라 하기</h2><ol>{"".join(f"<li>{e(s)}</li>" for s in x["steps"])}</ol></section>

<section class="wrap"><h2>시험해 봤어요</h2>
<p>{kday(x["date"])}에 피클이나 뮤즈가 아닌 <b>대역 AI(Claude)</b>에게 같은 쪽지를 주고 시험했어요. 확인할 것 {len(x["checks"])}개 가운데 <b>{ok}개</b>를 통과했어요.</p>
<ul class="marks">{"".join(f'<li class="{"ok" if k["ok"] else "no"}"><b>{"통과" if k["ok"] else "부족"}</b><span>{e(k["t"])}<small>{e(k["why"])}</small></span></li>' for k in x["checks"])}</ul>
<div class="cmp2"><details><summary>“{e(x["rough"])}”라고만 했을 때</summary><div class="paper">{md(x["result_rough"])}</div></details>
<p>{e(x["say_rough"])}</p>
<details><summary>쪽지로 부탁했을 때</summary><div class="paper">{md(x["result_good"])}</div></details>
<p>{e(x["say_good"])}</p></div>
<h3>진짜 앱에서는요?</h3>{got}</section>

<section class="wrap"><h2>조심할 점</h2><ul>{"".join(f"<li>{e(s)}</li>" for s in x["limits"])}</ul>
<div class="deep">{"".join(f"<p>{e(s)}</p>" for s in x["deep"])}</div></section>

<section class="wrap"><h2>앱 없이 해 보기</h2><p>{e(x["kid"])}</p>
<div class="quiz"><p class="q">{e(q["q"])}</p><div class="opts">{opts}</div><p class="say" hidden aria-live="polite"></p></div></section>
<div class="wrap pager">{prev}{nxt}</div>
""" + foot("", "../", [(s["title"], s["url"]) for s in x["sources"]], kday(x["date"]))


def tip_index(T, real):
    kinds = sorted({x["kind"] for x in T})
    pills = "".join(f'<button class="pill" data-kind="{e(k)}" aria-pressed="{"false" if k else "true"}">{e(k) or "모두"}</button>' for k in [""] + kinds)
    return head("매일 하나, 활용법 · AI 비서 교실", "피클과 뮤즈 같은 AI 비서의 활용법을 매일 조사하고 시험해서 하나씩 쌓는 곳", "../", "tips") + f"""<header class="hero sky"><div class="wrap"><div><h1>매일 하나, 활용법</h1><p>매일 활용법을 하나 찾아 시험해 보고, 따라 할 수 있게 적어요.</p></div><div class="pic">{scene(NOTE + place(ROBOT, 0, 66, 150))}</div></div></header>
<main id="main">
<section class="wrap"><h2>활용법 {len(T)}개</h2>
<div class="row filter">{pills}</div>
<ol class="path tips">{"".join(card(x, "../", real) for x in reversed(T))}</ol></section>

<section class="wrap"><h2>어떻게 만드나요?</h2>
<ol><li><b>조사:</b> 공식 안내와 사용기에서 활용법을 찾아요.</li><li><b>시험:</b> 같은 일을 대충 부탁했을 때와 쪽지로 부탁했을 때를 견줘요.</li><li><b>채점:</b> 미리 정한 확인할 것으로 결과를 살펴보고, 부족한 점도 그대로 적어요.</li></ol>
<p>이 일은 AI가 날마다 자동으로 해요. 시험도 피클이나 뮤즈가 아니라 <b>대역 AI(Claude)</b>로 해요. 진짜 앱에서 해 본 활용법에는 “앱에서 해 봄”이라고 적어요. 틀린 내용이 있을 수 있으니 중요한 일은 꼭 다시 확인하세요.</p>
<div class="deep"><p>두 앱을 자동으로 조작하지 않는 까닭은 약관 때문이에요. 피클은 회사가 제공하는 앱이 아닌 수단으로 접근하는 것을 막고, 뮤즈는 사람이 의미 있게 감독하라고 요구해요.</p></div></section>
""" + foot("", "../", [S["ptos"], S["mtos"]])


def index():
    T, real = tips(), tried()
    daily = f"""<section class="wrap"><h2>매일 하나, 활용법</h2>
<p>활용법을 매일 하나씩 찾아 시험하고 쌓아요. 단원을 마쳤다면 골라서 따라 해 보세요.</p>
<ol class="path tips">{"".join(card(x, "", real) for x in T[:-4:-1])}</ol>
<div class="pager"><a class="next" href="tips/index.html">활용법 모두 보기</a></div></section>

""" if T else ""
    ages = "".join(f'<button class="pill" data-level="{lv}" data-say="{e(t)}">{n}</button>' for n, lv, t in AGES)
    path = "".join(f'<li><a href="lessons/{x["slug"]}.html" data-stamp="{x["slug"]}"><span class="n">{i}</span><span><strong>{x["t"]}</strong><span class="d">{x["d"]}</span></span><span class="t">{x["min"]}분</span></a></li>' for i, x in enumerate(L, 1))
    words = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in WORDS)
    return head(SITE, "초등학교 고학년부터 어른까지, 피클과 뮤즈 같은 AI 비서를 이해하고 안전하게 쓰는 법을 놀이로 배우는 교안", "") + f"""<header class="hero"><div class="wrap"><div><h1>AI 비서에게 심부름을 맡겨 볼까?</h1><p>피클과 뮤즈는 대답만 하지 않고 일을 대신 해 주는 AI예요. 또렷하게 부탁하고, 읽고 허락하고, 결과를 확인하는 법을 놀이로 배워요.</p></div><div class="pic">{scene(BOTH)}</div></div></header>
<main id="main">
<section class="wrap"><h2>나는 몇 살인가요?</h2>
<p>나이에 따라 쓸 수 있는 앱이 달라요. 골라 보세요.</p>
<div class="game tabs" data-keep="age"><div class="row">{ages}</div><p class="say" hidden aria-live="polite"></p></div>
<p>위쪽의 <b>쉽게</b>와 <b>자세히</b> 버튼으로 설명의 깊이를 언제든 바꿀 수 있어요. ‘자세히’에는 어른과 직장인을 위한 설명이 더 나와요.</p></section>

<section class="wrap"><h2>일곱 단원</h2>
<p id="stampCount" aria-live="polite"></p>
<ol class="path">{path}</ol></section>

{daily}<section class="wrap"><h2>이렇게 써 보세요</h2>
<ul><li><b>혼자서:</b> 하루에 한 단원씩, 일주일이면 끝나요.</li><li><b>가족과:</b> 4단원의 심부름을 함께 이끌고, 7단원의 ‘사람 비서 놀이’를 해 보세요.</li><li><b>교실에서:</b> 1단원, 4단원, 사람 비서 놀이를 묶으면 40분 수업이 돼요.</li></ul></section>

<section class="wrap"><h2>낱말 풀이</h2><dl class="words">{words}</dl>
<button class="pill" id="reset">도장과 점검 표시 지우기</button></section>
""" + foot("", "")


if __name__ == "__main__":
    (ROOT / "index.html").write_text(index(), encoding="utf8")
    (ROOT / "lessons").mkdir(exist_ok=True)
    for i, x in enumerate(L, 1):
        h = lesson(i, x)
        assert "{{" not in h and "@@" not in h
        (ROOT / "lessons" / f'{x["slug"]}.html').write_text(h, encoding="utf8")
    (ROOT / "tips").mkdir(exist_ok=True)
    T, real = tips(), tried()
    assert [x["n"] for x in T] == list(range(1, len(T) + 1)), "활용법 번호가 이어지지 않는다"
    for x in T:
        (ROOT / "tips" / x["file"]).write_text(tip(x, T, real), encoding="utf8")
    (ROOT / "tips/index.html").write_text(tip_index(T, real), encoding="utf8")
    (ROOT / "assets/icon.svg").write_text(PICKLE.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '), encoding="utf8")
    print("만든 파일:", 2 + len(L) + len(T))
