"""第10回（弱化と脱落）の「聞いて練習」ページと聞き取りテストを作る。build_web.py の main() から呼ぶ。

音声は ../lecture10/audio の公開ライセンス録音だけ（us_＝Wikimedia Commons の米音、ll_＝Lingua Libre）。
深澤（2015）の語・句・文（fk_）は公開しない。Commons・Lingua Libre には教科書の句（next day・can't come・Tell him. など）の録音がほとんど無いので、
同じ型の語・句で組んだ：弱母音が短くなる語、語頭の弱い母音、語ごとに決まった縮約（音節の脱落）、/t/・/d/ の脱落が起こりうる句、
機能語の /h/、否定の短縮形（同じ話者の肯定・否定の対）、語彙化した縮約（第10章 1.1〜1.5・2.1〜2.6・3.1〜3.12 に対応）。
出典情報は ../lecture10/_commons/selected.json（tools/fetch_sel.py が Commons の API から取った作者・ライセンス）。
テストの同じ問い（pick）は、それぞれ同じ話者の録音で組み、assert で確かめる。CC BY 4.0 の録音（Vealhurl の mind the gap）は使わない。
録音の中で弱化・脱落が実際に起きているかは耳と声紋で確かめていない（1語ずつの辞書読みでは、むしろ完全な形に近いことが多い）。
そこでテストは「録音でどう聞こえたか」ではなく、流れた語・句がどれかと、語の形（辞書の音節数・落ちうる子音）で答えが決まる問いだけにした。
"""
import html, json, os, re, shutil, subprocess

import test_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
L10 = os.path.join(ROOT, "lecture10")
SEL = json.load(open(os.path.join(L10, "_commons", "selected.json")))
TEST_ID = "l10-elision"
LIC_URL = {"CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.ja", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.ja",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.ja", "Public domain": ""}


def path(k):
    return os.path.join(L10, "audio", k + ".mp3")


def who(k):
    a = SEL[k]["artist"]
    a = re.sub(r"No machine-readable author provided\.\s*(\S+) assumed.*", r"\1", a, flags=re.S)
    m = re.match(r"Speaker:\s*(\S.*)", a)
    n = (m.group(1).split("Recorder")[0].split("\n")[0] if m else a.split("\n")[0]).strip()
    return re.sub(r"^recorded by\s+", "", n) or "（記載なし）"


def source(k):
    return SEL[k]["title"][len("File:"):], SEL[k]["lic"], who(k)


def phrase(k):
    """出典表に出す句（Commons のファイル名から）"""
    t = SEL[k]["title"]
    m = re.match(r"File:LL-Q1860 \(eng\)-.+?-(.+)\.wav$", t) or re.match(r"File:En-(?:us|au)-(.+)\.\w+$", t)
    return m.group(1) if m else k.split("_", 1)[1].replace("_", " ")


speaker = who
USED = []


def use(k):
    assert os.path.exists(path(k)), k
    assert k.startswith(("us_", "ll_")) and not k.startswith(("fk_", "ga_", "rp_")), k   # 公開不可の音声を載せない
    assert SEL[k]["lic"] in LIC_URL, (k, SEL[k]["lic"])   # CC0・CC BY-SA・PD だけ（CC BY 4.0 は載せない）
    if k not in USED:
        USED.append(k)


def btn(k, en, ja):
    use(k)
    return f'<button class="w" data-a="audio/{k}.mp3"><span class="en">{html.escape(en)}</span><span class="ja">{html.escape(ja)}</span></button>'


def quiz(ka, kb, wa, wb):
    return (f'<button class="q" data-pair="audio/{ka}.mp3|audio/{kb}.mp3" data-words="{html.escape(wa)}|{html.escape(wb)}" '
            f'aria-label="{html.escape(wa)} か {html.escape(wb)} のどちらかが流れる">どっち？</button>')


def pair(ka, la, ja_a, kb, lb, ja_b):
    use(ka); use(kb)
    assert speaker(ka) == speaker(kb), (ka, kb)   # 対は同じ話者
    return f'<div class="pair">{btn(ka, la, ja_a)}{btn(kb, lb, ja_b)}{quiz(ka, kb, la, lb)}</div><p class="res" aria-live="polite"></p>'


def row(items):
    return '<div class="row">' + "".join(btn(k, en, ja) for k, en, ja in items) + "</div>"


