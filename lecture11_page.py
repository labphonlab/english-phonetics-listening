"""第11回（イントネーションの型）の「聞いて練習」ページと聞き取りテストを作る。build_web.py の main() から呼ぶ。

音声は ../lecture11/audio の公開ライセンス録音だけ（us_＝Wikimedia Commons の米音、ll_＝Lingua Libre）。深澤（2015）の文（fk_）は公開しない。
us_fa6 は Commons の Frank and Alice dialogue（パブリックドメイン）から切り出したもの（切り出し位置は ../lecture11/_commons/dialogue_cuts.json）。
範囲は授業スライドと同じ：上昇と下降、下降と下降上昇、文の種類ごとの傾向、並べるとき、核の語。スライドで扱わない区別（高い・低い、上昇下降）は問わない。
上がる・下がるの正解は、録音の F0 を測って決めた（../lecture11/f0_measured.tsv）。動きが小さい録音・途中で線が切れて末尾が決められない録音は
テストに使わない（MEASURED の assert で確かめる）。核の語は、最高点がその語にあり（WORDS、MFA の語境界）、その後は低いままの録音だけ（AFTER）。耳での判定はしていない。
2026-12-22 に範囲を基本にしぼり、核の語を問う形に変えて TEST_ID を l11-intonation-c にした（前の版の回答と混ぜない）。
第11回は発音練習・発音テストのページを作っていない（speak.html・record.html・analyze.html は無い）。
"""
import csv, html, json, os, re, shutil, subprocess

import test_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
L11 = os.path.join(ROOT, "lecture11")
SEL = json.load(open(os.path.join(L11, "_commons", "selected.json")))
CUTS = json.load(open(os.path.join(L11, "_commons", "dialogue_cuts.json")))
MEASURED = {r["key"]: r for r in csv.DictReader(open(os.path.join(L11, "f0_measured.tsv")), delimiter="\t")}
TEST_ID = "l11-intonation-c"
WORDS = json.load(open(os.path.join(L11, "f0_peak_words.json")))   # F0 の最高点がある語（MFA の語境界。../lecture11/tools/recheck_nuc.py）
AFTER = json.load(open(os.path.join(L11, "f0_after_peak.json")))   # その語の後の最高の高さ（../lecture11/tools/check_nuc_test.py）
LIC_URL = {"CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.ja", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.ja",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.ja", "Public domain": ""}


def sel(k):
    return SEL[CUTS[k]["src"]] if k in CUTS else SEL[k]


def path(k):
    return os.path.join(L11, "audio", k + ".mp3")


def who(k):
    a = re.sub(r"<[^>]+>", "", sel(k)["artist"])
    m = re.match(r"Speaker:\s*(\S.*)", a)
    return (m.group(1).split("Recorder")[0].split("\n")[0] if m else a.split("\n")[0]).strip() or "（記載なし）"


def voice(k):
    """同じ人の声かどうかの確認用（会話は話し手の名まで）"""
    return who(k) + "/" + CUTS[k]["who"] if k in CUTS else who(k)


def phrase(k):
    if k in CUTS:
        return CUTS[k]["text"] + "（会話から切り出し）"
    t = sel(k)["title"]
    m = re.match(r"File:LL-Q1860 \(eng\)-.+?-(.+)\.wav$", t) or re.match(r"File:En-us-(.+)\.\w+$", t)
    return m.group(1) if m else k.split("_", 1)[1].replace("_", " ")


USED = []


def ok(k):
    assert k.startswith(("us_", "ll_")) and not k.startswith(("fk_", "ga_", "rp_")), k   # 公開不可の音声を載せない
    assert sel(k)["lic"] in LIC_URL, (k, sel(k)["lic"])   # CC0・CC BY-SA・PD だけ（CC BY 4.0 は載せない）


def use(k):
    assert os.path.exists(path(k)), k
    ok(k)
    if k not in USED:
        USED.append(k)


