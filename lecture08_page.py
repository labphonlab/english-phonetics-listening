"""第8回（連結：音のつながり）の「聞いて練習」ページと聞き取りテストを作る。build_web.py の main() から呼ぶ。

音声は ../lecture08/audio の公開ライセンス録音だけ（us_＝Wikimedia Commons の米音、au_＝豪音〔Commander Keane〕、ll_＝Lingua Libre）。
深澤（2015）の文（fk_）は公開しない。Commons・Lingua Libre には教科書の例文の録音がほとんど無いので、このページは
「子音→母音の句（Steve Shives、CC0）」「r を発音しない話者 Vealhurl の r 連結」「母音→母音のわたり」「子音→子音」「境界のあいまいさ」で組んだ
（第8章 2.1〜2.8・3.7〜3.11 に対応）。出典情報は ../lecture08/_commons/selected.json（tools/fetch_sel.py が Commons の API から取った作者・ライセンス）。
テストの対（pair）と同じ問いの選択（pick）は、それぞれ同じ話者の録音で組み、assert で確かめる。CC BY 4.0 の録音は使わない。
Vealhurl の r の有無は声紋の第3フォルマントで確かめた（far away・four o'clock・four of a kind・tearaway は下がる、far left・four thousand・car wash は下がらない）。
"""
import html, json, os, re, shutil, subprocess

import test_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
L8 = os.path.join(ROOT, "lecture08")
SEL = json.load(open(os.path.join(L8, "_commons", "selected.json")))
TEST_ID = "l08-link"
LIC_URL = {"CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.ja", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.ja",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.ja", "Public domain": ""}


def path(k):
    return os.path.join(L8, "audio", k + ".mp3")


def who(k):
    a = SEL[k]["artist"]
    a = re.sub(r"No machine-readable author provided\.\s*(\S+) assumed.*", r"\1", a, flags=re.S)
    m = re.match(r"Speaker:\s*(\S.*)", a)
    return (m.group(1).split("Recorder")[0].split("\n")[0] if m else a.split("\n")[0]).strip() or "（記載なし）"


def source(k):
    return SEL[k]["title"][len("File:"):], SEL[k]["lic"], who(k)


def phrase(k):
    """出典表に出す句（Commons のファイル名から）"""
    t = SEL[k]["title"]
    m = re.match(r"File:LL-Q1860 \(eng\)-.+?-(.+)\.wav$", t) or re.match(r"File:En-(?:us|au)-(.+)\.\w+$", t)
    return m.group(1)


def speaker(k):
    return who(k)


USED = []


def use(k):
    assert os.path.exists(path(k)), k
    assert k.startswith(("us_", "ll_", "au_")) and not k.startswith(("fk_", "ga_", "rp_")), k   # 公開不可の音声を載せない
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
    return f'<div class="pair">{btn(ka, la, ja_a)}{btn(kb, lb, ja_b)}{quiz(ka, kb, la, lb)}</div><p class="res" aria-live="polite"></p>'


def row(items):
    return '<div class="row">' + "".join(btn(k, en, ja) for k, en, ja in items) + "</div>"


# 子音→母音（Steve Shives、CC0、米。同じ話者）
CV_SS = [("us_take_a_look", "take‿a look", "見てみる"), ("us_is_it", "is‿it", "それは〜？"), ("us_that_is_it", "that‿is‿it", "それだけ"), ("us_what_it_is", "what‿it‿is", "それが何か"),
         ("us_after_all", "after‿all", "結局"), ("us_at_all", "at‿all", "まったく"), ("us_in_a_way", "in‿a way", "ある意味で"), ("us_in_other_words", "in‿other words", "言いかえると"),
         ("us_in_order_to", "in‿order to", "〜するために"), ("us_thank_you_all", "thank you‿all", "皆さんありがとう"), ("us_as_well_as", "as well‿as", "〜と同様に"), ("us_let_us", "let‿us", "〜しよう"),
         ("us_on_the_other_hand", "on the‿other hand", "一方で"), ("us_in_earnest", "in‿earnest", "本気で"), ("us_in_general", "in general", "一般に"), ("us_take_effect", "take‿effect", "効力を生じる"),
         ("us_pinch_of_salt", "pinch‿of salt", "ひとつまみの塩"), ("us_chief_of_staff", "chief‿of staff", "参謀長"), ("us_quality_of_life", "quality‿of life", "生活の質")]