# 1 弱母音が短くなる語（教科書 1.1・1.2・3.1・3.7）：Dvortygirl
WEAK = [("us_temperature", "temperature", "温度"), ("us_general", "general", "一般的な"), ("us_natural", "natural", "自然な"), ("us_national", "national", "国の"),
        ("us_fashionable", "fashionable", "流行の"), ("us_government", "government", "政府"), ("us_usually", "usually", "ふつうは"), ("us_easily", "easily", "簡単に"),
        ("us_liberal", "liberal", "自由な"), ("us_mineral", "mineral", "鉱物"), ("us_personal", "personal", "個人の")]
WEAK2 = [("us_history", "history", "歴史"), ("us_memory", "memory", "記憶"), ("us_library", "library", "図書館"), ("us_probably", "probably", "たぶん"),
         ("us_favorite", "favorite", "お気に入りの"), ("us_business", "business", "仕事"), ("us_vegetable", "vegetable", "野菜")]
# 2 語頭の弱い母音（教科書 2.2・3.6）：Dvortygirl
PRE = [("us_suppose", "suppose", "思う"), ("us_police", "police", "警察"), ("us_perhaps", "perhaps", "たぶん"), ("us_potato", "potato", "じゃがいも"),
       ("us_tonight", "tonight", "今夜"), ("us_tomorrow", "tomorrow", "明日"), ("us_believe", "believe", "信じる")]
# 3 語ごとに決まった縮約（教科書 2.6・3.10）：Dvortygirl
SYL = [("us_every", "every", "すべての"), ("us_family", "family", "家族"), ("us_chocolate", "chocolate", "チョコレート"), ("us_camera", "camera", "カメラ"),
       ("us_interest", "interest", "興味"), ("us_interesting", "interesting", "面白い"), ("us_comfortable", "comfortable", "快適な"),
       ("us_different", "different", "違う"), ("us_several", "several", "いくつかの")]
# 4 /t/・/d/ の脱落が起こりうる句（教科書 1.3・2.3・2.4・3.2・3.5・3.8）
TD_V = [("ll_just_now", "just now", "たった今"), ("ll_the_next_day", "the next day", "その翌日"), ("ll_next_to", "next to", "〜の隣に"),
        ("ll_best_friend", "best friend", "親友"), ("ll_first_floor", "first floor", "1階（英）"), ("ll_first_aid", "first aid", "応急手当"),
        ("ll_last_mile", "last mile", "最後の1マイル"), ("ll_music_stand", "music stand", "譜面台"), ("ll_old_wives__tale", "old wives' tale", "迷信"),
        ("ll_ladies_first", "ladies first", "女性が先に"), ("ll_you_can_t_teach_an_old_dog_new_tricks", "you can't teach an old dog new tricks", "老犬に芸は仕込めない")]
TD_F = [("ll_last_night_fnl", "last night", "昨夜"), ("ll_last_words_fnl", "last words", "最期の言葉"), ("ll_best_man_fnl", "best man", "新郎の付添人"),
        ("ll_old_boy_fnl", "old boy", "やあ君（呼びかけ）"), ("ll_old_maid_fnl", "old maid", "オールドミス（古い言い方）"), ("ll_old_chap_fnl", "old chap", "やあ君（英・古風）"),
        ("ll_how_old_are_you_fnl", "how old are you?", "何歳？"), ("ll_boy_next_door_fnl", "boy next door", "隣の男の子"),
        ("ll_old_man_yells_at_cloud_fnl", "old man yells at cloud", "老人が雲に怒鳴る（ネットの決まり文句）"), ("ll_mind_your_own_beeswax_fnl", "mind your own beeswax", "余計なお世話")]
TD_O = [("ll_next_door_ssq", "next door", "隣の家"), ("ll_best_man_nk", "best man", "新郎の付添人"), ("ll_last_year_nn", "last year", "去年")]
# 5 機能語の /h/（教科書 2.5）
H1 = [("us_he", "he", "彼は"), ("us_him", "him", "彼を"), ("us_his", "his", "彼の"), ("us_her", "her", "彼女を・の"), ("us_has", "has", "持っている・〜した"), ("us_had", "had", "持っていた・〜していた")]
H2 = [("ll_I_hardly_know_her_fnl", "I hardly know her.", "彼女のことはほとんど知らない"), ("ll_peace_be_upon_him", "peace be upon him", "彼に平安あれ")]
# 6 否定の短縮形（教科書 1.5・2.3・3.4）：同じ話者（Dvortygirl）の肯定・否定
NEG = [("us_would", "would", "〜だろう", "us_wouldn_t", "wouldn't", "〜ないだろう"), ("us_could", "could", "〜できた", "us_couldn_t", "couldn't", "〜できなかった"),
       ("us_can", "can", "できる", "us_can_t", "can't", "できない"), ("us_is", "is", "〜である", "us_isn_t", "isn't", "〜でない"),
       ("us_was", "was", "〜だった", "us_wasn_t", "wasn't", "〜でなかった"), ("us_have", "have", "〜した（完了）", "us_haven_t", "haven't", "〜していない")]