def btn(k, en, ja):
    use(k)
    return f'<button class="w" data-a="audio/{k}.mp3"><span class="en">{html.escape(en)}</span><span class="ja">{html.escape(ja)}</span></button>'


def quiz(ka, kb, wa, wb):
    assert voice(ka) == voice(kb), (ka, kb)   # 対は同じ話者
    return (f'<button class="q" data-pair="audio/{ka}.mp3|audio/{kb}.mp3" data-words="{html.escape(wa)}|{html.escape(wb)}" '
            f'aria-label="{html.escape(wa)} か {html.escape(wb)} のどちらかが流れる">どっち？</button>')


def pair(ka, la, ja_a, kb, lb, ja_b):
    use(ka); use(kb)
    return f'<div class="pair">{btn(ka, la, ja_a)}{btn(kb, lb, ja_b)}{quiz(ka, kb, la, lb)}</div><p class="res" aria-live="polite"></p>'


def row(items, same=True):
    if same:
        assert len({voice(k) for k, _, _ in items}) == 1, [voice(k) for k, _, _ in items]
    return '<div class="row">' + "".join(btn(k, en, ja) for k, en, ja in items) + "</div>"


def answer(text):
    return f'<details><summary>答えを見る</summary><p>{text}</p></details>'


# 1 句末の上がり・下がり（教科書 1.1・1.2・2.3・2.4）：Sapaa。並びはばらばら
END = [("ll_is_this_seat_taken_sp", "Is this seat taken?", "この席、空いていますか"), ("ll_please_speak_more_slowly_sp", "Please speak more slowly.", "もっとゆっくり話してください"),
       ("ll_are_you_OK_sp", "Are you OK?", "大丈夫ですか"), ("ll_I_m_afraid_not_sp", "I'm afraid not.", "残念ながら違います"),
       ("ll_we_have_company_sp", "We have company.", "お客さんが来た"), ("ll_may_I_pass_through_sp", "May I pass through?", "通ってもいいですか")]
# 2 下がって終わるか、もう一度上がるか（1.3・2.3）：Hello は EncycloPetey、ほかは Vealhurl
HELLO = [("us_hello_2", "Hello ①", "上がって終わる（上昇）"), ("us_hello_1", "Hello ②", "下がって上がる（下降上昇）")]
FALL = [("ll_excuse_me", "Excuse me.", "すみません"), ("ll_such_is_life", "Such is life.", "人生そんなもの")]
FR = [("ll_in_my_opinion", "In my opinion…", "私の考えでは…"), ("ll_see_you_soon", "See you soon.", "またね")]
# 3 疑問文（2.4）：Sapaa
WHQ = [("ll_how_do_you_mean_sp", "How do you mean?", "どういう意味？"), ("ll_what_day_is_today_sp", "What day is today?", "今日は何曜日？"),
       ("ll_how_many_languages_do_you_speak_sp", "How many languages do you speak?", "何か国語を話しますか"), ("ll_I_beg_your_pardon_sp", "I beg your pardon?", "何とおっしゃいました？")]
# 4 並べるとき・選ぶとき（2.3）
LIST = [("ll_on_your_mark_get_set_go", "On your mark, get set, go.", "位置について、用意、どん"), ("us_Which_do_you_like_better_reading_or_watching_TV", "Which do you like better, reading or watching TV?", "読書とテレビ、どちらが好き？")]
# 5 核の語（2.2）
NUC = [("us_What_are_your_favorite_board_games", "What are your favorite board games?", "好きなボードゲームは？"), ("ll_what_did_I_tell_you", "What did I tell you?", "だから言ったでしょう")]