# 子音→母音（Vealhurl、Lingua Libre、CC BY-SA 4.0。同じ話者）
CV_VH = [("ll_give_up", "give‿up", "あきらめる"), ("ll_look_at", "look‿at", "〜を見る"), ("ll_get_on", "get‿on", "乗る"), ("ll_put_on_weight", "put‿on weight", "太る"),
         ("ll_top_up", "top‿up", "つぎ足す"), ("ll_run_away", "run‿away", "逃げる"), ("ll_take_over", "take‿over", "引き継ぐ"), ("ll_take_after", "take‿after", "〜に似る"), ("ll_come_in", "come‿in", "入る")]
CV_ETC = [("us_an_apple_a_cat", "an‿apple, a cat", "りんご・ねこ"), ("us_keep_in_mind", "keep‿in mind", "心に留める"), ("us_just_in_case", "just‿in case", "念のため"),
          ("us_knock_on_wood", "knock‿on wood", "くわばら"), ("ll_check_out_gk", "check‿out", "調べる"), ("ll_pick_up_fnl", "pick‿up", "拾う"),
          ("au_not_at_all", "not‿at‿all", "どういたしまして（豪）"), ("au_fill_in", "fill‿in", "記入する（豪）"), ("au_turn_off", "turn‿off", "消す（豪）")]
# r 連結（Vealhurl：r を発音しない話者）。子音の前（r なし）と母音の前（r あり）
R_PAIRS = [("ll_far_left", "far left", "r なし・極左", "ll_far_away", "far away", "r あり・遠くへ"),
           ("ll_four_thousand", "four thousand", "r なし・4000", "ll_four_o_clock", "four o'clock", "r あり・4時")]
R_MORE = [("ll_four_of_a_kind", "four‿(r)of a kind", "フォーカード"), ("ll_tearaway", "tear‿(r)away", "向こう見ず"),
          ("ll_car_wash", "car wash", "洗車（r なし）"), ("au_over_the_hills_and_far_away", "… far away", "豪の話者")]
R_GA = [("us_there_is", "there is", "米：r をいつも発音")]
R_INTR = [("ll_I_came_I_saw_I_conquered", "I came, I saw, I conquered", "saw I の間は？"), ("ll_law_enforcement", "law enforcement", "law en- の間は？"), ("ll_law_report", "law report", "比べる")]
# 母音→母音のわたり
VJ = [("ll_see_off", "see‿(j)off", "見送る"), ("ll_play_off", "play‿(j)off", "プレーオフ"), ("ll_in_the_end", "in the‿(j)end", "結局")]
VW = [("ll_go_in", "go‿(w)in", "中に入る"), ("au_go_out", "go‿(w)out", "出かける（豪）"), ("ll_go_away_fnl", "go‿(w)away", "立ち去る"), ("ll_no_idea", "no‿(w)idea", "わからない")]
# 子音→子音
CC = [("us_come_back", "come back", "戻る"), ("us_out_loud", "out loud", "声に出して"), ("us_in_time", "in time", "間に合って"), ("us_take_part", "take part", "参加する"),
      ("ll_take_care", "take care", "気をつけて"), ("us_good_morning", "good morning", "おはよう")]
# 境界のあいまいさ・複合例
AMB = [("us_ice_cream", "ice cream", "米（I scream は録音なし）"), ("ll_ice_cream", "ice cream", "英"), ("ll_nitrate_wc", "nitrate", "（night rate は録音なし）"), ("ll_nitrate", "nitrate", "英")]
MIX = [("ll_what_time_is_it_sp", "what‿time‿is‿it", "何時？"), ("au_take_it_easy", "take‿it‿easy", "気楽に（豪）"), ("us_all_right1", "all right", "大丈夫"),
       ("au_come_in_handy", "come‿in handy", "役に立つ（豪）"), ("ll_quarter_of_an_hour", "quarter of‿an‿hour", "15分")]


