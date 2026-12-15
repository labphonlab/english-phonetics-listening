"""「話して練習」（lectureNN/speak.html）と「発音テスト」（lectureNN/record.html）を作る。build_web.py の main() から呼ぶ。

項目は教科書（~/Projects/books/english-phonetics/dist/英語音声学_改訂用.md）各章の「3. 発音練習」と付録E から取った。
  練習：お手本は各回の聞いて練習ページと同じ公開ライセンス録音（web/lectureNN/audio にあるものだけ）。録音の無い文はお手本なしで、
        強く読む部分の印（*…*）と「ここを意識」だけを出す。合成音声は使わない。
  練習の「お手本のあとに言う」：お手本が終わると自動で録音が始まり、言い終わると止まって自分の声が流れる。何回でも録り直せる。
  課題（練習ページの中）：TASK の項目は、納得した録音で「この録音に決定」→ 全部決めたら「提出する」。testId は lNN-task。
  テスト：お手本は流さず、綴りだけを出す（第5回の強勢・第6回の焦点を印で教えない）。録音するとその場で自動送信して次の問題へ（testId は lNN-speak）。
  見る点（check）は採点用に受付側へ送る。
評価は教科書 付録G.6 の 0（まだ難しい）・1（意識すればできる）・2（課題内で安定）。練習の自己評価と先生の採点で同じ尺度を使う。
部品：web/speak/core.js（録音・分析・描画）、practice.js、record.js、speak.css。受付は web/gas/Code.gs（rec-upload / rec-finish）。
"""
import hashlib, html, json, os, re

WEB = os.path.dirname(os.path.abspath(__file__))