def body():
    o = []
    o.append('<section id="end"><h2><span class="no">1</span>終わりは、上がる？ 下がる？</h2>')
    o.append('<p class="lead">1人の話者（Sapaa さん）の声です。指で空中に線を描きながら聞き、答えを決めてから確かめましょう（教科書 1.1・1.2）。</p><div class="card">')
    o.append(row(END) + answer("上がる（上昇 ˊ）：Is this seat taken?／Are you OK?／May I pass through?<br>下がる（下降 ˋ）：Please speak more slowly.／I'm afraid not.／We have company."))
    o.append('</div><div class="point"><b>ポイント</b>まず、句の終わりだけを聞く。</div></section>')

    o.append('<section id="turn"><h2><span class="no">2</span>下がった後、もう一度上がる？</h2>')
    o.append('<p class="lead">下がってから、最後にもう一度上がる型を<b>下降上昇 ˇ</b>と呼びます（教科書 1.3・2.3）。</p><div class="card">')
    o.append('<h3>同じ Hello で比べる</h3>' + pair("us_hello_2", "Hello ①", "上昇 ˊ", "us_hello_1", "Hello ②", "下降上昇 ˇ"))
    o.append('<details><summary>声の高さの線を見る</summary><img class="f0" src="img/f0_hello.png" alt="Hello 2通りの声の高さの線。①は低い所から大きく上がる。②は高い所から下がって、また上がる">'
             '<p>線が上がれば、声が高くなります。先に耳で聞いてから見ましょう。</p></details>')
    o.append('<h3 class="mt">下がって終わる（下降 ˋ）</h3>' + row(FALL) + '<h3 class="mt">下がって、もう一度上がる（下降上昇 ˇ）</h3>' + row(FR))
    o.append('<p class="sub">Hello は EncycloPetey さん、ほかの4つは Vealhurl さんの声です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>下降は「言い切り」、下降上昇は「まだ続きがある」と聞こえやすい。</div></section>')

    o.append('<section id="q"><h2><span class="no">3</span>疑問文は、いつも上がる？</h2>')
    o.append('<p class="lead">WH疑問文は下降が多いと言われます。1つずつ予想してから聞きましょう。1と同じ Sapaa さんの声です（教科書 2.4）。</p><div class="card">')
    o.append(row(WHQ) + answer("下がる ˋ：How do you mean?／How many languages do you speak?<br>上がる ˊ：What day is today?／I beg your pardon?（聞き返し。下げると「すみません」というおわびになる）"))
    o.append('</div><div class="point"><b>ポイント</b>「WH疑問文は下降」は目安。上げて言うこともある。</div></section>')

    o.append('<section id="list"><h2><span class="no">4</span>並べるとき、選ぶとき</h2>')
    o.append('<p class="lead">どこで上がり、どこで下がるかを聞きましょう（教科書 2.3）。</p><div class="card">')
    o.append(row(LIST, same=False) + answer("mark ˊ → set ˊ → go ˋ<br>reading ˊ → watching TV ˋ"))
    o.append('<p class="sub">話者は順に Vealhurl さん、DroEsperanto さんです。</p></div>')
    o.append('<div class="point"><b>ポイント</b>続く所で上がり、最後で下がる。</div></section>')

    o.append('<section id="nuc"><h2><span class="no">5</span>核はどの語？</h2>')
    o.append('<p class="lead"><b>核</b>は、いちばん際立つ音節です。声が大きく動き始める語をさがしましょう。その語の後は、低いまま終わります（教科書 2.2）。</p><div class="card">')
    o.append(row(NUC, same=False) + answer("What are your favorite <b>BOARD</b> games?／What did I <b>TELL</b> you?"))
    o.append('<p class="sub">話者は順に DroEsperanto さん、Vealhurl さんです。</p></div>')
    o.append('<div class="point"><b>ポイント</b>核は、最後の語とは限らない。</div>')
    o.append('<p class="notes">授業スライドの音声（深澤 2015）は、著作権の都合で授業中だけ再生します。このページは、公開ライセンスの録音で同じ型を練習します。'
             '答えは、録音の声の高さ（F0）を測って決めました。</p></section>')
    return "\n".join(o)


