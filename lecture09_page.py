"""第9回（協調調音と同化）の「聞いて練習」ページと聞き取りテストを作る。build_web.py の main() から呼ぶ。

音声は ../lecture09/audio の公開ライセンス録音だけ（us_＝Wikimedia Commons の米音、ll_＝Lingua Libre）。
深澤（2015）の文（fk_）は公開しない。Commons・Lingua Libre には教科書の例文（ten boys・that picture・top coat など）の録音が無いので、
同じ型の句・語で組んだ：調音位置の同化（in principle・in case・had better・green belt など）、/j/ との融合（not yet・last year・gotcha など）、
鼻音化（mad–man など）、鼻音開放・側面開放（sudden・little など）、閉鎖から次の子音へ（hot dog・deck chair など）、-s・-ed の異形態
（第9章 2.1〜2.10・3.1〜3.10 に対応）。出典情報は ../lecture09/_commons/selected.json（tools/fetch_sel.py が Commons の API から取った作者・ライセンス）。
テストの同じ問い（pick）は、それぞれ同じ話者の録音で組み、assert で確かめる。CC BY 4.0 の録音は使わない。
録音の中で同化・融合が実際に起きているかは耳と声紋で確かめていない（話速・話者で起きないこともある）。
そこでテストは「録音でどう聞こえたか」ではなく、語の形と環境で答えが決まる問い（-s・-ed の形、開放の向き、句の型、どの句か）だけにした。
"""
import html, json, os, re, shutil, subprocess

