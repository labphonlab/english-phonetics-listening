"""第7回（弱形・短縮形）の「聞いて練習」ページと聞き取りテストを作る。build_web.py の main() から呼ぶ。

音声は ../lecture07/audio の公開ライセンス録音だけ（us_＝Wikimedia Commons の米音辞書形、ll_＝Lingua Libre）。
深澤（2015）の文（fk_）は公開しない。Commons・Lingua Libre には教科書の例文の録音が無いので、このページは
「同じ話者による強形・弱形の語」「肯定と否定短縮形」「短縮形の辞書形」「口語の縮約」で組んだ（第7章 2.1〜2.3・2.6・2.9 に対応）。
出典情報は ../lecture07/_commons/selected.json（tools/fetch_sel.py が Commons の API から取った作者・ライセンス）。
テストの対（pair）・強弱の選択（pick）は、すべて同じ話者（Dvortygirl）の録音で組み、assert で確かめる。
CC BY 4.0 の録音は使わない（shan't など。第6回で判断待ちのため）。
"""
import html, json, os, re, shutil, subprocess

import test_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
L7 = os.path.join(ROOT, "lecture07")
SEL = json.load(open(os.path.join(L7, "_commons", "selected.json")))
TEST_ID = "l07-weak"
LIC_URL = {"CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.ja", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.ja",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.ja", "Public domain": ""}


def path(k):
    return os.path.join(L7, "audio", k + ".mp3")


def who(k):
    a = SEL[k]["artist"]
    a = re.sub(r"No machine-readable author provided\.\s*(\S+) assumed.*", r"\1", a, flags=re.S)
    m = re.match(r"Speaker:\s*(\S.*)", a)
    return (m.group(1).split("\n")[0] if m else a.split("\n")[0]).strip() or "（記載なし）"


def source(k):
    return SEL[k]["title"][len("File:"):], SEL[k]["lic"], who(k)


def dvg(k):
    """Dvortygirl の録音か（作者欄か説明欄に名前がある）"""
    v = SEL[k]
    return "Dvortygirl" in v["artist"] or "Dvortygirl" in v["desc"]


USED = []


def use(k):
    assert os.path.exists(path(k)), k
    assert k.startswith(("us_", "ll_")) and SEL[k]["lic"] in LIC_URL, k   # 公開不可・CC BY 4.0 を載せない
    if k not in USED:
        USED.append(k)


def btn(k, en, ja):
    use(k)
    return f'<button class="w" data-a="audio/{k}.mp3"><span class="en">{html.escape(en)}</span><span class="ja">{html.escape(ja)}</span></button>'


def quiz(ka, kb, wa, wb):
    return (f'<button class="q" data-pair="audio/{ka}.mp3|audio/{kb}.mp3" data-words="{html.escape(wa)}|{html.escape(wb)}" '
            f'aria-label="{html.escape(wa)} か {html.escape(wb)} のどちらかが流れる">どっち？</button>')


def pair(ka, la, ja_a, kb, lb, ja_b, qa, qb):
    use(ka); use(kb)
    return f'<div class="pair">{btn(ka, la, ja_a)}{btn(kb, lb, ja_b)}{quiz(ka, kb, qa, qb)}</div><p class="res" aria-live="polite"></p>'


def row(items):
    return '<div class="row">' + "".join(items) + "</div>"


# 強形・弱形の対（同じ話者 Dvortygirl）：(語, 強形の録音, 強形IPA, 弱形の録音, 弱形IPA, 意味)
SW = [("a", "us_a_s", "[eɪ]", "us_a_u", "[ə]", "1つの"), ("an", "us_an", "[æn]", "us_an_u", "[ən]", "1つの"), ("the", "us_the_s", "[ðiː]", "us_the_u", "[ðə]", "その"),
      ("than", "us_than_s", "[ðæn]", "us_than_u", "[ðən]", "〜より"), ("was", "us_was_s", "[wɑːz]", "us_was_u", "[wəz]", "〜だった"),
      ("for", "us_for", "[fɔːr]", "us_for_u", "[fə˞]", "〜のために"), ("them", "us_them", "[ðem]", "us_them_u", "[ðəm]", "彼らを"),
      ("you", "us_you", "[juː]", "us_you_u", "[jə]", "あなた"), ("your", "us_your", "[jʊr]", "us_your_u", "[jə˞]", "あなたの")]
# 肯定と否定短縮形（同じ話者）：(肯定, 録音, 否定, 録音, 意味, 否定の意味)
NEG = [("will", "us_will", "won't", "us_won_t", "〜だろう", "〜しない"), ("can", "us_can", "can't", "us_can_t", "〜できる", "〜できない"), ("is", "us_is", "isn't", "us_isn_t", "〜である", "〜でない"),
       ("was", "us_was", "wasn't", "us_wasn_t", "〜だった", "〜でなかった"), ("would", "us_would", "wouldn't", "us_wouldn_t", "〜だろう", "〜しないだろう"),
       ("could", "us_could", "couldn't", "us_couldn_t", "〜できた", "〜できなかった"), ("have", "us_have", "haven't", "us_haven_t", "（完了）", "（完了の否定）"),
       ("has", "us_has", "hasn't", "us_hasn_t", "（完了）", "（完了の否定）")]