EXTRA_CSS = """
h3{margin:0 0 8px;font-size:17px}h3.mt{margin-top:16px}
.row{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin-bottom:6px}
.row .w{min-height:58px;padding:8px 6px}.row .w .en{font-size:16px;line-height:1.25}.row .w .en::before{font-size:11px}
.row .w .ja{font-size:12px}
.pair .w .en{font-size:18px}.pair .w .ja{font-size:12px}
.pair+.res{margin:2px 0 6px}
.sub{font-size:14px;color:var(--sub);margin:8px 0 10px}
details{border:1px solid var(--line);border-radius:10px;padding:0 12px;margin:8px 0 4px;font-size:15px}
summary{padding:12px 0;font-weight:700;cursor:pointer}details p{margin:0 0 12px}
img.f0{width:100%;height:auto;border-radius:8px;background:#fff;display:block;margin-bottom:8px}
nav{gap:6px;overflow-x:auto;padding:8px 12px}nav a{flex:1 0 auto;padding:8px 10px;font-size:14px}
"""


def credits():
    rows = []
    for k in USED:
        s = sel(k)
        page = "https://commons.wikimedia.org/wiki/" + s["title"].replace(" ", "_").replace("?", "%3F")
        lic_html = f'<a href="{LIC_URL[s["lic"]]}">{s["lic"]}</a>' if LIC_URL[s["lic"]] else s["lic"]
        rows.append(f'<tr><td>{html.escape(phrase(k))}</td><td><a href="{html.escape(page)}">{html.escape(who(k))}</a></td><td>{lic_html}</td></tr>')
    return "\n".join(rows)


def st(a, b):
    import math
    return 12 * math.log2(b / a)


def pick(k, sec, contrast, word, ask, opts, ans):
    assert ans in opts, (ans, opts)
    use(k)
    return {"kind": "pick", "sec": sec, "contrast": contrast, "word": word, "src": f"audio/{k}.mp3", "ask": ask, "opts": list(opts), "optJa": ["" for _ in opts], "ans": ans}


def test_items():
    its = []
    # 1) 終わりは上がるか下がるか：すべて同じ話者（Sapaa）。最後の動きが 5 半音以上のものだけ（始まりは MFA の核母音）
    UD = ["上がる ˊ", "下がる ˋ"]
    for k, w, up in (("ll_is_this_seat_taken_sp", "is this seat taken", 1), ("ll_how_many_languages_do_you_speak_sp", "how many languages do you speak", 0), ("ll_what_time_is_it_sp", "what time is it", 1),
                     ("ll_I_know_sp", "I know", 0), ("ll_how_do_you_mean_sp", "how do you mean", 0), ("ll_are_you_religious_sp", "are you religious", 1),
                     ("ll_oh_my_God_sp", "oh my God", 0), ("ll_what_day_is_today_sp", "what day is today", 1), ("ll_we_have_company_sp", "we have company", 0), ("ll_I_beg_your_pardon_sp", "I beg your pardon", 1)):
        assert who(k) == "Sapaa", (k, who(k))
        p = [float(x) for x in MEASURED[k]["path"].split("→")]
        assert (st(p[-2], p[-1]) >= 5) if up else (st(p[-2], p[-1]) <= -5), (k, p)
        its.append(pick(k, "句末の動き", "上昇 / 下降", w, "終わりは上がる？ 下がる？", UD, UD[1 - up]))
    # 2) 終わり方の形：すべて同じ話者（Vealhurl）。下降だけか、下がってから 5 半音以上上がるか（測定表の shape と一致）
    SH = ["下がって終わる ˋ", "下がって、もう一度上がる ˇ"]
    for k, w, ans in (("ll_in_my_opinion", "in my opinion", 1), ("ll_excuse_me", "excuse me", 0), ("ll_is_that_so", "is that so", 1), ("ll_what_if", "what if", 0)):
        assert who(k) == "Vealhurl" and MEASURED[k]["shape"] in (("下降", "下降（始めに山）"), ("下降上昇",))[ans], (k, who(k), MEASURED[k]["shape"])
        p = [float(x) for x in MEASURED[k]["path"].split("→")]
        assert (st(p[-2], p[-1]) >= 5 and st(p[-3], p[-2]) <= -5) if ans else st(p[-2], p[-1]) <= -5, (k, p)
        its.append(pick(k, "動きの形", "下降 / 下降上昇", w, "終わり方は、どっち？", SH, SH[ans]))
    # 3) 核の語：F0 の最高点がその語の中にあり（WORDS）、そこから下がった後は最高点の 75% より上に戻らない（AFTER）＝最後の大きな動きがその語で始まる
    for k, w, opts, ans in (("us_What_TV_shows_do_you_like_to_watch", "what TV shows do you like to watch", ("TV", "like", "watch"), "TV"), ("us_What_are_your_favorite_board_games", "what are your favorite board games", ("what", "board", "games"), "board"),
                            ("us_fa6", "would you like to go see a movie tonight", ("like", "movie", "tonight"), "movie"), ("ll_what_did_I_tell_you", "what did I tell you", ("what", "tell", "you"), "tell"),
                            ("us_What_kind_of_films_do_you_like_best", "what kind of films do you like best", ("kind", "films", "best"), "films")):
        q = WORDS[k]
        assert q["word"].lower() == ans.lower() and q["word_start"] + .03 <= q["t"] <= q["word_end"] - .03, (k, q)   # 最高点が語の境目に近い録音は使わない
        assert AFTER[k]["ratio"] <= .75, (k, AFTER[k])
        its.append(pick(k, "核の語", " / ".join(opts), w, "核（いちばん際立つ所）はどの語？", opts, ans))
    return its