import test_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
L9 = os.path.join(ROOT, "lecture09")
SEL = json.load(open(os.path.join(L9, "_commons", "selected.json")))
TEST_ID = "l09-assim"
LIC_URL = {"CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.ja", "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.ja",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.ja", "Public domain": ""}


def path(k):
    return os.path.join(L9, "audio", k + ".mp3")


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


# 1 調音位置の同化（教科書 2.2・2.3・3.8）
NM = [("us_in_principle", "in principle", "原則として"), ("us_in_practice", "in practice", "実際には"), ("us_in_person", "in person", "本人が直接"),
      ("us_Ten_Commandments", "Ten Commandments", "十戒"), ("us_income", "income", "収入"), ("ll_inbox", "inbox", "受信箱（英）"), ("us_green_belt", "green belt", "緑地帯")]
NK = [("ll_in_case", "in case", "念のため（英）"), ("us_on_guard", "on guard", "警戒して"), ("ll_ten_thousand", "ten thousand", "1万（英・歯の /θ/ の前）")]
DB = [("ll_had_better", "had better", "〜したほうがよい（英）"), ("us_good_morning", "good morning", "おはよう"), ("ll_every_good_boy_deserves_fudge_fnl", "every good boy deserves fudge", "楽譜の線の覚え歌"),
      ("us_one_hundred_percent", "one hundred percent", "100パーセント")]
TB = [("us_at_most", "at most", "せいぜい"), ("us_post_mortem", "post mortem", "検死"), ("ll_nutmeg", "nutmeg", "ナツメグ（英）")]
# 2 /j/ との融合（教科書 2.4・3.1・3.2・3.5）
TJ = [("ll_not_yet", "not yet", "まだ（英）"), ("ll_last_year_nn", "last year", "去年"), ("us_gotcha", "gotcha", "わかった"), ("ll_whatcha", "whatcha", "何を〜（英）"),
      ("ll_and_don_t_you_forget_it_sp", "and don't you forget it", "忘れないでね")]
DJ = [("ll_would_you_like_to_go_out_with_me_sp", "would you like to go out with me?", "デートしない？"),
      ("ll_if_someone_told_you_to_jump_off_a_bridge_would_you_do_it_fnl", "if someone told you to jump off a bridge, would you do it?", "told you・would you"),
      ("ll_pleased_to_meet_you_sp", "pleased to meet you", "はじめまして")]
SJ = [("ll_God_bless_you", "God bless you", "お大事に（英）"), ("us_What_is_your_favorite_book", "What is your favorite book?", "好きな本は？"),
      ("us_Who_is_your_favorite_actor", "Who is your favorite actor?", "好きな俳優は？"), ("us_what_s_your_poison", "what's your poison?", "何を飲む？")]
# 3 鼻音化（教科書 2.5）：同じ話者（Dvortygirl）の対
NAS = [("us_mad", "mad", "怒った", "us_man", "man", "男性"), ("us_cab", "cab", "タクシー", "us_can", "can", "缶・できる"),
       ("us_bead", "bead", "ビーズ", "us_bean", "bean", "豆")]
# 4 鼻音開放・側面開放（教科書 2.8・2.9・3.3・3.9）
NREL = [("us_sudden", "sudden", "突然の"), ("us_hidden", "hidden", "隠れた"), ("us_midnight", "midnight", "真夜中"), ("us_garden", "garden", "庭"),
        ("us_wooden", "wooden", "木製の"), ("us_button", "button", "ボタン"), ("us_cotton", "cotton", "綿"), ("us_kitten", "kitten", "子猫"), ("us_submit", "submit", "提出する")]
LREL = [("us_little", "little", "小さい"), ("us_bottle", "bottle", "びん"), ("us_candle", "candle", "ろうそく"), ("us_handle", "handle", "取っ手"),
        ("us_deadly", "deadly", "致命的な"), ("us_needless", "needless", "不要な"), ("us_sadly", "sadly", "悲しげに"), ("us_endless", "endless", "果てしない"),
        ("ll_at_length", "at length", "詳しく・ついに（英）"), ("ll_bad_luck", "bad luck", "不運（英）"), ("ll_padlock", "padlock", "南京錠（英）"), ("ll_madly", "madly", "狂ったように（英）")]
LCMP = [("us_apple", "apple", "唇の閉鎖から /l/"), ("us_table", "table", "唇の閉鎖から /l/"), ("ll_apple", "apple", "英")]
# 5 閉鎖から次の子音へ・語末（教科書 2.7・2.10・3.4・3.10）
STOP = [("ll_hot_dog_wc", "hot dog", "ホットドッグ"), ("ll_hot_dog_fnl", "hot dog", "別の話者"), ("us_big_time", "big time", "大いに"), ("us_big_tent", "big tent", "大きなテント・幅広い支持"),
        ("us_Big_Bang", "Big Bang", "ビッグバン"), ("ll_handcuffs", "handcuffs", "手錠（英）")]
AFFR = [("us_picture", "picture", "絵・写真"), ("us_capture", "capture", "捕らえる"), ("ll_deck_chair", "deck chair", "デッキチェア（英）"),
        ("ll_traffic_jam", "traffic jam", "交通渋滞（英）"), ("ll_hardship", "hardship", "苦難（英）"), ("us_outside", "outside", "外側"),
        ("ll_actress", "actress", "女優（英）")]
FINAL = [("us_stop", "stop", "止まる"), ("us_can_t", "can't", "できない"), ("us_point", "point", "要点"), ("us_good_night", "good night", "おやすみ")]
# 6 -s・-ed の異形態（教科書 2.6）：同じ話者（Dvortygirl）
S_FORMS = {"/s/": [("us_ducks", "ducks"), ("us_lips", "lips"), ("us_streets", "streets"), ("us_takes", "takes"), ("us_walks", "walks")],
           "/z/": [("us_dogs", "dogs"), ("us_beds", "beds"), ("us_songs", "songs"), ("us_plays", "plays"), ("us_comes", "comes")],
           "/ɪz/": [("us_roses", "roses"), ("us_judges", "judges"), ("us_wishes", "wishes"), ("us_faces", "faces"), ("us_places", "places")]}
ED_FORMS = {"/t/": [("us_walked", "walked"), ("us_stopped", "stopped"), ("us_laughed", "laughed"), ("us_washed", "washed"), ("us_kissed", "kissed")],
            "/d/": [("us_played", "played"), ("us_called", "called"), ("us_lived", "lived"), ("us_opened", "opened"), ("us_smiled", "smiled")],
            "/ɪd/": [("us_wanted", "wanted"), ("us_needed", "needed"), ("us_started", "started"), ("us_decided", "decided"), ("us_waited", "waited"), ("us_ended", "ended")]}
JA = {"ducks": "アヒル（複）", "lips": "唇（複）", "streets": "通り（複）", "takes": "取る", "walks": "歩く", "dogs": "犬（複）", "beds": "ベッド（複）", "songs": "歌（複）",
      "plays": "遊ぶ", "comes": "来る", "roses": "バラ（複）", "judges": "裁判官（複）", "wishes": "願い（複）", "faces": "顔（複）", "places": "場所（複）",
      "walked": "歩いた", "stopped": "止まった", "laughed": "笑った", "washed": "洗った", "kissed": "キスした", "played": "遊んだ", "called": "呼んだ", "lived": "住んだ",
      "opened": "開けた", "smiled": "ほほえんだ", "wanted": "欲しかった", "needed": "必要とした", "started": "始めた", "decided": "決めた", "waited": "待った", "ended": "終わった"}


def forms(F):
    o = []
    for lab, its in F.items():
        o.append(f'<h3 class="mt">{html.escape(lab)}</h3>' + row([(k, w, JA[w]) for k, w in its]))
    return "".join(o)


def body():
    o = []
    o.append('<section id="place"><h2><span class="no">1</span>調音位置の同化</h2>')
    o.append('<p class="lead">/n/・/d/・/t/ は歯茎で閉じる音です。後ろに唇で閉じる音（/p, b, m/）が来ると唇の閉鎖へ、/k, ɡ/ が来ると軟口蓋の閉鎖へ「先回り」しやすくなります。'
             'in principle の n が [m] に近づく、などです。ただし、いつも完全に変わるとは限りません。録音ごとに、どこまで近づいたかを聞きます（教科書 2.2・2.3・3.8）。</p><div class="card">')
    o.append('<h3>/n/ ＋ 唇の音 → [m] の方向</h3>' + row(NM))
    o.append('<h3 class="mt">/n/ ＋ /k, ɡ/ → [ŋ] の方向・歯の /θ/ の前</h3>' + row(NK))
    o.append('<h3 class="mt">/d/ ＋ 唇の音 → [b] の方向</h3>' + row(DB))
    o.append('<h3 class="mt">/t/ ＋ 唇の音：[p] の方向？ 声門化 [ʔ]？</h3>' + row(TB))
    o.append('<p class="sub">ten boys・that picture など教科書の例は録音が無いので、同じ型の句で聞きます。「（英）」は Lingua Libre の Vealhurl さん（イギリス英語）。'
             'every good boy は Flame, not lame さんの文です。/t/ は変種によって [ʔ] になることもあります。どう聞こえたか自分で記録してください。</p></div>')
    o.append('<div class="point"><b>ポイント</b>後ろの子音の閉鎖位置を予測すれば、/n/・/d/・/t/ の変化も予測できる。</div></section>')

    o.append('<section id="yod"><h2><span class="no">2</span>/j/ との融合</h2>')
    o.append('<p class="lead">/t, d, s, z/ の後に you・your・yet などの /j/ が来ると、二つの音が一つにまとまって [tʃ]・[dʒ]・[ʃ]・[ʒ] に近づきます。'
             'not yet が「ノッチェット」、did you が「ディジュー」のように聞こえるのはこのためです。話す速さで起きたり起きなかったりします（教科書 2.4・3.1・3.2・3.5）。</p><div class="card">')
    o.append('<h3>/t/ ＋ /j/ → [tʃ]</h3>' + row(TJ))
    o.append('<h3 class="mt">/d/ ＋ /j/ → [dʒ]</h3>' + row(DJ))
    o.append('<h3 class="mt">/s, z/ ＋ /j/ → [ʃ, ʒ]</h3>' + row(SJ))
    o.append('<p class="sub">gotcha・whatcha は got you・what are you などが融合した形が、つづりにもなったものです。and don\'t you forget it ほかは Lingua Libre の Sapaa さん、last year は Neøn さんの録音です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>融合した形だけが正解ではない。丁寧な読みと会話的な読みを聞き比べる。</div></section>')

    o.append('<section id="nasal"><h2><span class="no">3</span>鼻音化：母音が鼻にかかる</h2>')
    o.append('<p class="lead">man の [æ] は、[n] の前で軟口蓋が早めに下がるので、少し鼻にかかります（[mæ̃n]）。音素は入れ替わらない「協調調音」です。'
             '同じ話者の mad と man で、母音の響きを聞き比べましょう。<b>どっち？</b> を押すと、どちらかが流れます（教科書 2.5）。</p><div class="card">')
    for v in NAS:
        o.append(pair(*v))
    o.append('<p class="sub">違いは最後の子音だけではありません。母音の途中から、響きが変わっていないか聞いてみましょう。</p></div>')
    o.append('<div class="point"><b>ポイント</b>隣の音の動き（軟口蓋の開き）が、母音の時間に重なる。</div></section>')

    o.append('<section id="release"><h2><span class="no">4</span>鼻音開放と側面開放</h2>')
    o.append('<p class="lead">sudden の d の後は、舌先を歯茎につけたまま軟口蓋だけを下げ、息を鼻へ抜きます（鼻音開放）。'
             'little の t の後は、舌先をつけたまま舌の両側を下げ、横から息を出します（側面開放）。どちらも「ドゥ」「トゥ」と母音を入れません（教科書 2.8・2.9・3.3・3.9）。</p><div class="card">')
    o.append('<h3>鼻音開放：/t, d/ ＋ /n/、/b/ ＋ /m/</h3>' + row(NREL))
    o.append('<h3 class="mt">側面開放：/t, d/ ＋ /l/</h3>' + row(LREL))
    o.append('<h3 class="mt">比べる：唇の閉鎖から /l/</h3>' + row(LCMP))
    o.append('<p class="sub">button・cotton は、アメリカ英語では声門閉鎖 [ʔ] を伴うこともあります。little・bottle は弾音になることもあります。録音ではどう聞こえるか確かめましょう。</p></div>')
    o.append('<div class="point"><b>ポイント</b>閉鎖は保ったまま、鼻へ・舌の横へ。中央で「ド」と破裂させない。</div></section>')

    o.append('<section id="stop"><h2><span class="no">5</span>閉鎖から次の子音へ</h2>')
    o.append('<p class="lead">破裂音の後ろに別の破裂音が来ると、前の破裂音は閉じるだけで、聞こえる「破裂」が出ないことがあります（無開放）。'
             '後ろが摩擦音・破擦音なら、閉鎖からそのまま摩擦へ移ります。子音の間に「ト」「ク」の母音を入れません（教科書 2.7・3.4・3.10）。</p><div class="card">')
    o.append('<h3>破裂音 ＋ 破裂音（無開放）</h3>' + row(STOP))
    o.append('<h3 class="mt">破裂音 ＋ 摩擦音・破擦音</h3>' + row(AFFR))
    o.append('<h3 class="mt">語末の破裂音（1語ずつの辞書読み）</h3>' + row(FINAL))
    o.append('<p class="sub">top coat・big cat・black tie は録音が無いので、同じ型の句で聞きます。語末の破裂音は、文の終わりでは閉じたまま終えることがよくありますが、'
             '1語ずつの辞書読みでは開放が聞こえることも多いです（教科書 2.10）。</p></div>')
    o.append('<div class="point"><b>ポイント</b>開放が聞こえない ≠ 破裂音が消えた。閉鎖はちゃんと作られている。</div></section>')

    o.append('<section id="morph"><h2><span class="no">6</span>-s・-ed の形（異形態）</h2>')
    o.append('<p class="lead">複数形・三単現の -s と、過去形の -ed は、直前の音で形が決まります。無声音の後は無声（/s/・/t/）、有声音の後は有声（/z/・/d/）、'
             '似た音の後は母音つき（/ɪz/・/ɪd/）。これは文法の規則で、話す速さでは変わりません。話し方で変わる同化と区別しましょう（教科書 2.6）。</p><div class="card">')
    o.append('<h3>-s</h3>' + forms(S_FORMS))
    o.append('<h3 class="mt">-ed</h3>' + forms(ED_FORMS))
    o.append('<p class="sub">どれも同じ話者（Dvortygirl さん、アメリカ英語）の録音です。</p></div>')
    o.append('<div class="point"><b>ポイント</b>cats を [kætz]、dogs を [dɑːɡs] と言うのは誤り。異形態は毎回同じ規則で選ばれる。</div>')
    o.append('<p class="notes">授業スライドの文の例（We\'ll miss you.・Did you really?・keep none・I can handle bad luck. など、深澤 2015 の音声）は、著作権の都合で授業中だけ再生します。'
             '公開ライセンスの録音には教科書の例そのものがほとんど無いので、このページは同じ型の句・語で練習します。</p></section>')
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
    # 1) -s の形：同じ話者（Dvortygirl）
    S = ["/s/", "/z/", "/ɪz/"]
    for k, w, ans in (("us_walks", "walks", "/s/"), ("us_comes", "comes", "/z/"), ("us_places", "places", "/ɪz/"), ("us_streets", "streets", "/s/"), ("us_beds", "beds", "/z/")):
        assert (k, w) in S_FORMS[ans]
        its.append(pick(k, "-s の形", "-s の異形態", w, "最後の -s の音は？", S, ans, ["ducks 型", "dogs 型", "roses 型"], "Dvortygirl"))
    # 2) -ed の形：同じ話者（Dvortygirl）
    D = ["/t/", "/d/", "/ɪd/"]
    for k, w, ans in (("us_kissed", "kissed", "/t/"), ("us_smiled", "smiled", "/d/"), ("us_waited", "waited", "/ɪd/"), ("us_laughed", "laughed", "/t/"), ("us_ended", "ended", "/ɪd/")):
        assert (k, w) in ED_FORMS[ans]
        its.append(pick(k, "-ed の形", "-ed の異形態", w, "最後の -ed の音は？", D, ans, ["walked 型", "played 型", "wanted 型"], "Dvortygirl"))
    # 3) 開放の向き：同じ話者（Dvortygirl）。後ろの子音（/n/ か /l/）で決まる
    R = ["鼻へ（鼻音開放）", "舌の横へ（側面開放）"]
    for k, w, ans in (("us_hidden", "hidden", 0), ("us_deadly", "deadly", 1), ("us_wooden", "wooden", 0), ("us_sadly", "sadly", 1)):
        its.append(pick(k, "開放の向き", "鼻音開放／側面開放", w, "d の閉鎖の後、息はどこへ抜ける？", R, R[ans], ["sudden 型", "little 型"], "Dvortygirl"))
    # 4) 句の型：同じ話者（Vealhurl）。境目の音の組み合わせで決まる
    K = ["位置の同化", "/j/ との融合", "側面開放"]
    for k, w, ans in (("ll_in_case", "in case", 0), ("ll_not_yet", "not yet", 1), ("ll_padlock", "padlock", 2), ("ll_inbox", "inbox", 0)):
        its.append(pick(k, "どの型？", "同化・融合・開放", w, "境目で起こりうる変化はどれ？", K, K[ans], ["in principle 型", "did you 型", "bad luck 型"], "Vealhurl"))
    # 5) 同化を含む句の聞き取り：同じ話者（Steve Shives）の3つから選ぶ
    for opts, ans in ((("in principle", "in practice", "in general"), 0), (("at most", "at hand", "on guard"), 2),
                      (("Big Bang", "big time", "one hundred percent"), 1)):
        ks = ["us_" + o.replace(" ", "_") for o in opts]
        assert all(speaker(k) == "Steve Shives" for k in ks), ks
        its.append(pick(ks[ans], "どの句？", " / ".join(opts), "？", "どれが流れた？", opts, opts[ans], None, "Steve Shives"))
    return its


def build(PAGE, CSS, JS):
    USED.clear()
    b = body()
    its = test_items()
    d = os.path.join(WEB, "lecture09")
    ad = os.path.join(d, "audio")
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    os.makedirs(ad)
    for k in USED:
        assert k.startswith(("us_", "ll_")) and not k.startswith(("fk_", "ga_", "rp_")), k
        assert SEL[k]["lic"] in LIC_URL, (k, SEL[k]["lic"])
        # ID3 タグなどのメタデータを消してコピー（音声データはそのまま）
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", path(k), "-map_metadata", "-1", "-c:a", "copy", "-write_xing", "0", os.path.join(ad, k + ".mp3")], check=True)
    page = (PAGE.replace("英語音声学　第3回", "英語音声学　第9回").replace("子音を聞いて練習", "協調調音と同化を聞いて練習")
            .replace('<a href="#s31">3.1 語対</a><a href="#s32">3.2 文脈</a>',
                     '<a href="#place">位置の同化</a><a href="#yod">/j/ との融合</a><a href="#nasal">鼻音化</a><a href="#release">開放</a><a href="#stop">閉鎖→子音</a><a href="#morph">-s・-ed</a>')
            .replace("{body}", b).replace("{credits}", credits()).replace("{n}", str(len(USED))).replace("{css}", CSS + EXTRA_CSS).replace("{js}", JS))
    assert "第9回" in page and "#place" in page and "fk_" not in page
    open(os.path.join(d, "index.html"), "w").write(page)
    intro = "流れた語・句を聞いて、-s・-ed の形、息の抜ける向き、変化の型、どの句かを選びます。"
    t = test_page.render(its, TEST_ID, "第9回", "協調調音と同化の聞き取りテスト", intro)
    assert "fk_" not in t
    open(os.path.join(d, "test.html"), "w").write(t)
    print("lecture09:", len(USED), "files,", len(its), "test items")
