"""소규모 주거용 특정건축물 양성화 홍보 카드뉴스 (1080x1350, 7장).

usage: python3 tools/make_cards_legalize.py <output_dir>
환경변수(선택): CONTACT_PHONE, CONTACT_EXTRA  — 마지막 장 연락처 줄에 그대로 표기
출처: 국토교통부 보도자료 2026.12.1 「12월 17일부터 1년 6개월간 소규모 주거용건축물 양성화 시행」
"""
import os, sys
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2:
    sys.exit("usage: python3 tools/make_cards_legalize.py <output_dir>")
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
CHROME = os.environ.get("CHROME_PATH")
PHONE = os.environ.get("CONTACT_PHONE", "").strip()
EXTRA = os.environ.get("CONTACT_EXTRA", "").strip()
HANDLE = "@present_architect"
SRC = "출처: 국토교통부 보도자료(2026.12.1) · 세부 기준은 시행령·지자체 조례 확인"
TOTAL = 7

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#0E1A2E;color:#F2F6FC;font-family:'Noto Sans CJK KR',sans-serif;word-break:keep-all;overflow:hidden}
.root{position:relative;width:1080px;height:1350px;padding:175px 88px 170px;display:flex;flex-direction:column;gap:30px}
.bg{position:absolute;left:0;top:0;z-index:0}
.root>*:not(.bg){position:relative;z-index:1}
.top{display:flex;justify-content:space-between;font-size:23px;font-weight:700;letter-spacing:.1em;color:#93A6C2}
.top .n{color:#5BA8F5}
.chip{align-self:flex-start;border:2px solid #5BA8F5;color:#5BA8F5;border-radius:999px;padding:8px 24px;font-size:25px;font-weight:700}
h1{font-size:68px;font-weight:900;line-height:1.18;letter-spacing:-.02em}
h1 .g,.g{color:#5BA8F5}
.lead{font-size:33px;color:#BCCAE0;line-height:1.5;font-weight:500}
.spacer{flex:1}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;gap:24px}
.src{font-size:20px;color:#7186A6;line-height:1.4;max-width:640px}
.logo{font-size:25px;font-weight:700;letter-spacing:.02em;white-space:nowrap}
.logo .ar{font-weight:400}.logo .ent{color:#DD743C;font-weight:500}
.box{border:2px solid #2A3D5C;border-radius:22px;padding:28px 36px;background:#15243D}
.box.hl{border-color:#5BA8F5}
.q{display:flex;flex-direction:column;gap:22px}
.q div{display:flex;gap:24px;font-size:34px;line-height:1.4;font-weight:500;align-items:flex-start}
.q div b{flex:0 0 46px;height:46px;border:2px solid #5BA8F5;border-radius:10px;margin-top:2px;position:relative}
.q div b:after{content:'';position:absolute;left:12px;top:4px;width:12px;height:24px;border:solid #5BA8F5;border-width:0 5px 5px 0;transform:rotate(45deg)}
.grid3{display:flex;flex-direction:column;gap:20px}
.row{display:flex;align-items:center;justify-content:space-between;gap:20px}
.row .k{font-size:34px;font-weight:700}
.row .k small{display:block;font-size:22px;color:#93A6C2;font-weight:500;margin-top:6px}
.row .v{font-size:58px;font-weight:900;color:#5BA8F5;white-space:nowrap}
.row .v span{font-size:30px;font-weight:700;color:#F2F6FC}
.note{font-size:24px;color:#93A6C2;line-height:1.5}
.steps{display:flex;flex-direction:column;gap:0}
.st{display:flex;gap:30px}
.st .c{display:flex;flex-direction:column;align-items:center}
.st .c i{width:70px;height:70px;border-radius:50%;border:3px solid #5BA8F5;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:30px;font-weight:900;color:#5BA8F5}
.st.last .c i{background:#5BA8F5;color:#0E1A2E}
.st .c u{flex:1;width:3px;background:#34496B;min-height:44px}
.st .t{padding:8px 0 26px}
.st .t h3{font-size:38px;font-weight:800}
.st .t p{font-size:27px;color:#BCCAE0;margin-top:8px;line-height:1.45}
.big{font-size:150px;font-weight:900;line-height:1;color:#5BA8F5;letter-spacing:-.03em}
.big span{font-size:60px;color:#F2F6FC;margin-left:10px}
.svc{display:flex;flex-direction:column;gap:20px}
.svc div{display:flex;gap:26px;align-items:baseline;font-size:33px;font-weight:500;line-height:1.4;border-bottom:1px solid #2A3D5C;padding-bottom:20px}
.svc div:last-child{border:0;padding:0}
.svc em{font-style:normal;color:#5BA8F5;font-weight:800;font-size:26px;flex:0 0 52px}
.svc small{display:block;font-size:23px;color:#93A6C2;margin-top:4px}
.cta{background:#5BA8F5;color:#0E1A2E;border-radius:24px;padding:38px 48px;display:flex;flex-direction:column;gap:16px}
.cta h2{font-size:50px;font-weight:900;line-height:1.25}
.cta p{font-size:28px;font-weight:600;line-height:1.5}
.contact{display:flex;flex-direction:column;gap:8px;font-size:30px;font-weight:700}
.contact div{display:flex;gap:22px;align-items:center}
.contact span{font-size:24px;color:#93A6C2;font-weight:600;flex:0 0 190px;letter-spacing:.06em}
"""

LN = 'stroke="#4A6286" stroke-width="2" fill="none"'
GD = 'stroke="#5BA8F5" stroke-width="3" fill="none"'
DS = 'stroke="#5BA8F5" stroke-width="3" fill="none" stroke-dasharray="12 10"'


def house_svg():
    # 기존 주택(실선) + 무허가 증축부(점선) → 양성화 개념도
    s = f'<svg class="bg" width="1080" height="1350" viewBox="0 0 1080 1350"><g opacity=".9" transform="translate(0,-120)">'
    s += f'<line x1="470" y1="610" x2="1000" y2="610" {LN}/>'
    s += f'<polyline points="520,610 520,420 650,320 780,420 780,610" {LN}/>'
    s += f'<rect x="560" y="470" width="60" height="60" {LN}/><rect x="680" y="500" width="54" height="110" {LN}/>'
    s += f'<rect x="780" y="470" width="170" height="140" {DS}/>'
    s += f'<rect x="820" y="510" width="50" height="50" {DS}/>'
    s += f'<polyline points="790,330 930,330 930,420" {DS}/>'
    s += f'<text x="865" y="660" text-anchor="middle" fill="#5BA8F5" font-size="22" font-weight="700" font-family="Noto Sans CJK KR">증축부 · 사용승인 전</text>'
    s += '</g></svg>'
    return s


def page(n, body, bg="", top_right=""):
    tr = top_right or f'<span class="n">{n:02d}</span> / {TOTAL:02d}'
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="root">{bg}<div class="top"><span>특정건축물 양성화 · 2026.12.17 시행</span><span>{tr}</span></div>
{body}
<div class="foot"><div class="src">{SRC}</div>
<div class="logo"><b>DIO PRESENT</b> <span class="ar">Architects</span> <span class="ent">&amp;Ent.</span></div></div>
</div></body></html>"""


cards = {}

cards["01_표지"] = page(1, """
<div class="spacer"></div>
<div class="chip">12월 17일 시행 · 1년 6개월 한시</div>
<h1>사용승인 없이 지은<br>우리 집,<br><span class="g">이제 양성화</span><br>할 수 있습니다</h1>
<div class="lead">「특정건축물 정리에 관한 특별조치법」<br>소규모 주거용 건축물 양성화, 핵심만 정리했습니다.</div>
""", bg=house_svg())

cards["02_해당여부"] = page(2, """
<div class="chip">혹시 우리 집도?</div>
<h1>이런 경우라면<br><span class="g">꼭 확인</span>하세요</h1>
<div class="box q">
<div><b></b>허가·신고 없이 증축하거나 대수선한 부분이 있다</div>
<div><b></b>사용승인을 받지 않고 사용 중인 주택이다</div>
<div><b></b>허가 없이 다른 용도로 바꿔 쓰고 있다</div>
<div><b></b>2023년 12월 31일 이전에 이미 다 지어졌다</div>
</div>
<div class="spacer"></div>
<div class="note">* 특정건축물: 「건축법」에 따른 허가(신고)·사용승인을 받지 않고<br>&nbsp;&nbsp;건축·대수선·용도변경한 건축물</div>
""")

cards["03_대상기준"] = page(3, """
<div class="chip">양성화 대상</div>
<h1>2023.12.31 당시<br><span class="g">사실상 완공된</span><br>주거용 건축물</h1>
<div class="box grid3">
<div class="row"><div class="k">단독주택<small>조례로 330㎡까지 완화 가능</small></div><div class="v">165<span>㎡ 이하</span></div></div>
<div class="row"><div class="k">다가구주택<small>연면적 기준</small></div><div class="v">660<span>㎡ 이하</span></div></div>
<div class="row"><div class="k">다세대주택<small>세대당 전용면적</small></div><div class="v">85<span>㎡ 이하</span></div></div>
</div>
<div class="spacer"></div>
<div class="note">단독·다가구는 연면적, 다세대는 세대당 전용면적 기준입니다.<br>지자체 조례에 따라 기준이 달라질 수 있어 사전 확인이 필요합니다.</div>
""")

cards["04_절차"] = page(4, """
<div class="chip">진행 절차</div>
<h1>신고부터<br><span class="g">사용승인서</span>까지</h1>
<div class="steps">
<div class="st"><div class="c"><i>1</i><u></u></div><div class="t"><h3>관할 지방정부에 신고</h3><p>건축주 또는 소유자가 양성화 대상 건축물을 신고</p></div></div>
<div class="st"><div class="c"><i>2</i><u></u></div><div class="t"><h3>지방건축위원회 심의</h3><p>신고받은 날부터 30일 이내 심의</p></div></div>
<div class="st last"><div class="c"><i>3</i></div><div class="t"><h3>사용승인서 발급</h3><p>심의를 거쳐 사용승인서를 발급받을 수 있습니다</p></div></div>
</div>
<div class="box" style="font-size:28px;line-height:1.55;color:#BCCAE0">신고 전에 <span class="g" style="font-weight:700">현황 파악과 도면 준비</span>가 먼저입니다.<br>제출 서류는 지자체별로 다를 수 있습니다.</div>
""")

cards["05_기간"] = page(5, """
<div class="chip">신청 기간</div>
<h1>기회는<br><span class="g">한시적</span>입니다</h1>
<div class="box hl" style="display:flex;flex-direction:column;gap:24px">
<div style="font-size:30px;color:#BCCAE0;font-weight:600">2026년 12월 17일부터</div>
<div class="big">1년 6개월<span></span></div>
<div style="font-size:30px;color:#BCCAE0;font-weight:600">한시 시행</div>
</div>
<div class="lead">현황 조사와 도면 준비에는 시간이 걸립니다.<br>마감이 가까워지면 접수가 몰릴 수 있으니<br><span class="g" style="font-weight:700">미리 대상 여부부터 확인</span>하세요.</div>
""")

cards["06_건축사역할"] = page(6, """
<div class="chip">왜 건축사와 함께해야 할까</div>
<h1>서류보다 먼저,<br><span class="g">정확한 현황</span>이<br>필요합니다</h1>
<div class="box svc">
<div><em>01</em><p>대상 여부 검토<small>준공 시점·면적 기준·조례 확인</small></p></div>
<div><em>02</em><p>현황 조사 · 실측<small>무단 증축·용도변경 부분 파악</small></p></div>
<div><em>03</em><p>현황 도면 작성<small>배치도·평면도·면적 산정</small></p></div>
<div><em>04</em><p>신고 서류 작성 · 심의 대응<small>지방건축위원회 심의 보완 대응</small></p></div>
</div>
""")

contact_rows = f'<div><span>INSTAGRAM</span>{HANDLE}</div>'
if PHONE:
    contact_rows = f'<div><span>TEL</span>{PHONE}</div>' + contact_rows
if EXTRA:
    contact_rows += f'<div><span>CONTACT</span>{EXTRA}</div>'

cards["07_상담문의"] = page(7, f"""
<div class="chip">무료 상담</div>
<h1>우리 집이<br>대상인지<br><span class="g">먼저 물어보세요</span></h1>
<div class="cta">
<h2>양성화 대상 여부<br>무료 상담</h2>
<p>주소와 건물 사진만 준비해 주시면<br>해당 여부와 진행 방법을 안내해 드립니다.</p>
</div>
<div class="spacer"></div>
<div class="contact">{contact_rows}<div><span>DM</span>프로필 메시지로 편하게 문의 주세요</div></div>
""", top_right='<span class="n">DIO PRESENT</span> Architects')

with sync_playwright() as p:
    kw = {"executable_path": CHROME} if CHROME else {}
    b = p.chromium.launch(**kw)
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for name, html in cards.items():
        pg.set_content(html, wait_until="load")
        over = pg.evaluate("() => { const r=document.querySelector('.root'); const last=[...r.children].filter(e=>!e.classList.contains('bg')).pop(); return Math.round(last.getBoundingClientRect().bottom); }")
        if over > 1195: print("WARN bottom", name, over)
        pg.screenshot(path=os.path.join(OUT, f"{name}.png"))
        print("saved", name)
    b.close()