def body():
    o = []
    o.append('<section id="cv"><h2><span class="no">1</span>子音から母音へ</h2>')
    o.append('<p class="lead">語末の子音を、次の語の母音へそのままつなぎます。‿ の所で止まりません。'
             'カタカナで「テイク・ア・ルック」と区切らず、子音の開放・摩擦・接触の解除がそのまま次の母音の始まりになるのを聞きます（教科書 2.2・3.1）。</p><div class="card">')
    o.append('<h3>同じ話者（米）</h3>' + row(CV_SS))
    o.append('<h3 class="mt">同じ話者（英、Vealhurl）</h3>' + row(CV_VH))
    o.append('<h3 class="mt">いろいろな話者</h3>' + row(CV_ETC))
    o.append('<p class="sub">「米」は Steve Shives さん（CC0）、「英」は Lingua Libre の Vealhurl さん（r を発音しない話者）。pick it up・turn it off は録音が無いので pick up・turn off で聞きます。</p></div>')
    o.append('<div class="point"><b>ポイント</b>つづりの空白＝無音ではない。子音を次の母音へ渡す。</div></section>')

    o.append('<section id="r"><h2><span class="no">2</span>r と母音（r 連結）</h2>')
    o.append('<p class="lead">r を発音しない話者（non-rhotic）は、far・four の r を、<b>次の語が母音で始まるときだけ</b>発音します（linking r）。'
             '同じ話者の「子音の前」と「母音の前」を <b>どっち？</b> で聞き分けましょう（教科書 2.3・3.2・3.5）。</p><div class="card">')
    for v in R_PAIRS:
        o.append(pair(*v))
    o.append('<h3 class="mt">ほかの r 連結</h3>' + row(R_MORE))
    o.append('<h3 class="mt">r を発音する話者（米）</h3>' + row(R_GA))
    o.append('<h3 class="mt">侵入 r？ 聞いて確かめよう</h3>' + row(R_INTR))
    o.append('<p class="sub">綴りに r が無いのに r が入るのが侵入 r（the idea is など）。話者・文体で出たり出なかったりします。聞こえたかどうかを自分で記録してください。</p></div>')
    o.append('<div class="point"><b>ポイント</b>GA を目標にするなら /r/ をいつも保つ。GB 型なら母音の前だけ r。途中で混ぜない。</div></section>')

    o.append('<section id="vv"><h2><span class="no">3</span>母音から母音へ（わたり）</h2>')
    o.append('<p class="lead">母音で終わる語の後に母音で始まる語が来ると、間に [j]・[w] に近いわたりが聞こえることがあります。'
             '独立した子音を足すのではなく、舌と唇が次の母音へ動く途中です（教科書 2.5・3.3・3.9）。</p><div class="card">')
    o.append('<h3>[j] に近い：/iː, eɪ/ などの後</h3>' + row(VJ))
    o.append('<h3 class="mt">[w] に近い：/uː, oʊ/ などの後</h3>' + row(VW))
    o.append('<p class="sub">go away は Lingua Libre の Flame, not lame さん（CC0）。</p></div>')
    o.append('<div class="point"><b>ポイント</b>母音の間で休まない。わたりを強い子音として誇張しない。</div></section>')

    o.append('<section id="cc"><h2><span class="no">4</span>子音から子音へ・境界のあいまいさ</h2><div class="card">')
    o.append('<h3>子音から子音へ</h3>' + row(CC)
             + '<p class="sub">good morning の d から m へ、take care の k から k へ（1回の長い閉鎖）、休止なく移ります。</p>')
    o.append('<h3 class="mt">境界のあいまいさ</h3>' + row(AMB)
             + '<p class="sub">[aɪskriːm] は ice cream？ I scream？ 音だけで決まらないときは、文脈・強勢・長さが手がかりになります（教科書 2.8・3.10）。</p>')
    o.append('<h3 class="mt">いくつもの連結が重なる</h3>' + row(MIX) + '</div>')
    o.append('<div class="point"><b>ポイント</b>連結しても語の境界は消えない。聞き手が語を取り出せる手がかりを残す。</div>')
    o.append('<p class="notes">授業スライドの文の例（Will you top it up?・The boss is out・He went far away など、深澤 2015 の音声）は、著作権の都合で授業中だけ再生します。'
             '公開ライセンスの文の録音がほとんど無いので、このページは句で練習します。</p></section>')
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


