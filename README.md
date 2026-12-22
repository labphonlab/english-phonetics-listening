# 英語音声学 聞いて練習

目白大学「英語音声学」の受講者向け、スマホで開く音声練習ページ。
https://labphonlab.github.io/english-phonetics-listening/

- 第3回（子音）：3.1 子音対立の語対、3.2 文脈の中の語対
- 第4回（子音連続と音節）：`lecture04_page.py`
- 第5回（語強勢）：`lecture05_page.py`。テストは「いちばん強いのはどの音節？」（選択肢問題）と名詞／動詞の対
- 第6回（文の卓立とリズム）：`lecture06_page.py`。公開ライセンスの文の録音が無いので、Commons の短い句（piece of cake・now and then など）・語・Lingua Libre の and/to（単独）・さくら/とうきょうで組んだ。テスト（l06-rhythm、17問）は選択肢問題のみ：語の強弱型 8（同じ話者 Dvortygirl）、句の中の弱い語 6・強い語 1、日本語の拍の数 2
- 第7回（弱形・短縮形）：`lecture07_page.py`。同じ話者（Dvortygirl）の強形・弱形の語9対と肯定・否定短縮形8対、短縮形の辞書形、gonna 類。テスト（l07-weak、20問）は対8＋選択12。弱形の録音には短い句の中で読まれたものがある
- 第8回（連結：音のつながり）：`lecture08_page.py`。子音→母音の句（Steve Shives・Vealhurl）、r 連結（Vealhurl の far left／far away などの対）、母音→母音のわたり、子音→子音。テスト（l08-link、18問）は r の有無5（対2＋選択3）・つながりの種類7・句の聞き取り6、各問の録音は同じ話者
- 第9回（協調調音と同化）：`lecture09_page.py`。位置の同化（in principle・in case・had better など同じ型の句）、/j/ との融合（not yet・last year・gotcha など）、鼻音化（Dvortygirl の mad–man などの対）、鼻音開放・側面開放、閉鎖から次の子音へ、-s・-ed の異形態。テスト（l09-assim、21問）は -s の形5・-ed の形5・開放の向き4（Dvortygirl）、句の型4（Vealhurl）、句の聞き取り3（Steve Shives）。録音で同化が起きたかは確かめていないので、答えが語の形と環境で決まる問いだけ
- 第10回（弱化と脱落）：`lecture10_page.py`。弱い母音が短くなる語・語頭の弱い母音・語ごとに決まった縮約（Dvortygirl）、/t/・/d/ の脱落が起こりうる句（Vealhurl・Flame, not lame ほか）、機能語の /h/、否定の短縮形（Dvortygirl の would–wouldn't などの対）、語彙化した縮約（kinda・gonna など）。テスト（l10-elision、20問）は肯定・否定5・辞書の音節数6（Dvortygirl）、落ちうる子音6（Flame, not lame）、句の聞き取り3（Vealhurl）。録音で脱落が起きたかは確かめていないので、答えが流れた語と語の形で決まる問いだけ
- 第11回（イントネーションの型）：`lecture11_page.py`。句末の上がり・下がり、同じ Hello を4通りで（EncycloPetey、F0 の図つき）、向きが変わる音調、WH疑問文と Yes–No 疑問文（Sapaa）、並べる・選ぶ、核の語、Frank と Alice の会話（句ごとに切り出し）。43音声。テスト（l11-intonation-b、19問）は句末の上昇・下降10（Sapaa）、下がって終わるか下がってから上がるか4（Vealhurl）、声がいちばん高い語5。正解は録音の F0 を測って決め、5 半音以上の動きと、最高点が語の境目から 30 ms 以上内側にあることを assert で確かめる（`../lecture11/f0_measured.tsv`・`f0_peak_words.json`、耳での判定はしていない）。2026-12-22 の点検で、ˆ と山のある ˋ の区別・核と最高点の同一視に頼る問題を入れ替えた。前の版は l11-intonation。発音練習・発音テストのページは無い
- 聞き取りテスト（各回の test.html）：部品は `test_page.py`、送信先は `config.js`、受付は `gas/`
- 話して練習・発音の課題（各回の speak.html＝図なし、analyze.html＝音声分析つき、第3〜10回）と発音テスト（各回の record.html）：`speak_page.py`（項目は教科書各章の「発音練習」から）、部品は `speak/`。
  - 練習：「お手本のあとに言う」＝お手本が流れ、終わると自動で録音、言い終わると止まって自分の声が流れる。何回でも録り直せる。「比べる」でお手本→自分。analyze.html は波形・声紋（0〜8 kHz）・F0（話者の中央値を基準にした半音）と強さを、お手本と同じ時間目盛りで並べる。自己評価 0・1・2
  - 課題：「課題」印の各回 10〜12 項目（`L3["task"]` など）は、納得した録音を「この録音に決定」→ 全部決めたら「提出する」（testId lNN-task）。決定した録音は端末（IndexedDB）に残り、2つの版で共有。決定していない録音は送らない
  - テスト：綴りだけを出し（強勢・焦点の印は付けない）、録音を止めるとその場で自動送信して次の問題へ（testId lNN-speak）。採点は「見る点」をスプレッドシートのサイドバーで 0・1・2。設置は `gas/README.md`
  - 録音は加工しない（エコー除去・ノイズ抑制・自動音量を切る）。録り直しを促すのは音割れ・小さすぎ・声が無いときだけ
- 音声はすべて Wikimedia Commons（Lingua Libre を含む）の公開ライセンス録音（CC0・CC BY-SA・パブリックドメイン）。
  前後の無音を切り、音量をそろえて MP3 にした。CC BY-SA の録音を加工した音声は CC BY-SA で利用できる。出典はページ下部。
- 生成：`python3 build_web.py`（授業スライド作業フォルダの lectureNN/audio から公開可の音声だけをコピーする）