SHORT = [("I'm", "am"), ("I've", "have"), ("I'll", "will"), ("I'd", "would/had"), ("you're", "are"), ("you've", "have"), ("you'll", "will"), ("you'd", "would/had"),
         ("he's", "is/has"), ("he'll", "will"), ("she's", "is/has"), ("we're", "are"), ("they're", "are"), ("it's", "is/has"), ("that's", "is"), ("there's", "is"), ("what's", "is"), ("who's", "is")]
NEGS = ["don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't", "haven't", "hasn't", "hadn't", "won't", "wouldn't", "shouldn't", "couldn't", "can't", "mustn't"]
COLL = [("gonna", "going to"), ("wanna", "want to"), ("gotta", "(have) got to"), ("gimme", "give me"), ("kinda", "kind of"), ("outta", "out of")]


def key_of(w):
    b = w.replace("'", "_")
    return "us_" + b if "us_" + b in SEL else "ll_" + b


def body():
    o = []
    o.append('<section id="sw"><h2><span class="no">1</span>強形と弱形</h2>')
    o.append('<p class="lead">同じ話者が強く（強形）・弱く（弱形）読んだ語です。濃い色の左が強形、右が弱形。<b>どっち？</b> を押すと一方が流れるので、聞こえた方をタップしてください。'
             '母音が [æ]・[iː] などから [ə] に近づくのを聞き取ります。</p><div class="card">')
    for w, ks, is_, kw, iw, ja in SW:
        o.append(pair(ks, f"{w} {is_}", f"強形・{ja}", kw, f"{w} {iw}", "弱形", f"強形 {w}", f"弱形 {w}"))
    o.append('<p class="sub">弱形の録音には、短い句の中で読まれたもの（an egg・I was there・wait for me・see them）が含まれます。文の中の弱形は、授業で深澤（2015）の録音を聞きます。</p></div>')
    o.append('<div class="point"><b>ポイント</b>機能語は、対比・訂正・文末・単独のときだけ強形。ふつうは弱形。</div></section>')

    o.append('<section id="neg"><h2><span class="no">2</span>肯定と否定短縮形</h2>')
    o.append('<p class="lead">否定短縮形は「肯定形＋ nt」とは限りません（will → won&#39;t、can → can&#39;t）。<b>どっち？</b> で聞き分けましょう。</p><div class="card">')
    for a, ka, b, kb, ja, jb in NEG:
        o.append(pair(ka, a, ja, kb, b, jb, a, b))
    o.append('<p class="sub">8対とも同じ話者（Dvortygirl）。can と can\'t は母音・長さ・文強勢で区別される。</p></div>')
    o.append('<div class="point"><b>ポイント</b>/t/ の開放が弱くても、否定の手がかりは残る。</div></section>')

    o.append('<section id="sh"><h2><span class="no">3</span>短縮形を聞く</h2>')
    o.append('<p class="lead">辞書形を単独で読んだ録音です。アポストロフィの後を、独立した一音節にしません。ボタンの下は元の形。</p><div class="card">')
    o.append('<h3>代名詞＋動詞</h3>' + row([btn(key_of(w), w, "= " + e) for w, e in SHORT]))
    o.append('<h3 class="mt">否定短縮形</h3>' + row([btn(key_of(w), w, "") for w in NEGS]))
    o.append('<p class="sub">he\'s・she\'s・it\'s は is と has、I\'d・you\'d は would と had の両方を表す。後ろの語で決める。mustn\'t は別の話者（Grendelkhan）。</p></div>')
    o.append('<div class="point"><b>ポイント</b>前の語末から次の音へ滑らかに。独立した一音節を足さない。</div></section>')

    o.append('<section id="co"><h2><span class="no">4</span>口語の短縮・文末の強形</h2><div class="card">')
    o.append('<h3>口語でのさらなる短縮</h3>' + row([btn(key_of(w), w, e) for w, e in COLL])
             + '<p class="sub">gonna は「be going to ＋ 動詞」だけ。I\'m gonna the store. とは言わない。outta は別の話者（Paul2520）。</p>')
    o.append('<h3 class="mt">文末に残る機能語は強形</h3>' + row([btn("us_I_know_you_are_but_what_am_I", "I know you ARE, but what AM I?", "文末の are・am")])
             + '<p class="sub">Steve Shives（CC0）の録音。文末なので are・am は短縮できず、強形で残る。</p></div>')
    o.append('<div class="point"><b>ポイント</b>Yes, she IS.（× Yes, she\'s.）。主語に付く助動詞の短縮形は独立できない。</div>')
    o.append('<p class="notes">授業スライドの文の例（I know you like it・The play\'ll begin soon など、深澤 2015 の音声）は、著作権の都合で授業中だけ再生します。'
             '公開ライセンスの文の録音が見つからなかったので、このページは語・短縮形で練習します。</p></section>')
    return "\n".join(o)