def test_items():
    its = []
    # 1) r の有無：同じ話者（Vealhurl）の対
    for ka, la, ja, kb, lb, jb in R_PAIRS:
        assert speaker(ka) == speaker(kb) == "Vealhurl", (ka, kb)
        use(ka); use(kb)
        its.append({"kind": "pair", "sec": "r 連結", "contrast": f"{la}–{lb}", "a": la, "b": lb, "aSrc": f"audio/{ka}.mp3", "bSrc": f"audio/{kb}.mp3",
                    "aJa": "r なし", "bJa": "r あり"})
    for k, ans in (("ll_four_of_a_kind", "r あり"), ("ll_car_wash", "r なし"), ("ll_tearaway", "r あり")):
        assert speaker(k) == "Vealhurl", k
        use(k)
        its.append({"kind": "pick", "sec": "r 連結", "contrast": "r の有無", "word": "？", "src": f"audio/{k}.mp3", "ask": "語と語の間に r が聞こえる？",
                    "opts": ["r あり", "r なし"], "optJa": ["", ""], "ans": ans})
    # 2) つながりの種類：同じ話者（Vealhurl）
    TYPES = ["子音→母音", "母音→母音", "子音→子音"]
    for k, w, ans in (("ll_give_up", "give up", 0), ("ll_go_in", "go in", 1), ("ll_take_care", "take care", 2), ("ll_look_at", "look at", 0),
                      ("ll_see_off", "see off", 1), ("ll_run_away", "run away", 0), ("ll_play_off", "play-off", 1)):
        assert speaker(k) == "Vealhurl", k
        use(k)
        its.append({"kind": "pick", "sec": "つながりの種類", "contrast": "連結の種類", "word": w, "src": f"audio/{k}.mp3", "ask": "どのつながり？",
                    "opts": TYPES, "optJa": ["give‿up 型", "go‿(w)in 型", "take care 型"], "ans": TYPES[ans]})
    # 3) つながった句の聞き取り：同じ話者（Steve Shives）の3つから選ぶ
    for opts, ans in ((("in a way", "in order to", "in other words"), 1), (("is it", "that is it", "what it is"), 2), (("after all", "at all", "thank you all"), 0),
                      (("take a look", "take effect", "take part"), 1), (("pinch of salt", "chief of staff", "quality of life"), 1), (("let us", "as well as", "on the other hand"), 2)):
        ks = ["us_" + o.replace(" ", "_") for o in opts]
        assert all(speaker(k) == "Steve Shives" for k in ks), ks
        use(ks[ans])
        its.append({"kind": "pick", "sec": "つながった句", "contrast": " / ".join(opts), "word": "？", "src": f"audio/{ks[ans]}.mp3", "ask": "どれが流れた？",
                    "opts": list(opts), "optJa": ["" for _ in opts], "ans": opts[ans]})
    return its


def build(PAGE, CSS, JS):
    USED.clear()
    b = body()
    its = test_items()
    d = os.path.join(WEB, "lecture08")
    ad = os.path.join(d, "audio")
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    os.makedirs(ad)
    for k in USED:
        assert k.startswith(("us_", "ll_", "au_")) and not k.startswith(("fk_", "ga_", "rp_")), k
        # ID3 タグなどのメタデータを消してコピー（音声データはそのまま）
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", path(k), "-map_metadata", "-1", "-c:a", "copy", "-write_xing", "0", os.path.join(ad, k + ".mp3")], check=True)
    page = (PAGE.replace("英語音声学　第3回", "英語音声学　第8回").replace("子音を聞いて練習", "連結（音のつながり）を聞いて練習")
            .replace('<a href="#s31">3.1 語対</a><a href="#s32">3.2 文脈</a>', '<a href="#cv">子音→母音</a><a href="#r">r 連結</a><a href="#vv">わたり</a><a href="#cc">子音→子音</a>')
            .replace("{body}", b).replace("{credits}", credits()).replace("{n}", str(len(USED))).replace("{css}", CSS + EXTRA_CSS).replace("{js}", JS))
    assert "第8回" in page and "#cv" in page and "fk_" not in page
    open(os.path.join(d, "index.html"), "w").write(page)
    intro = "流れた句を聞いて、r が聞こえるか、どのつながり方か、どの句かを選びます。"
    t = test_page.render(its, TEST_ID, "第8回", "連結（音のつながり）の聞き取りテスト", intro)
    assert "fk_" not in t
    open(os.path.join(d, "test.html"), "w").write(t)
    print("lecture08:", len(USED), "files,", len(its), "test items")
