"""第11回（イントネーションの型）の「聞いて練習」ページと聞き取りテストを作る。build_web.py の main() から呼ぶ。

音声は ../lecture11/audio の公開ライセンス録音だけ（us_＝Wikimedia Commons の米音、ll_＝Lingua Libre）。深澤（2015）の文（fk_）は公開しない。
us_fa1〜us_fa10 は Commons の Frank and Alice dialogue（パブリックドメイン）を句ごとに切り出したもの（切り出し位置は ../lecture11/_commons/dialogue_cuts.json）。
上がる・下がるの正解は、録音の F0 を測って決めた（../lecture11/f0_measured.tsv）。動きが小さい録音・途中で線が切れて末尾が決められない録音・
高い／低いの境目にある録音はテストに使わない（MEASURED の assert で確かめる）。耳での判定はしていない。
ˋ と ˎ、ˊ と ˏ の区別は、話者の声域の取り方で変わるので問わない。問うのは「上がるか下がるか」「上がって下がるか、下がって上がるか」「声がいちばん高くなって大きく下がる語」だけ。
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
TEST_ID = "l11-intonation"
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
END2 = [("ll_excuse_me", "Excuse me.", "すみません"), ("ll_huh", "Huh?", "え？"), ("ll_such_is_life", "Such is life.", "人生そんなもの"), ("ll_like_it_or_not", "Like it or not…", "好むと好まざるとにかかわらず")]
# 2 同じ Hello を4通りで（1.5・3.1）：EncycloPetey
HELLO = [("us_hello_1", "Hello ①", "下がって上がる"), ("us_hello_2", "Hello ②", "低めから上がる"), ("us_hello_3", "Hello ③", "上がって少し下がる"), ("us_hello_4", "Hello ④", "上がって下がって上がる")]
# 3 WH疑問文と Yes–No 疑問文（2.4・2.14）：Sapaa
WHQ = [("ll_what_time_is_it_sp", "What time is it?", "何時ですか"), ("ll_how_do_you_mean_sp", "How do you mean?", "どういう意味？"), ("ll_what_day_is_today_sp", "What day is today?", "今日は何曜日？"),
       ("ll_how_many_languages_do_you_speak_sp", "How many languages do you speak?", "何か国語を話しますか"), ("ll_what_do_you_mean_sp", "What do you mean?", "どういう意味ですか")]
YN = [("ll_are_you_religious_sp", "Are you religious?", "信仰はありますか"), ("ll_are_you_doing_anything_tomorrow_sp", "Are you doing anything tomorrow?", "明日、予定はありますか"), ("ll_I_beg_your_pardon_sp", "I beg your pardon?", "何とおっしゃいました？（聞き返し）")]
# 4 向きが変わる音調（2.3）
RF = [("ll_I_know_sp", "I know.", "そうなんだよ"), ("ll_oh_my_God_sp", "Oh my God.", "なんてこと")]
FR = [("ll_would_you_like_to_go_out_with_me_sp", "Would you like to go out with me?", "一緒に出かけませんか"), ("ll_do_you_have_a_menu_in_English_sp", "Do you have a menu in English?", "英語のメニューはありますか")]
FR2 = [("ll_in_my_opinion", "In my opinion…", "私の考えでは…"), ("ll_see_you_soon", "See you soon.", "またね"), ("ll_is_that_so", "Is that so?", "そうなの？")]
# 5 並べるとき・選ぶとき（2.3 のリスト）
LIST1 = [("ll_on_your_mark_get_set_go", "On your mark, get set, go.", "位置について、用意、どん")]
LIST2 = [("us_Which_do_you_like_better_reading_or_watching_TV", "Which do you like better, reading or watching TV?", "読書とテレビ、どちらが好き？"),
         ("us_Do_you_watch_the_news_on_TV_or_read_newspapers", "Do you watch the news on TV or read newspapers?", "ニュースはテレビで見る？ 新聞で読む？")]
# 6 どの語に核がある？（2.2）
NUC = [("us_What_are_your_favorite_board_games", "What are your favorite board games?", "好きなボードゲームは？"), ("ll_what_are_you_looking_at", "What are you looking at?", "何を見ているの？"), ("ll_what_did_I_tell_you", "What did I tell you?", "だから言ったでしょう")]
# 7 会話（3.3）
TALK = [("us_fa1", "Hello, Alice! How are you?", "F：やあ、アリス。元気？"), ("us_fa2", "Hello, Frank!", "A：こんにちは、フランク"), ("us_fa3", "I'm good.", "A：元気よ"), ("us_fa4", "How are you doing?", "A：あなたこそ、元気？"),
        ("us_fa5", "I'm doing well, thanks.", "F：元気だよ、ありがとう"), ("us_fa6", "Would you like to go see a movie tonight?", "F：今夜、映画に行かない？"), ("us_fa7", "No, thank you.", "A：いいえ、けっこう"),
        ("us_fa8", "I'm going to watch a documentary on TV tonight.", "A：今夜はテレビで記録映画を見るの"), ("us_fa9", "Oh, okay.", "F：ああ、わかった"), ("us_fa10", "Bye, Alice.", "F：じゃあね、アリス")]


def body():
    o = []
    o.append('<section id="end"><h2><span class="no">1</span>句の終わりは、上がる？ 下がる？</h2>')
    o.append('<p class="lead">声の高さは、文の中でいちばん際立つ音節（<b>核</b>）から大きく動きます。まず、終わりが上がるか下がるかだけを聞きましょう。'
             '指で空中に線を描きながら聞くと、分かりやすくなります（教科書 1.1・1.2・2.3・2.4）。</p><div class="card">')
    o.append('<h3>話者A（Sapaa さん）</h3>' + row(END) + answer("上がる ↗：Is this seat taken?／Are you OK?／May I pass through?<br>下がる ↘：Please speak more slowly.／I'm afraid not.／We have company."))
    o.append('<h3 class="mt">話者B（Vealhurl さん）</h3>' + row(END2) + answer("上がる ↗：Huh?／Like it or not…<br>下がる ↘：Excuse me.／Such is life."))
    o.append('</div><div class="point"><b>ポイント</b>高い・低いは、その人の声の中で考える。ほかの人の高さと比べない。</div></section>')

    o.append('<section id="hello"><h2><span class="no">2</span>同じ Hello を4通りで</h2>')
    o.append('<p class="lead">1人の話者が、Hello を4通りの高さの動きで言っています。語は同じなので、違うのは音調だけです（教科書 1.5・3.1）。</p><div class="card">')
    o.append(row(HELLO))
    o.append('<h3 class="mt">どっちが流れた？</h3>' + pair("us_hello_2", "Hello ②", "上がって終わる", "us_hello_3", "Hello ③", "下がって終わる") + pair("us_hello_2", "Hello ②", "低めから上がる", "us_hello_4", "Hello ④", "上がって下がって上がる"))
    o.append('<details><summary>声の高さの図（F0）を見る</summary><img class="f0" src="img/f0_hello.png" alt="Hello 4通りの F0 曲線。①は約195から115 Hz へ下がり215 Hz へ上がる。②は約155から120 Hz へ下がった後245 Hz へ上がる。③は約110から180 Hz へ上がり145 Hz 前後へ下がる。④は約210 Hz まで上がり、115 Hz へ下がって、また205 Hz へ上がる">'
             '<p>横軸は時間（秒）、縦軸は声の高さ F0（Hz）。録音を Praat で測ったものです。先に耳で聞き、それから図と比べましょう。</p></details>')
    o.append('<p class="sub">どれも EncycloPetey さん（アメリカ英語）の録音です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>短い発話ほど、音調の形がはっきり分かる。</div></section>')

    o.append('<section id="turn"><h2><span class="no">3</span>途中で向きが変わる音調</h2>')
    o.append('<p class="lead">上がってから下がる動き（上昇下降）と、下がってから上がる動き（下降上昇）です。1組めも2組めも Sapaa さんの声です（教科書 2.3）。</p><div class="card">')
    o.append('<h3>上がって、下がる</h3>' + row(RF) + '<h3 class="mt">下がって、上がる</h3>' + row(FR) + '<h3 class="mt">下がって、上がる（Vealhurl さん）</h3>' + row(FR2))
    o.append('<p class="sub">下降上昇は「まだ続きがある」「けれども…」という含みでよく使われますが、いつもその意味になるわけではありません。</p></div>')
    o.append('<div class="point"><b>ポイント</b>音調の名前は「核からの動き」の名前。気持ちの名前ではない。</div></section>')

    o.append('<section id="q"><h2><span class="no">4</span>疑問文は、いつも上がる？</h2>')
    o.append('<p class="lead">WH疑問文は下降が多く、Yes–No 疑問文は上昇が多い、と言われます。同じ話者（Sapaa さん）の録音で確かめましょう。'
             '予想してから聞いてください（教科書 2.4・2.14）。</p><div class="card">')
    o.append('<h3>WH疑問文</h3>' + row(WHQ) + answer("上がる ↗：What time is it?／What day is today?<br>下がる ↘：How do you mean?／How many languages do you speak?／What do you mean?"))
    o.append('<h3 class="mt">Yes–No 疑問文と聞き返し</h3>' + row(YN) + answer("どれも上がる ↗。I beg your pardon は、下がると「すみません」というおわびになります。"))
    o.append('</div><div class="point"><b>ポイント</b>同じ人でも、WH疑問文を上げたり下げたりする。文の形だけで音調は決まらない。</div></section>')

    o.append('<section id="list"><h2><span class="no">5</span>並べるとき、選ぶとき</h2>')
    o.append('<p class="lead">続きがある所は上がり、最後は下がります。mark ↗、set ↗、go ↘。reading ↗ or watching TV ↘（教科書 2.3）。</p><div class="card">')
    o.append(row(LIST1 + LIST2, same=False))
    o.append('<p class="sub">1つ目は Vealhurl さん、2つ目と3つ目は DroEsperanto さん（アメリカ英語）の録音です。3つ目は TV ↗ or read newspapers ↘。</p></div>')
    o.append('<div class="point"><b>ポイント</b>まとまり（句）ごとに、核と音調が1つずつある。</div></section>')

    o.append('<section id="nuc"><h2><span class="no">6</span>どの語に核がある？</h2>')
    o.append('<p class="lead">核は、文の中でいちばん際立つ音節です。ここにある文では、声がいちばん高くなって、そこから大きく下がる所が手がかりになります（教科書 2.2）。</p><div class="card">')
    o.append(row(NUC, same=False) + answer("What are your favorite <b>BOARD</b> games?／What are you <b>LOOK</b>ing at?／What did I <b>TELL</b> you?"))
    o.append('<p class="sub">話者は順に DroEsperanto さん、Vealhurl さん、Vealhurl さんです。いつも最高点が核になるわけではありません。文の始めの方が高いことも、よくあります（教科書 2.8）。</p></div>')
    o.append('<div class="point"><b>ポイント</b>核は文の最後の語とは限らない。games や at の前に来ている。</div></section>')

    o.append('<section id="talk"><h2><span class="no">7</span>会話の中で</h2>')
    o.append('<p class="lead">Frank（F）と Alice（A）の会話です。1つずつ聞いて、どの語で声が大きく動くか、終わりが上がるか下がるかを書きとりましょう（教科書 3.3・3.12）。</p><div class="card">')
    o.append(row(TALK, same=False) + answer("How are <b>YOU</b>? ↘／How are <b>YOU</b> doing?（相手に聞き返すので you が高い）／…see a <b>MOV</b>ie tonight? ↘（Yes–No 疑問文だが下がる）／…on T<b>V</b> tonight. ↘"))
    o.append('<p class="sub">アメリカ英語の会話の録音を、句ごとに切り出しました。</p></div>')
    o.append('<div class="point"><b>ポイント</b>句に分ける → 核を決める → 核からの動きを聞く、の順に。</div>')
    o.append('<p class="notes">授業スライドの文（What\'s the time?・That\'s OK. など、深澤 2015 の音声）は、著作権の都合で授業中だけ再生します。'
             'このページは、公開ライセンスの録音で同じ型を練習します。上がる・下がるの答えは、録音の F0（声の高さ）を測って決めました。</p></section>')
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
    # 1) 終わりは上がるか下がるか：すべて同じ話者（Sapaa）。最後の動きが 5 半音以上のものだけ
    UD = ["上がる ↗", "下がる ↘"]
    for k, w, up in (("ll_is_this_seat_taken_sp", "is this seat taken", 1), ("ll_how_many_languages_do_you_speak_sp", "how many languages do you speak", 0), ("ll_what_time_is_it_sp", "what time is it", 1),
                     ("ll_please_speak_more_slowly_sp", "please speak more slowly", 0), ("ll_how_do_you_mean_sp", "how do you mean", 0), ("ll_are_you_religious_sp", "are you religious", 1),
                     ("ll_I_m_afraid_not_sp", "I'm afraid not", 0), ("ll_what_day_is_today_sp", "what day is today", 1), ("ll_what_do_you_mean_sp", "what do you mean", 0), ("ll_I_beg_your_pardon_sp", "I beg your pardon", 1)):
        assert who(k) == "Sapaa", (k, who(k))
        p = [float(x) for x in MEASURED[k]["path"].split("→")]
        assert (st(p[-2], p[-1]) >= 5) if up else (st(p[-2], p[-1]) <= -5), (k, p)
        its.append(pick(k, "句末の動き", "上昇 / 下降", w, "終わりは上がる？ 下がる？", UD, UD[1 - up]))
    # 2) 向きが変わる音調の形：すべて同じ話者（Sapaa）。両方の動きが 5 半音以上（測定表の shape と一致）
    SH = ["上がって 下がる", "下がって 上がる"]
    for k, w, ans in (("ll_oh_my_God_sp", "oh my God", 0), ("ll_do_you_have_a_menu_in_English_sp", "do you have a menu in English", 1), ("ll_would_you_like_to_go_out_with_me_sp", "would you like to go out with me", 1), ("ll_I_know_sp", "I know", 0)):
        assert who(k) == "Sapaa" and MEASURED[k]["shape"] == ("上昇下降", "下降上昇")[ans], (k, MEASURED[k]["shape"])
        p = [float(x) for x in MEASURED[k]["path"].split("→")]
        assert all(abs(st(a, b)) >= 5 for a, b in zip(p[-3:], p[-2:])), (k, p)
        its.append(pick(k, "動きの形", "上昇下降 / 下降上昇", w, "最後の大きな動きは、どっちの形？", SH, SH[ans]))
    # 3) 声がいちばん高くなって大きく下がる語：1録音の中で決まる（F0 の最高点がその語の中にあり、そこから 6 半音以上下がる）
    for k, w, opts, ans in (("us_fa4", "how are you doing", ("how", "you", "doing"), "you"), ("us_What_are_your_favorite_board_games", "what are your favorite board games", ("what", "board", "games"), "board"),
                            ("us_fa6", "would you like to go see a movie tonight", ("like", "movie", "tonight"), "movie"), ("ll_what_are_you_looking_at", "what are you looking at", ("what", "looking", "at"), "looking"),
                            ("us_fa8", "I'm going to watch a documentary on TV tonight", ("watch", "TV", "tonight"), "TV")):
        assert ans.lower() in MEASURED[k]["nucleus"].lower(), (k, MEASURED[k]["nucleus"])
        its.append(pick(k, "核の語", " / ".join(opts), w, "声がいちばん高くなり、そこから大きく下がる語は？", opts, ans))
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
                     '<a href="#end">句末</a><a href="#hello">Hello</a><a href="#turn">向き</a><a href="#q">疑問文</a><a href="#list">並べる</a><a href="#nuc">核</a><a href="#talk">会話</a>')
            .replace("{body}", b).replace("{credits}", credits()).replace("{n}", str(len(USED))).replace("{css}", CSS + EXTRA_CSS).replace("{js}", JS))
    link = '<a href="speak.html">話して練習</a>'   # この回には発音練習のページが無いので、共通の枠のリンクを外す
    assert link in page
    page = page.replace(link, '<a href="test.html">テスト</a>')
    assert "speak.html" not in page and "第11回" in page and "#hello" in page and "fk_" not in page
    open(os.path.join(d, "index.html"), "w").write(page)
    intro = "流れた文を聞いて、終わりが上がるか下がるか、動きの形、声が大きく動く語を選びます。"
    t = test_page.render(its, TEST_ID, "第11回", "イントネーションの聞き取りテスト", intro)
    assert "fk_" not in t
    open(os.path.join(d, "test.html"), "w").write(t)
    print("lecture11:", len(USED), "files,", len(its), "test items")