NEG2 = [("us_don_t", "don't", "〜しない"), ("us_doesn_t", "doesn't", "〜しない（3単現）"), ("us_didn_t", "didn't", "〜しなかった"), ("us_won_t", "won't", "〜しないだろう"),
        ("us_shouldn_t", "shouldn't", "〜すべきでない"), ("us_aren_t", "aren't", "〜でない")]
NEG3 = [("us_don_t_know", "don't know", "知らない"), ("us_I_don_t_know", "I don't know", "知らない"), ("ll_don_t_mind_if_I_do_sp", "don't mind if I do", "じゃあ遠慮なく")]
# 7 語彙化した縮約（教科書 2.4 の kinda）：Dvortygirl
LEX = [("us_and", "and", "そして（1語の形）"), ("us_kinda", "kinda", "kind of"), ("us_gonna", "gonna", "going to"), ("us_wanna", "wanna", "want to"), ("us_gimme", "gimme", "give me")]


def body():
    o = []
    o.append('<section id="weak"><h2><span class="no">1</span>弱い母音が短くなる語</h2>')
    o.append('<p class="lead">強勢のない母音は、短く、あいまいになり、条件によっては独立した音節として聞こえにくくなります。辞書で（　）に入っている母音は、'
             '省略されうる母音です。たとえば temperature /ˈtemp(ə)rətʃɚ/ は4音節にも3音節にもなります。つづりの母音字の数が、そのまま音節数になるわけではありません（教科書 1.1・1.2・3.1・3.7）。</p><div class="card">')
    o.append('<h3>-ral・-nal・-nable・-ment など</h3>' + row(WEAK))
    o.append('<h3 class="mt">ほかの語</h3>' + row(WEAK2))
    o.append('<p class="sub">どれも同じ話者（Dvortygirl さん、アメリカ英語）の1語ずつの辞書読みです。辞書読みは完全な形に近いことが多いので、'
             '「この話者は何音節で言ったか」を自分で数えてみましょう。</p></div>')
    o.append('<div class="point"><b>ポイント</b>短い形と完全な形は、どちらも辞書が認める形。会話の速さで、短い形が増える。</div></section>')

    o.append('<section id="pre"><h2><span class="no">2</span>語頭の弱い母音</h2>')
    o.append('<p class="lead">suppose・police・potato の最初の母音は、強勢がないので、とても短くなることがあります。police が please のように、'
             'suppose が [spoʊz] のように聞こえることもあります。ただし、いつも消えるわけではありません（教科書 2.2・3.6）。</p><div class="card">')
    o.append(row(PRE))
    o.append('<p class="sub">最初の子音の後に、母音がどれくらい聞こえるか、聞き比べましょう。</p></div>')
    o.append('<div class="point"><b>ポイント</b>強勢のある音節（-pose・-lice・-ta-）がはっきり聞こえれば、語は回復できる。</div></section>')

    o.append('<section id="syl"><h2><span class="no">3</span>語ごとに決まった縮約</h2>')
    o.append('<p class="lead">every・family・different などは、会話では音節が一つ少なく発音されることがよくあります。どこが落ちるかは語ごとに決まっていて、'
             'comfortable は2番目の for の母音が落ちて comf-ta-ble になります（教科書 2.6・3.10）。</p><div class="card">')
    o.append(row(SYL))
    o.append('<p class="sub">every 3→2、family 3→2、chocolate 3→2、camera 3→2、interest 3→2、interesting 4→3、comfortable 4→3、different 3→2、several 3→2。'
             '数字は辞書の完全な形→短い形の音節数です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>どの音節が落ちるかは、つづりからではなく、語ごとに覚える。</div></section>')

    o.append('<section id="td"><h2><span class="no">4</span>/t/・/d/ の脱落が起こりうる句</h2>')
    o.append('<p class="lead">子音にはさまれた /t/・/d/ は、破裂が弱くなったり、聞こえなくなったりすることがあります。just now の t、old man の d などです。'
             'ただし、閉鎖の長さや前の母音に手がかりが残ることも多く、話者や話す速さで変わります（教科書 1.3・2.3・2.4・3.2・3.5・3.8）。</p><div class="card">')
    o.append('<h3>話者A（Vealhurl さん、イギリス英語）</h3>' + row(TD_V))
    o.append('<h3 class="mt">話者B（Flame, not lame さん）</h3>' + row(TD_F))
    o.append('<h3 class="mt">ほかの話者</h3>' + row(TD_O))
    o.append('<p class="sub">next day・first day・most people など教科書の例は録音が無いので、同じ「子音＋/t, d/＋子音」の句で聞きます。'
             'best man は2人の話者で聞き比べられます。next door は Snowwsquire さん、best man の2つ目は Neshkatrapati さん、last year は Neøn さんの録音です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>「聞こえない」と「ない」は別。t・d がどう聞こえたか、自分で記録してみよう。</div></section>')

    o.append('<section id="h"><h2><span class="no">5</span>機能語の /h/</h2>')
    o.append('<p class="lead">he・him・his・her や助動詞の has・had は、文の途中で強勢がないと /h/ が落ちることがあります。Call him. が [kɔːlɪm] のように、'
             '前の子音とつながります。1語ずつの辞書読みでは /h/ は残ります（教科書 2.5）。</p><div class="card">')
    o.append('<h3>1語ずつ（辞書読み）</h3>' + row(H1))
    o.append('<h3 class="mt">文・句の中で</h3>' + row(H2))
    o.append('<p class="sub">Tell him.・Give her a call. など教科書の例は録音が無いので、know her・upon him で聞きます。'
             'I hardly know her は Flame, not lame さんの録音です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>/h/ が保持されやすいのは、引用形・対比の焦点・発話の頭。</div></section>')

    o.append('<section id="neg"><h2><span class="no">6</span>否定の手がかり</h2>')
    o.append('<p class="lead">wouldn\'t・can\'t の t は弱くなりやすい音ですが、否定は [n] の鼻音、母音の長さ、リズムでも伝わります。'
             '同じ話者の肯定と否定を聞き比べましょう。<b>どっち？</b> を押すと、どちらかが流れます（教科書 1.5・2.3・3.4）。</p><div class="card">')
    for v in NEG:
        o.append(pair(*v))
    o.append('<h3 class="mt">ほかの否定の短縮形</h3>' + row(NEG2))
    o.append('<h3 class="mt">句の中で</h3>' + row(NEG3))
    o.append('<p class="sub">肯定・否定の対と「ほかの否定」は Dvortygirl さん、don\'t know・I don\'t know は Steve Shives さん、don\'t mind if I do は Sapaa さんの録音です。'
             'can\'t come・won\'t let・shan\'t は録音がありません。</p></div>')
    o.append('<div class="point"><b>ポイント</b>t が聞こえなくても、否定は伝わる。伝わらなくなるほど弱めない。</div></section>')

    o.append('<section id="lex"><h2><span class="no">7</span>語彙化した縮約</h2>')
    o.append('<p class="lead">kinda（kind of）・gonna（going to）・wanna（want to）・gimme（give me）は、よく使われるうちに縮まって、'
             'つづりにもなった形です。一般的な /t/・/d/ の脱落の規則の例としては使いません。and は1語で言うと完全な母音ですが、rock and roll のような句の中では [ən]・[n] になります（教科書 2.1・2.4）。</p><div class="card">')
    o.append(row(LEX))
    o.append('<p class="sub">どれも Dvortygirl さんの録音です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>決まった縮約形は「その語の形」として覚え、ほかの語に広げない。</div>')
    o.append('<p class="notes">授業スライドの語・句・文（Want a piece of chocolate cake?・kept back・Call him. など、深澤 2015 の音声）は、著作権の都合で授業中だけ再生します。'
             '公開ライセンスの録音には教科書の例そのものが少ないので、このページは同じ型の語・句で練習します。</p></section>')
    return "\n".join(o)