def build(PAGE, CSS, JS):
    USED.clear()
    b = body()
    its = test_items()
    d = os.path.join(WEB, "lecture11")
    ad = os.path.join(d, "audio")
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    os.makedirs(ad)
    os.makedirs(os.path.join(d, "img"), exist_ok=True)
    shutil.copy(os.path.join(L11, "fig", "f0_hello.png"), os.path.join(d, "img", "f0_hello.png"))
    for k in USED:
        ok(k)
        # ID3 タグなどのメタデータを消してコピー（音声データはそのまま）
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", path(k), "-map_metadata", "-1", "-c:a", "copy", "-write_xing", "0", os.path.join(ad, k + ".mp3")], check=True)
    page = (PAGE.replace("英語音声学　第3回", "英語音声学　第11回").replace("子音を聞いて練習", "イントネーションを聞いて練習")
            .replace('<a href="#s31">3.1 語対</a><a href="#s32">3.2 文脈</a>',
                     '<a href="#end">上がる・下がる</a><a href="#turn">もう一度上がる</a><a href="#q">疑問文</a><a href="#list">並べる</a><a href="#nuc">核</a>')
            .replace("{body}", b).replace("{credits}", credits()).replace("{n}", str(len(USED))).replace("{css}", CSS + EXTRA_CSS).replace("{js}", JS))
    link = '<a href="speak.html">話して練習</a>'   # この回には発音練習のページが無いので、共通の枠のリンクを外す
    assert link in page
    page = page.replace(link, '<a href="test.html">テスト</a>')
    assert "speak.html" not in page and "第11回" in page and "#turn" in page and "fk_" not in page
    open(os.path.join(d, "index.html"), "w").write(page)
    intro = "流れた文を聞いて、終わりが上がるか下がるか、もう一度上がるか、核がどの語にあるかを選びます。"
    t = test_page.render(its, TEST_ID, "第11回", "イントネーションの聞き取りテスト", intro)
    assert t.count("</b>（答え ") == 1
    t = t.replace("</b>（答え ", "</b>（あなたの答え ")   # 太字が正解、かっこの中が受講者の答え。正解と読みちがえないように
    assert "fk_" not in t
    open(os.path.join(d, "test.html"), "w").write(t)
    print("lecture11:", len(USED), "files,", len(its), "test items")