LIC_URL = {"CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.ja",
           "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.ja",
           "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/deed.ja",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/deed.ja", "Public domain": ""}

AREA = {3: "重要な音素対立を保つ", 4: "母音挿入を必要に応じて抑える", 5: "語強勢と弱音節を対照させる",
        6: "文の卓立とリズム", 7: "機能語を弱く・短縮形を一続きに", 8: "語の境目で止めずにつなぐ", 9: "閉鎖を保って次の音へ移る", 10: "聞き手が回復できる範囲で弱める", "focus": "文脈に合う核を置く"}


def P(text, check, model=None, note="", ctx="", sec=None):
    """練習の1項目。text の *…* は強く読む部分・注目する文字（太字で出す）。model は音声キー（us_think など）"""
    return {"text": text, "check": check, "model": model, "note": note, "ctx": ctx, "maxSec": sec}


def T(text, check, note="", ctx="", sec=None, area=None):
    """テストの1問。text は綴りだけ（印を付けない）"""
    return {"text": text, "check": check, "note": note, "ctx": ctx, "maxSec": sec, "area": area}


PAIR = "2語を左から順に、間を少しあけて読む"

# ---------------------------------------------------------------- 第3回 子音
L3 = {
    "lecture": "第3回", "topic": "子音", "view": "spec",
    "sections": [
        ("/θ/–/s/", "think と sink のような語対を、お手本と同じ順に録音します。声紋（スペクトログラム）で摩擦の強さと高さを見比べましょう。", [
            P("*th*ink", "舌先を上の前歯の先に軽く当て、すき間から息を出す [θ]。声紋では [s] ほど濃い雑音が出ない", "us_think", "/θɪŋk/"),
            P("*s*ink", "舌先を上の歯ぐきに近づける [s]。声紋では高いところ（4,000 Hz より上）に濃いざらざら", "us_sink", "/sɪŋk/"),
            P("fai*th*", "語末の th も [s] にしない。最後の弱い摩擦まで息を出す", "us_faith", "/feɪθ/"),
            P("fa*c*e", "語末の [s] は鋭く強い摩擦", "us_face", "/feɪs/"),
        ]),
        ("/f/–/θ/", "", [
            P("*f*ree", "下唇を上の前歯に当てる [f]。日本語の「フ」（両唇）にしない", "us_free", "/friː/"),
            P("*th*ree", "舌先と歯の [θ] から [r] へ。free と取り違えられないように", "us_three", "/θriː/"),
            P("*f*irst", "[f] は下唇と上の歯", "us_first", "/fɝːst/"),
            P("*th*irst", "[θ] は舌先と歯", "us_thirst", "/θɝːst/"),
        ]),
        ("/ð/–/z/", "", [
            P("*th*en", "舌先を歯に当てたまま声を出す [ð]", "us_then", "/ðen/"),
            P("*Z*en", "舌先は歯ぐき。[ð] より鋭い摩擦", "us_zen", "/zen/"),
            P("brea*th*e", "語末の [ð] は舌先と歯。前の [iː] は長め", "us_breathe", "/briːð/"),
            P("bree*z*e", "語末の [z] は歯ぐき", "us_breeze", "/briːz/"),
        ]),
        ("/b/–/v/", "", [
            P("*b*erry", "両唇を閉じてから開く [b]。声紋では一瞬の破裂のあとすぐ母音", "us_berry", "/ˈberi/"),
            P("*v*ery", "下唇を上の歯に軽く当てて声を出し続ける [v]。声紋では母音の前に弱い雑音が続く", "us_very", "/ˈveri/"),
            P("*b*oat", "[b] は唇を閉じる", "us_boat", "/boʊt/"),
            P("*v*ote", "[v] は下唇と上の歯", "us_vote", "/voʊt/"),
        ]),
        ("/s/–/ʃ/", "", [
            P("*s*ee", "[s] は舌先を歯ぐきに。唇は丸めない", "us_see", "/siː/"),
            P("*sh*e", "唇を少し丸め、舌を後ろに引く [ʃ]。声紋では雑音が [s] より低いところから始まる", "us_she", "/ʃiː/"),
            P("me*ss*", "語末の [s]", "us_mess", "/mes/"),
            P("me*sh*", "語末の [ʃ]。唇を丸める", "us_mesh", "/meʃ/"),
        ]),
        ("/l/–/r/", "", [
            P("*l*ight", "舌先を上の歯ぐきにつけたまま声を出す [l]", "us_light", "/laɪt/"),
            P("*r*ight", "舌先はどこにもつけず、少し奥に引いて唇を丸める [ɹ]。声紋では母音に入る前に3本目の横じま（第3フォルマント）が低い", "us_right", "/raɪt/"),
            P("*l*ip", "[l] は舌先をつける", "us_lip", "/lɪp/"),
            P("*r*ip", "[ɹ] は舌先をつけない", "us_rip", "/rɪp/"),
        ]),
        ("文の中で", "お手本の録音はありません。語だけのときと同じ口の形を、文の中でも保てるかを自分の録音で確かめます（教科書 3.4・3.11）。", [
            P("I *th*ink so.", "think の [θ] が [s] に戻らない", sec=8),
            P("They *th*ought about it.", "thought の [θ] を [s]・[f] にしない", sec=8),
            P("He went over the pa*th*.", "文末の [θ] まで息を出す", sec=8),
            P("Turn on the *r*ight *l*ight.", "right の [ɹ] と light の [l] を言い分ける", sec=8),
            P("We need a new *v*an.", "van の [v] を [b] にしない", sec=8),
        ]),
    ],
    "test": [
        T("think — sink", "think の [θ] と sink の [s] が別の音に聞こえる", PAIR),
        T("faith — face", "語末の [θ] と [s]", PAIR),
        T("free — three", "[f]（下唇と歯）と [θ]（舌先と歯）", PAIR),
        T("breathe — breeze", "語末の [ð] と [z]", PAIR),
        T("berry — very", "[b]（両唇の破裂）と [v]（唇と歯の摩擦）", PAIR),
        T("see — she", "[s] と [ʃ]", PAIR),
        T("light — right", "[l] と [ɹ]", PAIR),
        T("collect — correct", "語中の [l] と [ɹ]", PAIR),
        T("I think so.", "文の中でも think が [θ]（sink に聞こえない）"),
        T("Turn on the right light.", "right の [ɹ] と light の [l] を言い分ける"),
    ],
}

# ---------------------------------------------------------------- 第4回 子音連続と音節
L4 = {
    "lecture": "第4回", "topic": "子音連続と音節", "view": "spec",
    "sections": [
        ("後ろから組み立てる", "母音に近い部分から言い、子音を1つずつ前に足します（教科書 3.4）。どれも1音節のまま。声紋で、子音の間に母音の横じまが入っていないかを見ます。", [
            P("eat", "まず母音と [t] だけ", "us_eat", "/iːt/"),
            P("*tr*eat", "[t] から舌を離さずに [r] へ。1音節", "us_treat", "/triːt/"),
            P("*str*eet", "[s][t][r] の間に母音を入れない（「ストゥリート」にしない）。1音節", "us_street", "/striːt/"),
        ]),
        ("語頭の子音連続", "", [
            P("*tr*y", "[t] と [r] の間に母音を入れない。1音節", "us_try", "/traɪ/"),
            P("*pl*ay", "[p] の唇の閉じと [l] の舌先を同時に準備。「プ」に母音を入れない", "us_play", "/pleɪ/"),
            P("*qu*ick", "[k] と唇の丸め [w] をほぼ同時に", "us_quick", "/kwɪk/"),
            P("*squ*are", "[s][k][w] の3つの子音の間に母音を入れない", "us_square", "/skwer/"),
            P("*spl*endid", "spl を一息に。2音節", "us_splendid", "/ˈsplendɪd/"),
            P("*fl*ight", "下唇と歯の [f] から [l] へ。1音節", "us_flight", "/flaɪt/"),
        ]),
        ("語末の子音連続と文法", "過去・複数の印になる子音を落とさず、母音も足しません（教科書 3.8・3.11）。", [
            P("help", "語末の [lp]", "us_help", "/help/"),
            P("hel*ped*", "-ed は [t]。「ヘルプド」にしない。1音節", "us_helped", "/helpt/"),
            P("ask", "語末の [sk]", "us_ask", "/æsk/"),
            P("as*ked*", "語末の [skt]。過去の [t] を落とさない", "us_asked", "/æskt/"),
            P("gift", "語末の [ft]", "us_gift", "/ɡɪft/"),
            P("gif*ts*", "複数の [s] まで。母音を足さない", "us_gifts", "/ɡɪfts/"),
            P("te*xts*", "語末の [ksts]。1音節。難しければ text から", "ll_texts", "/teksts/"),
        ]),
        ("音節主音的子音", "母音を入れず、鼻音や [l] が音節の中心になる形を試します（教科書 3.3）。", [
            P("butt*on*", "[t] のあと母音を入れず、そのまま鼻から [n] を出す形も試す。2音節", "us_button", "/ˈbʌtn̩/"),
            P("cott*on*", "[tn̩]：舌先を歯ぐきにつけたまま鼻へ", "us_cotton", "/ˈkɑːtn̩/"),
            P("litt*le*", "[t]（アメリカ英語では弾音 [ɾ]）のあと、舌先をつけたまま [l̩]", "us_little", "/ˈlɪtl̩/"),
            P("met*al*", "[tl̩]。「メタル」の「ル」の母音を入れない", "us_metal", "/ˈmetl̩/"),
        ]),
        ("文の中で", "お手本の録音はありません。目標の語、2語のまとまり、文全体の順に練習して録音します（教科書 3.1・3.2・3.5）。", [
            P("*Tr*y and do it.", "try を1音節で", sec=8),
            P("She *pr*e*ssed* the bell.", "pressed を1音節で、[st] を保つ", sec=8),
            P("He *cr*a*shed* his car.", "crashed を1音節で（[kræʃt]）", sec=8),
            P("Let's have a *qu*ick *dr*ink.", "quick の [kw]・drink の [dr] に母音を入れない", sec=8),
            P("She gave bir*th* to *tw*ins.", "birth to の [θt]、twins の [tw]", sec=8),
            P("*Thr*ee-*fifths* of them were bought for *gifts*.", "three・fifths・gifts の子音連続に母音を入れない", sec=10),
        ]),
    ],
    "test": [
        T("street", "1音節。s・t・r の間に母音を入れない"),
        T("splendid", "2音節。spl の間に母音を入れない"),
        T("texts", "1音節。語末の子音に母音を足さない"),
        T("asked", "1音節。過去の [t] が聞こえる"),
        T("helped", "1音節。-ed は [t]"),
        T("little", "2音節。2つ目は [l̩]（[ɾl̩] も可）。余分な母音を入れない"),
        T("She pressed the bell.", "pressed を1音節で、[t] を保つ"),
        T("He crashed his car.", "crashed を1音節で（[kræʃt]）"),
        T("Let's have a quick drink.", "quick の [kw]・drink の [dr] に母音を入れない"),
        T("Three-fifths of them were bought for gifts.", "three・fifths・gifts の子音連続に母音を入れない"),
    ],
}

# ---------------------------------------------------------------- 第5回 語強勢
L5 = {
    "lecture": "第5回", "topic": "語強勢", "view": "pitch",
    "sections": [
        ("第1音節に強勢", "太字が強く読む音節。「高さ・強さ」の図で、強い音節が高く・強く・長くなっているかをお手本と比べます。", [
            P("*FOR*ward", "FOR を高く長く、-ward は弱く短く", "us_forward"),
            P("*TA*ble", "TA を強く、-ble は弱く", "us_table"),
            P("*HAP*py", "HAP を強く、-py は軽く", "us_happy"),
            P("*AV*erage", "AV を強く、後ろの2音節は弱く短く", "us_average"),
            P("*GEN*erous", "GEN を強く、-erous は弱く", "us_generous"),
            P("*COM*fortable", "COM のあとは弱く短く（3音節 /ˈkʌmftərbl/ で言う人も多い）", "us_comfortable"),
        ]),
        ("後ろの音節に強勢", "", [
            P("po*LICE*", "po は [pə] で弱く短く。LICE を高く長く", "us_police"),
            P("pre*FER*", "pre は弱く、FER を強く", "us_prefer"),
            P("be*LIEVE*", "be は [bɪ] で弱く", "us_believe"),
            P("im*POR*tant", "POR を強く、im- と -tant は弱く", "us_important"),
            P("con*TRIB*ute", "TRIB を強く。第1音節を強くしない", "us_contribute"),
            P("recom*MEND*", "rec- に第2強勢、MEND が主強勢", "us_recommend"),
            P("intro*DUCE*", "in- に第2強勢、DUCE が主強勢", "us_introduce"),
        ]),
        ("語族で強勢が移る", "接辞が付くと強勢の位置が移り、強くない母音は弱くなります（教科書 3.4・3.9）。", [
            P("*PHO*tograph", "PHO が強い。-to- は弱い [ə]", "us_photograph"),
            P("pho*TOG*raphy", "TOG が強い。pho- は弱い [fə]", "us_photography"),
            P("e*CON*omy", "CON が強い", "us_economy"),
            P("eco*NOM*ic", "NOM が強い。ec- に第2強勢", "us_economic"),
            P("*NA*tion", "NA が強い", "us_nation"),
            P("natio*NAL*ity", "NAL が強い。na- に第2強勢", "us_nationality"),
            P("po*LIT*ical", "LIT が強い", "us_political"),
            P("poli*TI*cian", "TI が強い。po- に第2強勢", "us_politician"),
        ]),
        ("名詞と動詞", "同じ綴りで、名詞は前、動詞は後ろの音節が強くなります（教科書 3.7）。", [
            P("*RE*cord", "名詞（記録）。RE を強く、-cord は弱く", "us_record-noun", "名詞：記録"),
            P("re*CORD*", "動詞（記録する）。re- は [rɪ] で弱く", "us_record-verb", "動詞：記録する"),
            P("*PER*mit", "名詞（許可証）", "us_permit-noun", "名詞：許可証"),
            P("per*MIT*", "動詞（許可する）", "us_permit-verb", "動詞：許可する"),
            P("*OB*ject", "名詞（物体）", "us_object-noun", "名詞：物体"),
            P("ob*JECT*", "動詞（反対する）", "us_object-verb", "動詞：反対する"),
            P("*IN*crease", "名詞（増加）", "us_increase-noun", "名詞：増加"),
            P("in*CREASE*", "動詞（増える）", "us_increase-verb", "動詞：増える"),
        ]),
        ("句と文の中で", "お手本の録音はありません。語の強勢を、短い句や文の中でも保ちます（教科書 3.2・3.7）。", [
            P("a *RE*cord — re*CORD* it", "名詞と動詞で強勢を切り替える", sec=8),
            P("a *PRE*sent — pre*SENT* it", "名詞と動詞で強勢を切り替える", sec=8),
            P("Where did you buy the *GOLD*fish?", "goldfish は複合語。GOLD を強く、fish は弱め", sec=8),
        ]),
    ],
    "test": [
        T("photograph", "第1音節 PHO が主強勢。-to- は弱い [ə]"),
        T("photography", "第2音節 TOG が主強勢。pho- は弱い"),
        T("photographic", "第3音節 GRAPH が主強勢（第1音節に第2強勢）"),
        T("economy", "第2音節 CON が主強勢"),
        T("economic", "第3音節 NOM が主強勢（第1音節に第2強勢）"),
        T("political", "第2音節 LIT が主強勢"),
        T("politician", "第3音節 TI が主強勢"),
        T("comfortable", "第1音節 COM。後ろは弱く短い"),
        T("important", "第2音節 POR が主強勢"),
        T("recommend", "第3音節 MEND が主強勢（第1音節に第2強勢）"),
        T("a record — record it", "名詞 REcord → 動詞 reCORD。動詞の re- は弱い", "名詞（記録）→ 動詞（記録する）の順に読む", sec=8),
        T("a present — present it", "名詞 PREsent → 動詞 preSENT", "名詞（贈り物）→ 動詞（贈る）の順に読む", sec=8),
    ],
}

# ---------------------------------------------------------------- 第6回 文の卓立とリズム
FOC = "質問に答えるつもりで読む（No, … のように前置きは付けない）"
L6 = {
    "lecture": "第6回", "topic": "文の卓立とリズム", "view": "pitch",
    "sections": [
        ("句の強弱", "太字が強く読む語。弱い語（of・and・at・to など）は短く、あいまいな母音 [ə] になりやすい。図の長さと高さで、強い語と弱い語の差を見ます。", [
            P("*PIECE* of *CAKE*", "of は [əv] で弱く短く", "us_piece_of_cake", "朝飯前"),
            P("*NOW* and *THEN*", "and は [ən] で弱く短く", "us_now_and_then", "ときどき"),
            P("of *COURSE*", "of は弱く、COURSE を強く", "us_of_course", "もちろん"),
            P("at *LEAST*", "at は [ət] で弱く", "us_at_least", "少なくとも"),
            P("*HAVE* to", "to は [tə] で弱く", "us_have_to", "〜しなければならない"),
            P("good *MORN*ing", "後ろの語が強い", "us_good_morning", "おはよう"),
            P("good *NIGHT*", "後ろの語が強い", "us_good_night", "おやすみ"),
        ]),
        ("強い語を保って文を伸ばす", "お手本の録音はありません。強い語（太字）を同じように保ったまま、間の弱い語を詰めます。秒数がどれだけ伸びたかも見ましょう（教科書 3.1）。", [
            P("*COME*.", "まず1語", sec=6),
            P("*COME* to *TEA*.", "to は [tə] で詰める", sec=6),
            P("*COME* to *TEA* with *JOHN*.", "to・with を詰める", sec=8),
            P("*COME* to *TEA* with *JOHN* and *MAR*y at *TEN*.", "to・with・and・at を短く。音節の数ほどは長くならない", sec=10),
            P("*THANK* you.", "you は弱く", sec=6),
            P("*THANK* you *VER*y *MUCH*.", "強い語の間を詰める", sec=8),
            P("*THANK* you *VER*y *MUCH* for *EV*erything.", "for は [fər] で弱く", sec=10),
        ]),
        ("弱い音節を詰める", "お手本の録音はありません。弱い語を一つずつ同じ長さで読まず、強い語の間に収めます（教科書 3.2・3.10）。", [
            P("I *WANT* to *KNOW*.", "to は [tə]", sec=8),
            P("I *WANT*ed him to *KNOW*.", "him は [ɪm]、to は [tə] で詰める", sec=8),
            P("*SEE* you *LAT*er.", "you は弱く", sec=8),
            P("*SEE* you in the after*NOON*.", "you in the を詰める", sec=8),
        ]),
        ("焦点を移す", "お手本の録音はありません。同じ文で、質問に合わせて目立たせる語を一つだけ変えます（教科書 3.3・3.9）。「高さ・強さ」の図で、その語に高さの山が来ているかを見ます。", [
            P("*I* sent the report yesterday.", "I だけを高く・強く。あとは低めに平らに", ctx="Q: Who sent the report yesterday?", sec=8),
            P("I *SENT* the report yesterday.", "sent に山を置く", ctx="Q: Did you lose the report yesterday?", sec=8),
            P("I sent the re*PORT* yesterday.", "report の PORT に山を置く", ctx="Q: Did you send the letter yesterday?", sec=8),
            P("I sent the report *YES*terday.", "yesterday の YES に山を置く", ctx="Q: Did you send the report today?", sec=8),
        ]),
    ],
    "test": [
        T("Come to tea with John and Mary at ten.", "COME・TEA・JOHN・MARY・TEN が柱。to・and・at は弱形で短い。全部の語を同じ強さで読まない"),
        T("Thank you very much for everything.", "THANK・VERY・MUCH・EVerything が強く、you・for は弱い"),
        T("I wanted him to know.", "WANTed・KNOW が強く、him・to は弱く詰める"),
        T("I think that he wants us to leave.", "THINK・WANTS・LEAVE が柱。that・he・us・to は弱く詰める"),
        T("Why won't you wait until Friday?", "WHY・WAIT・FRIday が柱。弱い音節を引き延ばさない"),
        T("She consoled the weeping child.", "conSOLED・WEEPing・CHILD が柱"),
        T("I sent the report yesterday.", "焦点は I（I を最も目立たせる）", FOC, "Q: Did Mary send the report yesterday?", area="focus"),
        T("I sent the report yesterday.", "焦点は SENT", FOC, "Q: Did you write the report yesterday?", area="focus"),
        T("I sent the report yesterday.", "焦点は rePORT", FOC, "Q: Did you send the letter yesterday?", area="focus"),
        T("I sent the report yesterday.", "焦点は YESterday", FOC, "Q: Did you send the report today?", area="focus"),
    ],
}

# 課題（練習ページから提出する項目）。表示の * を除いた綴りで指定する。採点の負担を考えて各回 10〜12 項目
L3["task"] = ["think", "sink", "three", "free", "breathe", "very", "berry", "she", "light", "right", "Turn on the right light."]
L4["task"] = ["street", "square", "splendid", "helped", "asked", "texts", "button", "little", "She pressed the bell.", "Let's have a quick drink."]
L5["task"] = ["COMfortable", "imPORtant", "recomMEND", "PHOtograph", "phoTOGraphy", "eCONomy", "ecoNOMic", "poLITical", "poliTIcian",
              "REcord", "reCORD", "a PREsent — preSENT it"]
L6["task"] = ["PIECE of CAKE", "NOW and THEN", "of COURSE", "good MORNing", "COME to TEA with JOHN and MARy at TEN.",
              "THANK you VERy MUCH for EVerything.", "I WANTed him to KNOW.",
              "I sent the report yesterday.|Q: Who sent the report yesterday?", "I SENT the report yesterday.|Q: Did you lose the report yesterday?",
              "I sent the rePORT yesterday.|Q: Did you send the letter yesterday?", "I sent the report YESterday.|Q: Did you send the report today?"]

# ---------------------------------------------------------------- 第7回 弱形・短縮形
L7 = {
    "lecture": "第7回", "topic": "弱形・短縮形", "view": "pitch",
    "sections": [
        ("弱形で言う", "お手本は同じ話者が弱く読んだ語です。母音を [ə] に近づけ、短く言います。強形に戻さないこと（教科書 2.2・2.3）。", [
            P("the", "子音の前の弱形 [ðə]。[ðiː] にしない", "us_the_u", "弱形 [ðə]"),
            P("a", "[ə]。[eɪ] にしない", "us_a_u", "弱形 [ə]"),
            P("than", "[ðən]。母音が [æ] に戻らない", "us_than_u", "弱形 [ðən]"),
            P("was", "[wəz]", "us_was_u", "弱形 [wəz]"),
            P("for", "[fə˞]。[fɔːr] にしない", "us_for_u", "弱形 [fə˞]"),
            P("them", "[ðəm]", "us_them_u", "弱形 [ðəm]"),
            P("you", "[jə]。[juː] と伸ばさない", "us_you_u", "弱形 [jə]"),
            P("your", "[jə˞]", "us_your_u", "弱形 [jə˞]"),
        ]),
        ("短縮形を一続きに", "アポストロフィ以後を独立した一音節にしません。前の語末から滑らかに。won't・can't は母音も変わります（教科書 2.6・3.8）。", [
            P("I'll", "/aɪl/。will を一語分の長さで足さない", "us_I_ll", "I will"),
            P("you'd", "/juːd/。最後の [d] だけ残す", "us_you_d", "you would / had"),
            P("she's", "/ʃiːz/", "us_she_s", "she is / has"),
            P("we're", "GA /wɪr/", "us_we_re", "we are"),
            P("won't", "/woʊnt/。will の母音 [ɪ] と違う", "us_won_t", "will not"),
            P("can't", "GA /kænt/。can の弱形 [kən] と区別できる", "us_can_t", "cannot"),
            P("doesn't", "/ˈdʌz.ənt/。2音節", "us_doesn_t", "does not"),
            P("shouldn't", "/ˈʃʊdnt/", "us_shouldn_t", "should not"),
        ]),
        ("口語の縮約", "gonna は be going to ＋ 動詞のときだけ（教科書 2.9）。", [
            P("gonna", "/ˈɡʌn.ə/", "us_gonna", "going to"),
            P("wanna", "/ˈwɑː.nə/", "us_wanna", "want to"),
            P("gotta", "/ˈɡɑː.tə/", "us_gotta", "(have) got to"),
        ]),
        ("文の中で", "お手本の録音はありません。*太字*が強く読む語、ほかは弱く短く。内容語の卓立を保ち、機能語を周りへつなぎます（教科書 3.1・3.2）。", [
            P("I *know* you *like* it.", "you は [jə] で弱く", sec=8),
            P("*Where's* your *car*?", "your は [jə˞]", sec=8),
            P("*Call* him *back*!", "him は [ɪm]。[h] を落とす", sec=8),
            P("*What's* she *say*ing?", "she は [ʃi] で弱く", sec=8),
            P("There was *no* *an*swer.", "was は [wəz]", sec=8),
            P("You can *trust* him.", "can は [kən]、him は [ɪm]", sec=8),
            P("The *play'll* be*gin* *soon*.", "play'll は一続きに。will を足さない", sec=8),
            P("I *knew* you'd *come*.", "you'd は [juːd]。[d] だけ残す", sec=8),
            P("You *should've* *told* him.", "should've は [ˈʃʊdəv]。「シュッドヴ」にしない", sec=8),
            P("I *can't* *stand* it.", "can't の [t] は閉じるだけでよい。否定の手がかり（母音・長さ）は残す", sec=8),
        ]),
        ("強形を選ぶ", "お手本の録音はありません。同じ機能語を、弱形と強形（太字）で読み分けます（教科書 3.3・3.7・3.11）。", [
            P("I *spoke* to him.", "非対比：to は弱形 [tə]", sec=8),
            P("I said *TO* him, not *ABOUT* him.", "対比：to・about が強形。to は [tuː]", sec=8),
            P("*Can* you come? — Yes, I *CAN*.", "単独の応答：can は強形 [kæn]", sec=8),
            P("Is she coming? — Yes, she *IS*.", "× she's。is が強形", sec=8),
            P("Who did you give it *TO*?", "文末の前置詞は強形 [tuː]", sec=8),
        ]),
    ],
    "test": [
        T("I know you like it.", "KNOW・LIKE が柱。you・it は弱く短い。全部の語を同じ強さで読まない"),
        T("What's she saying?", "WHAT's・SAYing が柱。she は弱形 [ʃi]"),
        T("There was no answer.", "was は弱形 [wəz]。NO・ANswer が強い"),
        T("You can trust him.", "can は [kən]、him は [ɪm]。TRUST が強い"),
        T("The play'll begin soon.", "play'll を一続きに。will を一語分足さない"),
        T("I knew you'd come.", "you'd は [juːd]。[d] が聞こえる"),
        T("You should've told him.", "should've を一続きに。「シュッドヴ」にならない"),
        T("She doesn't care, does she?", "doesn't（否定）と does she（肯定）の対応。does she に山"),
        T("I can't stand it.", "can't は can の弱形 [kən] と区別できる（母音・長さ）"),
        T("Yes, she is.", "Q に答える。is を強形で（Yes, she's. としない）", ctx="Q: Is she coming?", area="focus"),
    ],
}
L7["task"] = ["the", "than", "for", "them", "I'll", "you'd", "won't", "can't", "gonna", "The play'll begin soon.", "Is she coming? — Yes, she IS."]

# ---------------------------------------------------------------- 第8回 連結：音のつながり
L8 = {
    "lecture": "第8回", "topic": "連結", "view": "spec",
    "sections": [
        ("子音から母音へ", "お手本は公開ライセンスの句です。語末の子音を次の語の母音へそのまま渡します。語の間で休まず、[ɯ]・[ə] を足しません（教科書 2.2・3.1・3.7・3.8）。", [
            P("take a look", "take の [k] が a へ。「テイク・ア」と切らない", "us_take_a_look", "見てみる"),
            P("in a way", "[n] の接触を解きながら a へ", "us_in_a_way", "ある意味で"),
            P("after all", "米：r から all へ。「アフター・オール」と切らない", "us_after_all", "結局"),
            P("as well as", "well の [l] から as へ", "us_as_well_as", "〜と同様に"),
            P("give up", "[v] の摩擦を保ったまま up へ", "ll_give_up", "あきらめる"),
            P("put on weight", "put の [t] が on へ", "ll_put_on_weight", "太る"),
            P("top up", "[p] の開放が up の母音の始まり", "ll_top_up", "つぎ足す"),
            P("come in", "唇を開きながら [ɪ] へ", "ll_come_in", "入る"),
        ]),
        ("r と母音", "参照する変種を決めて、一貫して言います。GA なら /r/ をいつも保ち、GB 型なら母音の前でだけ r（教科書 2.3・3.2・3.5）。お手本は r を発音しない話者です。", [
            P("far away", "GB 型：far の r は away の前でだけ。GA：far の r をそのまま away へ", "ll_far_away", "遠くへ（r あり）"),
            P("far left", "GB 型：r なし。GA：r あり", "ll_far_left", "極左（GB 型は r なし）"),
            P("four o'clock", "r から o'clock の母音へ休まず", "ll_four_o_clock", "4時（r あり）"),
            P("there is", "米（rhotic）：r を保って is へ", "us_there_is", "〜がある"),
        ]),
        ("母音から母音へ", "母音の間で休まず、滑らかに移ります。[j]・[w] に似た移行を強い子音として誇張しません（教科書 2.5・3.3・3.9）。", [
            P("see off", "[iː] から [ɒ] へ。[j] に似た移行", "ll_see_off", "見送る"),
            P("go in", "[əʊ] から [ɪ] へ。[w] に似た移行", "ll_go_in", "中に入る"),
            P("go away", "[w] に似た移行。「ゴー・アウェイ」と切らない", "ll_go_away_fnl", "立ち去る"),
            P("no idea", "no と idea の間で休まない", "ll_no_idea", "わからない"),
        ]),
        ("文の中で", "お手本の録音はありません。*太字*が強く読む語。最初は語の境界で短く区切り、次に休止だけを除き、最後に一つの句として読みます（教科書 3.1〜3.3・3.6）。", [
            P("Will you *top* it *up*?", "top‿it‿up。p・t の開放を次の母音へ", sec=8),
            P("I've *put* on *weight*.", "put‿on。[t] の後に母音を足さない", sec=8),
            P("The *boss* is *out*.", "boss‿is‿out。[s]・[z] の後に [ɯ] を足さない", sec=8),
            P("E*nough* is e*nough*.", "[f] の摩擦から is へ", sec=8),
            P("*Bring* an *iron*, please.", "an‿iron。iron の前で声門閉鎖を入れない", sec=8),
            P("Can you *fill* in the *form*, please?", "fill‿in。[l] の接触を解きながら in へ", sec=8),
            P("He went *far* a*way*.", "参照する変種で一貫：GA は far の r、GB 型は away の前の r", sec=8),
            P("There were *four* of us.", "four‿of。r（GA）／linking r（GB 型）を次の母音へ", sec=8),
            P("*May* I *ask* you a *question*?", "may‿I のわたり。休まない", sec=8),
            P("*Yes*, go a*head*.", "go‿ahead。[w] に似た移行を誇張しない", sec=8),
            P("Go and *see* it your*self*, *John*.", "go‿and・see‿it のわたり。John の前は句の切れ目で少し区切ってよい", sec=10),
        ]),
    ],
    "test": [
        T("Will you top it up?", "top‿it‿up を休止なく。「トップ・イット・アップ」と切らない"),
        T("I've put on weight.", "put‿on。[t] の後に母音を足さない"),
        T("The boss is out.", "boss‿is‿out。[s]・[z] の後に [ɯ] を足さない"),
        T("Bring an iron, please.", "an‿iron。iron の前で声門閉鎖を入れない。please の前は区切ってよい"),
        T("Can you fill in the form, please?", "fill‿in。[l] から in へ休まず"),
        T("He went far away.", "far away を一続きに。r の扱いが一貫している（GA なら r を保つ）"),
        T("There were four of us.", "four‿of‿us を一続きに"),
        T("May I ask you a question?", "may‿I のわたり。語ごとに休まない"),
        T("Yes, go ahead.", "go‿ahead を一続きに。わたりを誇張しない"),
        T("Thanks for everything.", "for‿everything。全部の語を同じ強さで読まない"),
    ],
}
L8["task"] = ["take a look", "give up", "put on weight", "far away", "go in", "Will you top it up?", "The boss is out.", "Bring an iron, please.",
              "He went far away.", "May I ask you a question?", "Yes, go ahead."]

# ---------------------------------------------------------------- 第9回 協調調音と同化
L9 = {
    "lecture": "第9回", "topic": "協調調音と同化", "view": "spec",
    "sections": [
        ("位置の同化", "お手本は公開ライセンスの句です。/n/・/d/・/t/ の閉鎖を、後ろの子音の位置へ先回りさせます。無理に [m]・[b] に置き換えず、自然な重なりで（教科書 2.2・2.3・3.8）。", [
            P("in principle", "in の n が、後ろの p の唇の閉鎖へ近づく。「イン・プリンシプル」と切らない", "us_in_principle", "原則として"),
            P("in person", "n から p へ休まず", "us_in_person", "本人が直接"),
            P("in case", "n が後ろの k の軟口蓋の閉鎖へ近づく", "ll_in_case", "念のため"),
            P("had better", "d が後ろの b の唇へ近づく。d の後に母音を入れない", "ll_had_better", "〜したほうがよい"),
            P("good morning", "d から m へ。「グッド・モーニング」と切らない", "us_good_morning", "おはよう"),
            P("at most", "t の後に母音を入れずに m へ", "us_at_most", "せいぜい"),
        ]),
        ("/j/ との融合", "/t, d, s, z/ ＋ /j/ を、丁寧な読みと、[tʃ]・[dʒ]・[ʃ]・[ʒ] にまとまる読みの両方で言えるようにします。融合形だけが正解ではありません（教科書 2.4・3.2・3.5）。", [
            P("not yet", "t と y が [tʃ] にまとまってよい。yet の母音ははっきり", "ll_not_yet", "まだ"),
            P("last year", "st と y が [stʃ] に近づいてよい", "ll_last_year_nn", "去年"),
            P("gotcha", "got you が一つにまとまった形", "us_gotcha", "わかった"),
            P("God bless you", "bless の s と you が [ʃ] に近づいてよい", "ll_God_bless_you", "お大事に"),
            P("pleased to meet you", "meet の t と you が [tʃ] に近づいてよい", "ll_pleased_to_meet_you_sp", "はじめまして"),
        ]),
        ("鼻音開放・側面開放", "閉鎖を保ったまま、軟口蓋を下げて鼻へ、または舌の両側を下げて横へ息を抜きます。「ドゥン」「トゥル」と母音を入れません（教科書 2.8・2.9・3.3・3.9）。", [
            P("sudden", "d の舌先を歯茎につけたまま、鼻へ抜いて [n]", "us_sudden", "突然の"),
            P("hidden", "d から [n] へ。母音を入れない", "us_hidden", "隠れた"),
            P("midnight", "d から n へ、舌先は動かさない", "us_midnight", "真夜中"),
            P("submit", "b の唇を閉じたまま、鼻へ抜いて [m]", "us_submit", "提出する"),
            P("candle", "d の舌先をつけたまま、舌の横から [l]", "us_candle", "ろうそく"),
            P("deadly", "d から l へ、舌先は歯茎のまま", "us_deadly", "致命的な"),
            P("at length", "t から l へ、舌の横から息", "ll_at_length", "詳しく・ついに"),
            P("bad luck", "d から l へ、中央で「ド」と破裂させない", "ll_bad_luck", "不運"),
        ]),
        ("閉鎖から次の子音へ", "前の閉鎖から、次の閉鎖・摩擦・接近へ直接移ります。子音の間に「ト」「ク」「ド」の母音を入れません（教科書 2.7・3.4・3.10）。", [
            P("hot dog", "hot の t は閉じるだけ。聞こえる破裂なしで d へ", "ll_hot_dog_wc", "ホットドッグ"),
            P("big time", "g の閉鎖から t へ。「ビッグ・タイム」と切らない", "us_big_time", "大いに"),
            P("picture", "k の閉鎖から [tʃ] へ。「ピク・チャー」と母音を入れない", "us_picture", "絵・写真"),
            P("capture", "p の唇の閉鎖から [tʃ] へ", "us_capture", "捕らえる"),
            P("deck chair", "k の後に母音を入れずに [tʃ] へ", "ll_deck_chair", "デッキチェア"),
            P("traffic jam", "c の閉鎖から [dʒ] へ", "ll_traffic_jam", "交通渋滞"),
            P("actress", "k から [tr] へ。「アク・トレス」としない", "ll_actress", "女優"),
        ]),
        ("文の中で", "お手本の録音はありません。*太字*が強く読む語。まず語を分けて、次に休止だけを除いて、最後に会話的なまとまりで、の三段階で録音します。どの段階でも語が聞き取れること（教科書 3.1・3.2・3.5・3.7・3.11）。", [
            P("We'll *miss* you.", "miss you の [s] が [ʃ] に近づいてよい。you を落とさない", sec=8),
            P("*Does* she *know* that?", "does she の [z] が [ʒ] に近づいてよい", sec=8),
            P("*Where's* your *book*?", "where's your の [z]＋[j]。your を落とさない", sec=8),
            P("Have you *fin*ished *yet*?", "finished yet：-ed の [t] と yet が [tʃ] にまとまってよい。過去の手がかりは残す", sec=8),
            P("*Do* it your*self*!", "it your の [t]＋[j] が [tʃ] に近づいてよい", sec=8),
            P("They *mar*ried *last* *year*.", "last year の [t]＋[j]。last を「ラスト」と切らない", sec=8),
            P("*Did* you *real*ly?", "did you を三段階で：/d/＋/j/ → 軽い重なり → [dʒ]", sec=8),
            P("I'll *send* you *some*.", "send you の [d]＋[j] が [dʒ] に近づいてよい", sec=8),
            P("Can you *bend* your *knee*?", "bend your の [d]＋[j]。your を落とさない", sec=8),
            P("She *has*n't *tel*ephoned *yet*.", "telephoned yet：-ed の [d] と yet。過去の手がかりは残す", sec=8),
        ]),
    ],
    "test": [
        T("We'll miss you.", "miss you を一続きに。[s] が [ʃ] に近づいてよいが、you が聞き取れる"),
        T("Did you really?", "did you を一続きに。[dʒ] にまとまってもよいが、did と you が回復できる"),
        T("Have you finished yet?", "finished yet：過去の [t] の手がかりを残す。yet が聞き取れる"),
        T("Where's your book?", "where's your：[z] と your を落とさない"),
        T("Can you bend your knee?", "bend your：[d]＋[j]。your を落とさない"),
        T("in principle", "in の n から p へ休まず。「イン・プリンシプル」と切らない"),
        T("sudden", "d の後に母音を入れない。舌先をつけたまま鼻へ抜く"),
        T("at length", "t の後に母音を入れない。舌の横から /l/ へ"),
        T("hot dog", "hot の t を「ト」と破裂させない。閉じたまま d へ"),
        T("picture", "k から [tʃ] へ。「ピク・チャー」と母音を入れない"),
    ],
}
L9["task"] = ["in principle", "not yet", "sudden", "candle", "hot dog", "picture", "We'll miss you.", "Did you really?", "Have you finished yet?",
              "Can you bend your knee?", "They married last year."]

# ---------------------------------------------------------------- 第10回 弱化と脱落
L10 = {
    "lecture": "第10回", "topic": "弱化と脱落", "view": "spec",
    "sections": [
        ("弱い母音の語", "お手本は公開ライセンスの1語ずつの辞書読みです。まず完全な形で、次に弱い母音を短くした会話の形で、の二通りで言います。短い形を作ること自体を目標にしません（教科書 1.1・3.1・3.7）。", [
            P("chocolate", "3音節 choc-o-late と 2音節 choc-late の両方で。-cl- の間に「コ」を入れない", "us_chocolate", "チョコレート"),
            P("family", "fam-i-ly と fam-ly の両方で。強勢は fam", "us_family", "家族"),
            P("temperature", "4音節と3音節（temp-ra-ture）の両方で。-pr- の間に母音を入れない", "us_temperature", "温度"),
            P("comfortable", "comf-ta-ble の3音節にしてよい。落ちるのは for の母音", "us_comfortable", "快適な"),
            P("interesting", "in-tres-ting の3音節にしてよい。強勢は in", "us_interesting", "面白い"),
            P("several", "sev-ral の2音節にしてよい", "us_several", "いくつかの"),
            P("every", "ev-ry の2音節にしてよい", "us_every", "すべての"),
            P("different", "dif-rent の2音節にしてよい", "us_different", "違う"),
        ]),
        ("語頭の弱い母音", "最初の母音には強勢がありません。ごく短くしてよいですが、強勢のある音節（-pose・-lice）をはっきり言って、語が分かるようにします（教科書 2.2・3.6）。", [
            P("suppose", "su- をごく短く。-pose を強く長く", "us_suppose", "思う"),
            P("police", "po- をごく短く。please と区別できるように -lice の母音を長く", "us_police", "警察"),
            P("perhaps", "per- を短く。-haps を強く", "us_perhaps", "たぶん"),
            P("potato", "po- を短く。-ta- を強く", "us_potato", "じゃがいも"),
            P("tonight", "to- を短く。-night を強く", "us_tonight", "今夜"),
            P("tomorrow", "to- を短く。-mor- を強く", "us_tomorrow", "明日"),
        ]),
        ("/t/・/d/ をはさむ句", "子音にはさまれた /t/・/d/ を、まず全部の子音を意識して、次に会話の速さで言います。脱落を無理に作らず、語が聞き手に分かることを優先します（教科書 1.3・2.3・2.4・3.2）。", [
            P("just now", "まず just の t まで言う。会話の速さでは t の破裂が弱くなってよい", "ll_just_now", "たった今"),
            P("the next day", "next の t は閉じるだけでよい。「ネクスト・デイ」と母音を入れない", "ll_the_next_day", "その翌日"),
            P("last night", "last の t から night の n へ。t の後に母音を入れない", "ll_last_night_fnl", "昨夜"),
            P("best man", "best の t から m へ", "ll_best_man_fnl", "新郎の付添人"),
            P("first floor", "first の t から f へ", "ll_first_floor", "1階"),
            P("old boy", "old の d から b へ。「オールド」と d の後に母音を入れない", "ll_old_boy_fnl", "やあ君"),
            P("next door", "next の t、door の d。子音の間に母音を入れない", "ll_next_door_ssq", "隣の家"),
        ]),
        ("否定の短縮形", "t が弱くなっても、否定は [n] と母音の長さで伝えます。肯定と取り違えられない言い方を目指します（教科書 1.5・2.3・3.4）。", [
            P("wouldn't", "d の後に母音を入れずに [n] へ。would と区別できるように", "us_wouldn_t", "〜ないだろう"),
            P("couldn't", "could と区別できるように [n] をはっきり", "us_couldn_t", "〜できなかった"),
            P("can't", "can より母音を長めに。t は弱くてよい", "us_can_t", "できない"),
            P("doesn't", "z の後に母音を入れずに [n] へ", "us_doesn_t", "〜しない"),
            P("don't know", "don't の t は弱くてよい。[n] から know の [n] へつなぐ", "us_don_t_know", "知らない"),
            P("I don't know", "I を軽く、don't know をまとまりで", "us_I_don_t_know", "知らない"),
        ]),
        ("文・句の中で", "お手本の録音はありません。*太字*が強く読む語。完全に近い読み、弱い母音や子音を短くした読み、会話的な読みの三段階で録音し、どの段階でも語と意味が分かるか確かめます（教科書 3.2・3.3・3.6・3.9）。", [
            P("*kept* *back*", "kept の t は閉じるだけでよい。p・t・b の間に母音を入れない", sec=6),
            P("*baked* *bread*", "過去の -ed の [t] の手がかりを残す。bake bread にならないように", sec=6),
            P("*doesn't* *know*", "does know と取り違えられないように [n] を残す", sec=6),
            P("*mustn't* *tell*", "must の t は弱くてよい。[n] は残す", sec=6),
            P("*wouldn't* *go*", "[n] を残して go へ", sec=6),
            P("What do you *call* it?", "what do you を弱く速く。call を強く", sec=8),
            P("*Call* him to*night*.", "him の h が落ちて call him が [kɔːlɪm] になってよい。him が分かること", sec=8),
            P("I *sup*pose it's *health*ier.", "suppose の su- を短く。-pose を強く", sec=8),
            P("I've had *sev*eral *of*fers.", "several を2音節にしてよい", sec=8),
            P("I *don't* *sup*pose you'd be *in*terested.", "don't の t、interested の弱い母音。否定は伝わるように", sec=10),
        ]),
    ],
    "test": [
        T("chocolate", "強勢は第1音節。-cl- の間に「コ」を入れない（3音節でも2音節でもよい）"),
        T("comfortable", "強勢は第1音節。落ちてよいのは for の母音。-ta-ble を「テーブル」にしない"),
        T("temperature", "強勢は第1音節。-pr- の間に母音を入れない"),
        T("suppose", "su- を短く、-pose を強く長く"),
        T("police", "po- を短く、-lice をはっきり（please と区別できる）"),
        T("just now", "子音の間に母音を入れない。just と now が聞き取れる"),
        T("the next day", "next の t は弱くてよいが、next が回復できる"),
        T("doesn't know", "否定の [n] を残す。does know と取り違えられない"),
        T("Call him tonight.", "call him を一続きに（/h/ が落ちてよい）。him と tonight が聞き取れる"),
        T("What do you call it?", "what do you を弱く、call を強く。意味が回復できる"),
    ],
}
L10["task"] = ["chocolate", "temperature", "comfortable", "suppose", "police", "just now", "last night", "I don't know", "doesn't know",
               "Call him tonight.", "What do you call it?"]

LECTURES = {3: L3, 4: L4, 5: L5, 6: L6, 7: L7, 8: L8, 9: L9, 10: L10}


# ---------------------------------------------------------------- HTML
def mark(text):
    """*…* を太字に（ほかは HTML エスケープ）"""
    out = []
    for i, part in enumerate(text.split("*")):
        out.append(f'<b class="st">{html.escape(part)}</b>' if i % 2 else html.escape(part))
    assert text.count("*") % 2 == 0, text
    return "".join(out)


def ver(name):
    return hashlib.md5(open(os.path.join(WEB, "speak", name), "rb").read()).hexdigest()[:8]


HEAD = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex">
<meta name="theme-color" content="{color}">
<title>{title}</title>
<link rel="stylesheet" href="../speak/speak.css?v={vcss}">
</head>"""

PLOTS_ON = """ <div class="tabs" id="tabs"><button type="button" data-view="wave">波形</button><button type="button" data-view="spec">声紋</button><button type="button" data-view="pitch">高さ（F0）・強さ</button></div>
 <div class="plot" id="row-model"><div class="lab"><span>お手本</span><span id="d-model"></span></div><div class="cv"><canvas id="c-model"></canvas><div class="ph" id="ph-model" hidden></div></div></div>
 <div class="plot"><div class="lab"><span>あなた</span><span id="d-self"></span></div><div class="cv"><canvas id="c-self"></canvas><div class="ph" id="ph-self" hidden></div></div></div>
 <p class="legend" id="legend"></p>"""
PLOTS_OFF = """ <p class="sub" id="d-self2"></p>
 <div hidden><div id="ph-model"></div><div id="ph-self"></div></div>"""

PRACTICE = HEAD + """
<body>
<header><p>英語音声学　{lecture}</p><h1>{title}</h1></header>
<main>
<div class="banner" id="inapp" hidden></div>
<div id="list-view">
 <div class="card">
  <p>項目をタップすると練習画面が開きます。<b>「お手本のあとに言う」</b>を押すと、お手本が流れ、終わると自動で録音が始まります。言い終わると録音が止まり、自分の声が流れます。<b>何回でも</b>録り直せます。<b>比べる</b>でお手本と自分の声を続けて聞きましょう。{intro2}</p>
  <p class="sub">録音はこのスマホの中だけで使います。送信するのは、課題で「決定」して「提出する」を押した録音だけです。静かな場所で、スマホを口から20 cmほど離して録音してください。</p>
  <p class="summary" id="summary"></p>
 </div>
 <div class="card task" id="task" hidden>
  <h2 style="margin-top:0"><span class="no">課題</span>{tasktitle}</h2>
  <p>「課題」の印がある <b>{ntask}</b> 項目を、納得いくまで練習してください。各項目で<b>「この録音に決定」</b>を押し、全部決めたらここで<b>提出</b>します。決定した録音はこのスマホに残るので、何日かに分けてもかまいません。</p>
  <div class="banner" id="t-demo" hidden>送信先が未設定のため、いまはお試し表示です（録音は送られません）。</div>
  <p class="taskprog" id="t-prog"></p>
  <div class="bar"><i id="t-bar"></i></div>
  <button class="btn2 block" id="t-next" type="button">次の未決定の課題へ →</button>
  <p class="sent" id="t-sent" hidden></p>
  <label for="sid">学籍番号</label>
  <input id="sid" inputmode="text" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="例：24A0001">
  <label for="nm">氏名</label>
  <input id="nm" autocomplete="name" placeholder="例：目白 花子">
  <p class="err" id="t-err"></p>
  <button class="main" id="t-send" type="button">提出する</button>
  <div id="t-progress" hidden><div class="bar"><i id="t-sbar"></i></div><p class="sub" id="t-label"></p></div>
 </div>
 <div id="list"></div>
 <p class="sub"><a href="{otherhref}" style="color:inherit;font-weight:700">{othername}</a>　｜　<a href="index.html" style="color:inherit">聞いて練習（{lecture}）へ</a></p>
</div>
<div id="item-view" hidden>
 <div class="topbar"><button class="linkish" id="i-back" type="button">← 一覧</button><span class="count" id="i-count"></span></div>
 <p class="secname" id="i-sec"></p>
 <div class="card prompt"><p class="ctx" id="i-ctx" hidden></p><div class="text" id="i-text" lang="en"></div><p class="note" id="i-note" hidden></p></div>
 <div class="check" id="i-check" hidden></div>
 <button class="repeat" id="b-repeat" type="button"><i>▶ ●</i><span>お手本のあとに言う（自動で録音）</span></button>
 <div class="ctrl">
  <button id="b-model" type="button"><i>▶</i><span>お手本</span></button>
  <button id="b-rec" class="rec" type="button"><i>●</i><span>録音</span></button>
  <button id="b-self" type="button" disabled><i>▶</i><span>自分</span></button>
  <button id="b-both" type="button" disabled><i>⇄</i><span>比べる</span></button>
 </div>
 <div class="meter" id="meter"><i></i></div>
 <p class="msg" id="rec-msg" aria-live="polite"></p>
 <div class="card decide" id="decide" hidden>
  <p class="dlab">課題：提出する録音</p>
  <p id="dec-state"></p>
  <div class="row2"><button class="btn2 primary" id="b-decide" type="button">この録音に決定</button><button class="btn2" id="b-dplay" type="button" hidden>▶ 決定した録音</button></div>
  <p class="sub" id="dec-rest"></p>
  <button class="linkish" id="b-dnext" type="button">次の未決定の課題へ →</button>
 </div>
{plots}
 <div class="card rate"><p>自己評価</p><div id="rate">
  <button type="button" data-v="0"><b>0</b><span>まだ難しい</span></button>
  <button type="button" data-v="1"><b>1</b><span>意識すればできる</span></button>
  <button type="button" data-v="2"><b>2</b><span>安定してできる</span></button></div></div>
 <div class="navrow"><button id="i-prev" type="button">← 前へ</button><button id="i-next" type="button">次へ →</button></div>
</div>
</main>
<footer id="credits">
<h2>お手本の音声の出典</h2>
<p>お手本は Wikimedia Commons（Lingua Libre を含む）で公開されている録音です。授業用に前後の無音を切り、音量をそろえて MP3 にしました。CC BY-SA の録音を加工した音声は、同じライセンスで利用できます。話者名から Commons の元ファイルに移れます。</p>
<details><summary>一覧を開く（{n} 件）</summary>
<table><tbody>
{credits}
</tbody></table></details>
<p>ページ：英語音声学（目白大学）授業資料</p>
</footer>
<script src="../config.js"></script>
<script src="../speak/core.js?v={vcore}"></script>
<script src="../speak/practice.js?v={vjs}"></script>
<script>SP.practice({data});</script>
</body></html>
"""

RECORD = HEAD + """
<body class="test">
<header><p>英語音声学　{lecture}</p><h1>{title}</h1></header>
<main>
<div class="banner" id="demo" hidden>送信先が未設定のため、いまはお試し表示です（録音は送られません）。</div>
<div class="banner" id="inapp" hidden></div>

<section id="s-start">
 <div class="card">
  <p>画面に出る英語を、1問ずつ録音します。全 <b>{total}</b> 問。お手本は流れません。<b>録音を止めると、その場で自動的に先生に送信</b>され、次の問題に進みます（聞き直し・録り直しはしません）。</p>
  <ul class="tips sub">
   <li>静かな部屋で、スマホを口から20 cmほど離して録音してください。</li>
   <li>ふだんの速さで、はっきり1回読みます。話し終わると録音は自動でも止まります。</li>
   <li>声が録れていないときだけ、その問題をもう一度録音できます。</li>
   <li>「マイクの使用」をたずねられたら「許可」を押してください。最後の「提出しました」が出るまでページを閉じないでください。</li>
  </ul>
 </div>
 <div class="card">
  <label for="sid">学籍番号</label>
  <input id="sid" inputmode="text" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="例：24A0001">
  <label for="nm">氏名</label>
  <input id="nm" autocomplete="name" placeholder="例：目白 花子">
  <p class="err" id="err"></p>
  <button class="main" id="go" type="button">マイクを使って始める</button>
 </div>
</section>

<section id="s-rec" hidden>
 <div class="progress"><span id="r-count"></span><span id="who"></span></div>
 <div class="progress"><span class="sub" id="up-state"></span><div class="dots" id="r-dots" aria-hidden="true"></div></div>
 <div class="card prompt">
  <p class="sub" style="margin:0 0 6px">次の英語を読んでください</p>
  <p class="ctx" id="r-ctx" lang="en" hidden></p>
  <div class="text" id="r-text" lang="en"></div>
  <p class="note" id="r-note" hidden></p>
 </div>
 <div class="recorder">
  <button class="rec-btn" id="btn-rec" type="button" aria-label="録音を始める"><span></span></button>
  <div class="rec-label" id="rec-label">タップして録音</div>
  <div class="timer" id="rec-timer"></div>
  <div class="meter" id="rec-meter"><i></i></div>
 </div>
 <p class="msg" id="r-msg" aria-live="polite"></p>
</section>

<section id="s-send" hidden>
 <div class="card">
  <h2 style="margin-top:0">送信しています</h2>
  <div class="bar"><i id="send-bar"></i></div>
  <p class="sub" id="send-label"></p>
  <button class="main" id="resend" type="button" hidden>もう一度送信する</button>
 </div>
</section>

<section id="s-done" hidden>
 <div class="card receipt">
  <div class="check-mark" aria-hidden="true">✓</div>
  <h2 style="margin:0">提出しました</h2>
  <p class="sub" style="margin:8px 0 0">受付番号</p>
  <p class="code" id="d-receipt"></p>
 </div>
 <div class="card"><dl class="meta">
  <dt>氏名</dt><dd id="d-name"></dd><dt>受信</dt><dd id="d-count"></dd><dt>日時</dt><dd id="d-time"></dd><dt>回</dt><dd id="d-attempt"></dd>
 </dl></div>
 <p class="sub">念のため、この画面をスクリーンショットで保存してください。もう一度受けると、新しい提出として受け付けます（採点は最後の提出）。</p>
 <div class="banner" id="d-demo" hidden>お試し表示のため、実際には送信していません。</div>
 <button class="main ghost" id="again" type="button">はじめにもどる</button>
</section>
</main>
<script src="../config.js"></script>
<script src="../speak/core.js?v={vcore}"></script>
<script src="../speak/record.js?v={vjs}"></script>
<script>SP.record({data});</script>
</body></html>
"""


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace("{" + k + "}", str(v))
    assert not re.search(r"\{[a-z]+\}", tpl.replace("{data}", "")), re.findall(r"\{[a-z]+\}", tpl)
    return tpl


def credit_rows(keys, source):
    rows = []
    for k in keys:
        f, lic, who = source(k)
        assert lic in LIC_URL, (k, lic)
        page = "https://commons.wikimedia.org/wiki/File:" + f.replace(" ", "_")
        lic_html = f'<a href="{LIC_URL[lic]}">{lic}</a>' if LIC_URL[lic] else lic
        rows.append(f'<tr><td>{html.escape(k.split("_", 1)[1].replace("_", " "))}</td>'
                    f'<td><a href="{html.escape(page)}">{html.escape(who)}</a></td><td>{lic_html}</td></tr>')
    return "\n".join(rows)


def build(no, source):
    L = LECTURES[no]
    d = os.path.join(WEB, f"lecture{no:02d}")
    sections, used, ids = [], [], set()
    # 課題の指定は表示の綴り（大文字・小文字を含む）で照合。焦点の文は「文|質問」
    task_keys = {t.replace("*", "") for t in L["task"]}
    found = set()
    for si, (title, lead, its) in enumerate(L["sections"]):
        out = []
        for it in its:
            k = it["model"]
            if k:
                assert not k.startswith(("fk_", "ga_", "rp_")), k   # 公開不可の音声を使わない
                assert os.path.exists(os.path.join(d, "audio", k + ".mp3")), (no, k)   # 聞いて練習ページで公開済みの録音だけ
                if k not in used:
                    used.append(k)
            plain = it["text"].replace("*", "")
            iid = re.sub(r"[^a-z0-9]+", "-", (it["ctx"] + " " + plain).lower()).strip("-") + ("-" + hashlib.md5(it["note"].encode()).hexdigest()[:4] if it["note"].endswith(("名詞", "動詞")) or "：" in it["note"] else "")
            assert iid not in ids, iid
            ids.add(iid)
            tkey = it["text"].replace("*", "") if not it["ctx"] else it["text"].replace("*", "") + "|" + it["ctx"]
            is_task = tkey in task_keys
            if is_task:
                found.add(tkey)
            out.append({"id": iid, "html": mark(it["text"]), "text": plain, "note": it["note"], "ctx": it["ctx"],
                        "check": it["check"], "model": f"audio/{k}.mp3" if k else None, "task": is_task,
                        "area": AREA["focus" if it["ctx"].startswith("Q:") else no],
                        "maxSec": it["maxSec"] or (6 if " " not in plain.strip() else 8)})
        sections.append({"title": title, "lead": lead, "items": out})
    assert found == task_keys, (no, task_keys - found)
    tasktitle = f'{L["lecture"]} {L["topic"]}の発音課題'
    data = {"page": f"l{no:02d}", "view": L["view"], "sections": sections,
            "task": {"testId": f"l{no:02d}-task", "title": tasktitle}}
    # 図を出さない版（speak.html）と、波形・声紋・F0 を出す音声分析つきの版（analyze.html）。課題の決定・自己評価は両方で共有
    for fname, analysis in (("speak.html", False), ("analyze.html", True)):
        title = f'{L["topic"]}を話して練習' + ("（音声分析つき）" if analysis else "")
        other = ("speak.html", "図を出さない練習ページへ →") if analysis else ("analyze.html", "音声分析（波形・声紋・F0）つきで練習する →")
        page = fill(PRACTICE, color="#1F6F64", title=title, lecture=L["lecture"], vcss=ver("speak.css"), vcore=ver("core.js"),
                    vjs=ver("practice.js"), n=len(used), credits=credit_rows(used, source), tasktitle=tasktitle, ntask=len(task_keys),
                    plots=PLOTS_ON if analysis else PLOTS_OFF, otherhref=other[0], othername=other[1],
                    intro2="波形・声紋・声の高さ（F0）と強さの図で、お手本と自分の声を同じ時間目盛りで見比べられます。" if analysis else "")
        page = page.replace("{data}", json.dumps(dict(data, analysis=analysis), ensure_ascii=False))
        assert "fk_" not in page
        open(os.path.join(d, fname), "w").write(page)

    tests = []
    for i, it in enumerate(L["test"]):
        assert "*" not in it["text"], it["text"]
        sec = it["maxSec"] or (5 if " " not in it["text"] else (7 if "—" in it["text"] else 10))
        tests.append({"text": it["text"], "note": it["note"], "ctx": it["ctx"], "check": it["check"],
                      "area": AREA[it["area"] or no], "maxSec": sec})
    ttitle = f'{L["topic"]}の発音テスト'
    data = {"testId": f"l{no:02d}-speak", "title": f'{L["lecture"]} {ttitle}', "items": tests}
    page = fill(RECORD, color="#2B3A67", title=ttitle, lecture=L["lecture"], vcss=ver("speak.css"), vcore=ver("core.js"),
                vjs=ver("record.js"), total=len(tests))
    page = page.replace("{data}", json.dumps(data, ensure_ascii=False))
    open(os.path.join(d, "record.html"), "w").write(page)
    print(f"lecture{no:02d}: speak {sum(len(s['items']) for s in sections)} items ({len(used)} models, task {len(task_keys)}), record {len(tests)} items")