EXTRA_CSS = """
h3{margin:0 0 8px;font-size:17px}h3.mt{margin-top:14px}
.row{display:grid;grid-template-columns:repeat(auto-fill,minmax(100px,1fr));gap:8px;margin-bottom:6px}
.row .w{min-height:58px;padding:6px 2px}.row .w .en{font-size:17px;white-space:nowrap}.row .w .en::before{font-size:11px}
.row .w .ja{font-size:12px}
.pair .w .en{font-size:19px}.pair .w .ja{font-size:12px}
.pair+.res{margin:2px 0 6px}
.sub{font-size:14px;color:var(--sub);margin:4px 0 10px}
nav{gap:6px;overflow-x:auto;padding:8px 12px}nav a{flex:1 0 auto;padding:8px 10px;font-size:14px}
"""


def credits():
    rows = []
    for k in USED:
        f, lic, name = source(k)
        page = "https://commons.wikimedia.org/wiki/File:" + f.replace(" ", "_")
        lic_html = f'<a href="{LIC_URL[lic]}">{lic}</a>' if LIC_URL[lic] else lic
        rows.append(f'<tr><td>{html.escape(k[3:].replace("_", " "))}</td><td><a href="{html.escape(page)}">{html.escape(name)}</a></td><td>{lic_html}</td></tr>')
    return "\n".join(rows)


def test_items():
    its = []
    for a, ka, b, kb, ja, jb in NEG:
        assert dvg(ka) and dvg(kb), (a, b)   # 対は同じ話者
        use(ka); use(kb)
        its.append({"kind": "pair", "sec": "肯定と否定短縮形", "contrast": f"{a}–{b}", "a": a, "b": b, "aSrc": f"audio/{ka}.mp3", "bSrc": f"audio/{kb}.mp3", "aJa": ja, "bJa": jb})
    for i, (w, ks, is_, kw, iw, ja) in enumerate(SW):
        assert dvg(ks) and dvg(kw), w
        k, ans = (ks, "強形") if i % 2 == 0 else (kw, "弱形")   # 強形・弱形を交互に出す
        use(k)
        its.append({"kind": "pick", "sec": "強形か弱形か", "contrast": "強形・弱形", "word": w, "src": f"audio/{k}.mp3", "ask": "強形？ 弱形？",
                    "opts": ["強形", "弱形"], "optJa": ["はっきり・長め", "短く・[ə]"], "ans": ans})
    for w, e in COLL[:3]:
        k = key_of(w); use(k)
        its.append({"kind": "pick", "sec": "口語の短縮", "contrast": "gonna・wanna・gotta", "word": "？", "src": f"audio/{k}.mp3", "ask": "どれが流れた？",
                    "opts": [c[0] for c in COLL[:3]], "optJa": [c[1] for c in COLL[:3]], "ans": w})
    return its


def build(PAGE, CSS, JS):
    USED.clear()
    b = body()
    its = test_items()
    d = os.path.join(WEB, "lecture07")
    ad = os.path.join(d, "audio")
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    os.makedirs(ad)
    for k in USED:
        assert k.startswith(("us_", "ll_")) and not k.startswith(("fk_", "ga_", "rp_")), k
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", path(k), "-map_metadata", "-1", "-c:a", "copy", "-write_xing", "0", os.path.join(ad, k + ".mp3")], check=True)
    page = (PAGE.replace("英語音声学　第3回", "英語音声学　第7回").replace("子音を聞いて練習", "弱形・短縮形を聞いて練習")
            .replace('<a href="#s31">3.1 語対</a><a href="#s32">3.2 文脈</a>', '<a href="#sw">強形・弱形</a><a href="#neg">否定短縮</a><a href="#sh">短縮形</a><a href="#co">口語</a>')
            .replace("{body}", b).replace("{credits}", credits()).replace("{n}", str(len(USED))).replace("{css}", CSS + EXTRA_CSS).replace("{js}", JS))
    assert "第7回" in page and "#sw" in page and "fk_" not in page
    open(os.path.join(d, "index.html"), "w").write(page)
    intro = "流れた語を聞いて、肯定形と否定短縮形のどちらか、強形か弱形か、口語の縮約形のどれかを選びます。"
    t = test_page.render(its, TEST_ID, "第7回", "弱形・短縮形の聞き取りテスト", intro)
    assert "fk_" not in t
    open(os.path.join(d, "test.html"), "w").write(t)
    print("lecture07:", len(USED), "files,", len(its), "test items")