EXTRA_CSS = """
h3{margin:0 0 8px;font-size:17px}h3.mt{margin-top:14px}
.row{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:8px;margin-bottom:6px}
.row .w{min-height:58px;padding:6px 4px}.row .w .en{font-size:16px}.row .w .en::before{font-size:11px}
.row .w .ja{font-size:12px}
.pair .w .en{font-size:18px}.pair .w .ja{font-size:12px}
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
        rows.append(f'<tr><td>{html.escape(phrase(k))}</td><td><a href="{html.escape(page)}">{html.escape(name)}</a></td><td>{lic_html}</td></tr>')
    return "\n".join(rows)


def pick(k, sec, contrast, word, ask, opts, ans, opt_ja=None, who_=None):
    if who_:
        assert speaker(k) == who_, (k, speaker(k), who_)   # 同じ問いの録音は同じ話者
    assert ans in opts, (ans, opts)
    use(k)
    return {"kind": "pick", "sec": sec, "contrast": contrast, "word": word, "src": f"audio/{k}.mp3", "ask": ask,
            "opts": list(opts), "optJa": opt_ja or ["" for _ in opts], "ans": ans}


def test_items():
    its = []
    # 1) 肯定か否定か：同じ話者（Dvortygirl）の対から一方を流す
    for i, ans in ((0, 1), (1, 0), (2, 1), (3, 0), (4, 1)):
        ka, la, ja_a, kb, lb, ja_b = NEG[i]
        k = (ka, kb)[ans]
        its.append(pick(k, "肯定？否定？", f"{la} / {lb}", "？", "流れたのはどっち？", (la, lb), (la, lb)[ans], [ja_a, ja_b], "Dvortygirl"))
    # 2) 辞書の音節数：完全な形→短い形（語の形で決まる）。同じ話者（Dvortygirl）
    N = ["3 → 2", "4 → 3"]
    for k, w, ans in (("us_chocolate", "chocolate", 0), ("us_comfortable", "comfortable", 1), ("us_several", "several", 0),
                      ("us_interesting", "interesting", 1), ("us_camera", "camera", 0), ("us_temperature", "temperature", 1)):
        its.append(pick(k, "音節数", "辞書の完全な形→短い形", w, "辞書の音節数は、完全な形 → 短い形で？", N, N[ans], ["every 型", "comfortable 型"], "Dvortygirl"))
    # 3) 落ちうる子音：句の形で決まる。同じ話者（Flame, not lame）
    C = ["/t/", "/d/", "/h/"]
    for k, w, ans in (("ll_last_night_fnl", "last night", 0), ("ll_old_boy_fnl", "old boy", 1), ("ll_I_hardly_know_her_fnl", "I hardly know her", 2),
                      ("ll_best_man_fnl", "best man", 0), ("ll_old_maid_fnl", "old maid", 1), ("ll_last_words_fnl", "last words", 0)):
        its.append(pick(k, "落ちうる子音", "/t/・/d/・/h/", w, "この句で、弱まったり落ちたりしうる子音は？", C, C[ans], ["just now 型", "old man 型", "Call him 型"], "Flame, not lame"))
    # 4) どの句？：同じ話者（Vealhurl）の3つから選ぶ
    for opts, ans in ((("just now", "next to", "first aid"), 0), (("best friend", "first floor", "last mile"), 2),
                      (("the next day", "ladies first", "music stand"), 0)):
        ks = ["ll_" + o.replace(" ", "_") for o in opts]
        assert all(speaker(k) == "Vealhurl" for k in ks), ks
        its.append(pick(ks[ans], "どの句？", " / ".join(opts), "？", "どれが流れた？", opts, opts[ans], None, "Vealhurl"))
    return its


def build(PAGE, CSS, JS):
    USED.clear()
    b = body()
    its = test_items()
    d = os.path.join(WEB, "lecture10")
    ad = os.path.join(d, "audio")
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    os.makedirs(ad)
    for k in USED:
        assert k.startswith(("us_", "ll_")) and not k.startswith(("fk_", "ga_", "rp_")), k
        assert SEL[k]["lic"] in LIC_URL, (k, SEL[k]["lic"])
        # ID3 タグなどのメタデータを消してコピー（音声データはそのまま）
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", path(k), "-map_metadata", "-1", "-c:a", "copy", "-write_xing", "0", os.path.join(ad, k + ".mp3")], check=True)
    page = (PAGE.replace("英語音声学　第3回", "英語音声学　第10回").replace("子音を聞いて練習", "弱化と脱落を聞いて練習")
            .replace('<a href="#s31">3.1 語対</a><a href="#s32">3.2 文脈</a>',
                     '<a href="#weak">弱い母音</a><a href="#pre">語頭</a><a href="#syl">縮約</a><a href="#td">/t/・/d/</a><a href="#h">/h/</a><a href="#neg">否定</a><a href="#lex">語彙化</a>')
            .replace("{body}", b).replace("{credits}", credits()).replace("{n}", str(len(USED))).replace("{css}", CSS + EXTRA_CSS).replace("{js}", JS))
    assert "第10回" in page and "#weak" in page and "fk_" not in page
    open(os.path.join(d, "index.html"), "w").write(page)
    intro = "流れた語・句を聞いて、肯定か否定か、辞書の音節数、落ちうる子音、どの句かを選びます。"
    t = test_page.render(its, TEST_ID, "第10回", "弱化と脱落の聞き取りテスト", intro)
    assert "fk_" not in t
    open(os.path.join(d, "test.html"), "w").write(t)
    print("lecture10:", len(USED), "files,", len(its), "test items")
