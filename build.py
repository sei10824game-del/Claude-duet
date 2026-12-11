#!/usr/bin/env python3
"""IELTSスコアラボ 静的サイト生成。config.json を読んで docs/ に書き出す。
使い方: python3 build.py   （ドメインや広告IDを変えたら config.json を直して再実行）"""
import json, os, shutil, datetime, html

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
C = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
BASE = C["base_url"].rstrip("/")
TODAY = datetime.date.today().isoformat()
SITE = C["site_name"]
e = html.escape
shutil.rmtree(OUT, ignore_errors=True)  # 古いファイル（ads.txtなど）を残さない

# 素点→バンド目安（assets/app.js と同じ）
TABLES = {
    "listening": [(39, 9), (37, 8.5), (35, 8), (32, 7.5), (30, 7), (26, 6.5), (23, 6), (18, 5.5), (16, 5), (13, 4.5), (10, 4)],
    "academic": [(39, 9), (37, 8.5), (35, 8), (32, 7.5), (30, 7), (26, 6.5), (23, 6), (18, 5.5), (16, 5), (13, 4.5), (11, 4)],
    "general": [(40, 9), (39, 8.5), (37, 8), (36, 7.5), (34, 7), (32, 6.5), (30, 6), (27, 5.5), (23, 5), (19, 4.5), (15, 4)],
}


def table_html(name):
    t = TABLES[name]
    rows = []
    for i, (lo, band) in enumerate(t):
        hi = 40 if i == 0 else t[i - 1][0] - 1
        rng = f"{lo}" if lo == hi else f"{lo}〜{hi}"
        rows.append(f"<tr><td>{rng}</td><td>{band:.1f}</td></tr>")
    return "<table><tr><th>正解数（40問中）</th><th>バンド（目安）</th></tr>" + "".join(rows) + "</table>"


def affiliate_box():
    a = [x for x in C.get("affiliates", []) if x.get("url")]
    if not a:
        return ""
    items = "".join(
        f'<li><a href="{e(x["url"])}" rel="sponsored noopener" target="_blank">{e(x["name"])}</a>'
        + (f'<img border="0" width="1" height="1" src="{e(x["pixel"])}" alt="">' if x.get("pixel") else "")
        + (f' <span class="small">{e(x.get("note", ""))}</span>' if x.get("note") else "") + "</li>" for x in a)
    return ('<aside class="card pr"><span class="tag">PR</span><h3 style="margin:.2em 0">スコアアップに使える学習サービス</h3>'
            f'<ul>{items}</ul><p class="small">※このボックスには広告（アフィリエイトリンク）を含みます。</p></aside>')


NAV = [("index.html", "スコア計算"), ("target.html", "目標逆算"), ("writing.html", "ライティング語数"),
       ("speaking.html", "スピーキング練習"), ("guide/index.html", "解説記事")]


def page(path, title, desc, body, data_page="", ld=None, crumbs=None):
    depth = path.count("/")
    r = "../" * depth
    url = f"{BASE}/{path}".replace("/index.html", "/") if path.endswith("index.html") else f"{BASE}/{path}"
    head_extra = ""
    if C.get("adsense_client"):
        head_extra += f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(C["adsense_client"])}" crossorigin="anonymous"></script>\n'
    if C.get("ga4_id"):
        g = e(C["ga4_id"])
        head_extra += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script>\n'
                       f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{g}');</script>\n")
    if C.get("search_console_verification") and depth == 0 and path == "index.html":
        head_extra += f'<meta name="google-site-verification" content="{e(C["search_console_verification"])}">\n'
    lds = list(ld or [])
    if crumbs:
        items = [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{BASE}/{p}"} for i, (p, n) in enumerate(crumbs)]
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in lds)
    crumb_html = ""
    if crumbs:
        crumb_html = '<div class="crumb">' + " › ".join(
            (f'<a href="{r}{p}">{e(n)}</a>' if i < len(crumbs) - 1 else e(n)) for i, (p, n) in enumerate(crumbs)) + "</div>"
    nav = "".join(f'<a href="{r}{p}">{n}</a>' for p, n in NAV)
    full_title = title if title.endswith(SITE) else f"{title}｜{SITE}"
    doc = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{e(SITE)}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}assets/style.css">
{head_extra}{ld_html}</head>
<body data-page="{data_page}">
<header class="site"><div class="in"><a class="logo" href="{r}index.html">{e(SITE)}</a><nav>{nav}</nav></div></header>
<main>
{crumb_html}
{body.replace("{r}", r)}
</main>
<footer class="site"><div class="in">
<a href="{r}about.html">運営者情報</a><a href="{r}privacy.html">プライバシーポリシー・免責事項</a><a href="{r}contact.html">お問い合わせ</a>
<p>本サイトは個人が運営する非公式の学習ツールで、IELTSの運営団体とは関係ありません。IELTSはブリティッシュ・カウンシル、IDP、ケンブリッジ大学英語検定機構の登録商標です。</p>
<p>&copy; {datetime.date.today().year} {e(SITE)}</p>
</div></footer>
<script src="{r}assets/app.js" defer></script>
</body>
</html>
"""
    dest = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w", encoding="utf-8").write(doc)
    return path


PAGES = []


def add(*a, **k):
    PAGES.append(page(*a, **k))


def app_ld(name, desc, path):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": desc,
            "url": f"{BASE}/{path}", "applicationCategory": "EducationalApplication", "operatingSystem": "Any",
            "inLanguage": "ja", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}


def article_ld(title, desc, path):
    return {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
            "inLanguage": "ja", "dateModified": TODAY, "mainEntityOfPage": f"{BASE}/{path}",
            "author": {"@type": "Person", "name": C["owner_name"]}}


SOURCE_NOTE = ('<p class="small">出典: IELTS公式サイト「IELTS scoring in detail」（ielts.org）、IDPの公開する換算表。'
               '素点とバンドの対応は公式が示す平均的な目安で、試験の回によって少し前後します。</p>')

# ---------------- トップ（バンドスコア計算） ----------------
FAQ = [
    ("IELTSのオーバーオールはどう計算しますか？",
     "4技能のバンドの平均を0.5刻みに丸めます。平均の端数が.25なら次の.5へ、.75なら次の整数へ切り上げます。例えば6.5・6.5・5.0・7.0なら平均6.25でオーバーオール6.5です。"),
    ("リスニングで30問正解するとバンドはいくつですか？",
     "公式が示す平均的な目安では、40問中30問正解でバンド7.0です。23問で6.0、35問で8.0が目安です。"),
    ("アカデミックとジェネラルでリーディングの換算は違いますか？",
     "違います。ジェネラル・トレーニングのほうが同じバンドに必要な正解数が多く、目安ではバンド6.0にアカデミックは23問、ジェネラルは30問程度が必要です。"),
]
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "inLanguage": "ja"}

add("index.html", f"IELTSバンドスコア計算ツール（素点から自動換算）｜{SITE}",
    "IELTSのリスニング・リーディングの正解数（40問中）からバンドを換算し、オーバーオールを自動計算する無料ツール。アカデミック／ジェネラル対応、四捨五入ルールも表示。",
    f"""<h1>IELTSバンドスコア計算ツール</h1>
<p class="lead">リスニングとリーディングは正解数（40問中）かバンドで、ライティングとスピーキングはバンドで入れると、オーバーオールを計算します。登録不要・無料です。</p>
<div class="card">
<div class="grid">
<div><label for="lMode">リスニング</label><select id="lMode"><option value="raw">正解数で入力</option><option value="band">バンドで入力</option></select>
<input id="lRaw" type="number" min="0" max="40" inputmode="numeric" placeholder="例: 28" value="28" style="margin-top:6px"><select id="lBand" style="margin-top:6px;display:none"></select></div>
<div><label for="rMode">リーディング</label><select id="rMode"><option value="raw">正解数で入力</option><option value="band">バンドで入力</option></select>
<input id="rRaw" type="number" min="0" max="40" inputmode="numeric" placeholder="例: 25" value="25" style="margin-top:6px"><select id="rBand" style="margin-top:6px;display:none"></select>
<select id="rType" style="margin-top:6px"><option value="academic">アカデミック</option><option value="general">ジェネラル・トレーニング</option></select></div>
<div><label for="wBand">ライティング</label><select id="wBand"></select></div>
<div><label for="sBand">スピーキング</label><select id="sBand"></select></div>
</div>
<div id="calcOut" class="result" aria-live="polite"></div>
</div>
{affiliate_box()}
<h2>ほかの無料ツール</h2>
<div class="tools">
<a href="{{r}}target.html"><strong>目標スコア逆算</strong>オーバーオール7.0に何問正解が必要か</a>
<a href="{{r}}writing.html"><strong>ライティング語数カウンター</strong>150語・250語の到達とタイマー</a>
<a href="{{r}}speaking.html"><strong>スピーキング Part 2 タイマー</strong>準備1分＋スピーチの練習</a>
<a href="{{r}}guide/band-score-table.html"><strong>換算表まとめ</strong>リスニング・リーディングの正解数とバンド</a>
</div>
<h2>よくある質問</h2>
{faq_html}
{SOURCE_NOTE}""", "calc", [site_ld, app_ld("IELTSバンドスコア計算ツール", "正解数からバンドとオーバーオールを計算", "index.html"), faq_ld])

# ---------------- 目標逆算 ----------------
add("target.html", "IELTS目標スコア逆算ツール｜オーバーオールに必要な正解数",
    "目標のオーバーオール（6.0・6.5・7.0・7.5など）と、ライティング・スピーキングの見込みから、リスニング・リーディングで必要な正解数を逆算する無料ツール。",
    f"""<h1>目標スコア逆算ツール</h1>
<p class="lead">目標のオーバーオールと、ライティング・スピーキングの見込みバンドを選ぶと、リスニングとリーディングで何問正解すればよいかの目安を出します。</p>
<div class="card"><div class="grid">
<div><label for="tTarget">目標オーバーオール</label><select id="tTarget"></select></div>
<div><label for="tW">ライティングの見込み</label><select id="tW"></select></div>
<div><label for="tS">スピーキングの見込み</label><select id="tS"></select></div>
<div><label for="tType">リーディングの種類</label><select id="tType"><option value="academic">アカデミック</option><option value="general">ジェネラル・トレーニング</option></select></div>
</div><div id="targetOut" class="result" aria-live="polite"></div></div>
{affiliate_box()}
<h2>使い方のヒント</h2>
<p>ライティングとスピーキングは本番で伸ばしにくいことが多いので、見込みは控えめに入れるのがおすすめです。逆算した正解数を、模試や過去問で毎回取れているかを確認すると、本番までに何を伸ばすかがはっきりします。</p>
<p>計算の考え方は<a href="{{r}}guide/overall-score.html">オーバーオールの計算方法</a>で説明しています。</p>
{SOURCE_NOTE}""", "target", [app_ld("IELTS目標スコア逆算ツール", "目標オーバーオールに必要な正解数を逆算", "target.html")],
    [("index.html", "ホーム"), ("target.html", "目標スコア逆算")])

# ---------------- ライティング ----------------
add("writing.html", "IELTSライティング語数カウンター（Task 1・Task 2タイマー付き）",
    "IELTSライティングの英文を貼り付けるだけで単語数を数える無料ツール。Task 1の150語、Task 2の250語に届いたかを表示し、20分・40分のタイマーも使えます。入力内容はブラウザ内だけに保存。",
    """<h1>ライティング語数カウンター</h1>
<p class="lead">英文を書くか貼り付けると、単語数を数えます。最低語数（Task 1は150語、Task 2は250語）までの残りと、時間配分の目安（20分・40分）のタイマーを表示します。</p>
<div class="card">
<div class="row"><label for="wTask" style="margin:0">課題</label><select id="wTask" style="width:auto"><option value="1">Task 1（150語・目安20分）</option><option value="2" selected>Task 2（250語・目安40分）</option></select></div>
<p style="margin:10px 0"><span class="big" id="wCount">0</span> / <span id="wGoal">250</span> 語　<span id="wMsg"></span></p>
<p class="small" id="wMeta"></p>
<textarea id="wText" spellcheck="true" placeholder="Write or paste your essay here..."></textarea>
<div class="row" style="margin-top:10px"><div class="timer" id="wTimer">40:00</div><button id="wStart">スタート</button><button class="sub" id="wReset">リセット</button><button class="sub" id="wClear">文章を消す</button></div>
<p class="small">入力した文章はこの端末のブラウザ内にだけ保存され、サーバーには送られません。</p>
</div>
{AFF}
<h2>語数の数え方について</h2>
<p>このツールは、スペースや記号で区切られた英単語のまとまりを1語として数えます。<code>don't</code> や <code>well-known</code> は1語、数字の <code>2024</code> も1語です。本番の採点で数字や略語がどう数えられるかは細かく公表されていないものもあるので、最低語数より少し多めを目安にすると安心です。</p>
<p>詳しくは<a href="{r}guide/writing-word-count.html">ライティングの語数ルール</a>へ。</p>""".replace("{AFF}", affiliate_box()), "writing",
    [app_ld("IELTSライティング語数カウンター", "英文の単語数を数えて最低語数の到達を表示", "writing.html")],
    [("index.html", "ホーム"), ("writing.html", "ライティング語数カウンター")])

# ---------------- スピーキング ----------------
add("speaking.html", "IELTSスピーキング Part 2 練習タイマー（お題付き）",
    "IELTSスピーキングPart 2の練習用タイマー。準備1分のあと話す時間を計り、終わるとお知らせ音が鳴ります。練習用のお題（cue card）もランダムに表示。",
    """<h1>スピーキング Part 2 練習タイマー</h1>
<p class="lead">Part 2では、お題カードを見て1分間準備し、そのあと1〜2分話します。このタイマーで本番と同じ流れを練習できます。お題は練習用のオリジナルです。</p>
<div class="card">
<h3 id="cueTitle" style="margin-top:0"></h3><p id="cuePoints"></p>
<button class="sub" id="sNew">別のお題</button>
</div>
<div class="card">
<div class="row"><label for="sTalk" style="margin:0">話す時間</label><select id="sTalk" style="width:auto"><option value="120" selected>2分</option><option value="90">1分30秒</option><option value="60">1分</option></select></div>
<p class="small" id="sPhase" style="text-align:center;margin-bottom:0">待機中</p>
<div class="timer" id="sTimer">1:00</div>
<div class="row" style="justify-content:center"><button id="sStart">スタート</button><button class="sub" id="sSkip">準備を終えて話す</button><button class="sub" id="sReset">リセット</button></div>
<p class="small">スマホの録音アプリで自分の声を録って聞き返すと、言葉に詰まった所や同じ表現のくり返しに気づきやすくなります。</p>
</div>
{AFF}
<p><a href="{r}guide/speaking-part2.html">Part 2の流れとコツ</a>も読んでみてください。</p>""".replace("{AFF}", affiliate_box()), "speaking",
    [app_ld("IELTSスピーキングPart 2練習タイマー", "準備1分と話す時間を計るタイマー", "speaking.html")],
    [("index.html", "ホーム"), ("speaking.html", "スピーキング Part 2 タイマー")])

# ---------------- 解説記事 ----------------
GUIDES = []


def guide(slug, title, desc, body):
    path = f"guide/{slug}.html"
    GUIDES.append((path, title, desc))
    add(path, title, desc, f"<article><h1>{e(title)}</h1><p class=\"small\">更新日: {TODAY}</p>{body}{affiliate_box()}</article>",
        "", [article_ld(title, desc, path)], [("index.html", "ホーム"), ("guide/index.html", "解説記事"), (path, title)])


guide("band-score-table", "IELTSリスニング・リーディング換算表（正解数とバンドの目安）",
      "IELTSのリスニング、アカデミック・リーディング、ジェネラル・リーディングで、40問中何問正解すればバンド5.0〜9.0になるかの目安を一覧にしました。",
      f"""<p>IELTSのリスニングとリーディングは、どちらも40問で、正解数（素点）がバンドスコアに換算されます。ここでは公式が示す平均的な目安をまとめました。<a href="{{r}}index.html">計算ツール</a>に正解数を入れると、この表に沿って自動で換算できます。</p>
<h2>公式が示す目安</h2>
<p>IELTS公式サイトでは、例として次の正解数が示されています。</p>
<table><tr><th>バンド</th><th>リスニング</th><th>アカデミック・リーディング</th><th>ジェネラル・リーディング</th></tr>
<tr><td>5.0</td><td>16</td><td>15</td><td>23</td></tr>
<tr><td>6.0</td><td>23</td><td>23</td><td>30</td></tr>
<tr><td>7.0</td><td>30</td><td>30</td><td>35</td></tr>
<tr><td>8.0</td><td>35</td><td>35</td><td>（例なし）</td></tr></table>
<p class="small">ジェネラル・リーディングは公式の例では「15問でバンド4、23問で5、30問で6、35問で7」です。下の詳しい表はIDPが公開している表に合わせており、7.0の境目など一部が公式の例と1問ずれます。</p>
<h2>リスニングの換算表</h2>{table_html("listening")}
<h2>アカデミック・リーディングの換算表</h2>{table_html("academic")}
<h2>ジェネラル・トレーニング・リーディングの換算表</h2>{table_html("general")}
<h2>注意点</h2>
<p>換算の境目は試験の回ごとに少し調整されるため、この表はあくまで目安です。過去問や模試で目標バンドの境目ぎりぎりなら、本番では1〜2問の余裕を持てるように準備すると安心です。</p>
{SOURCE_NOTE}""")

guide("overall-score", "IELTSオーバーオールの計算方法（.25と.75の切り上げルール）",
      "IELTSのオーバーオールは4技能の平均を0.5刻みに丸めて決まります。.25と.75で切り上がるルールを、公式の計算例とあわせてわかりやすく説明します。",
      """<p>オーバーオール（総合バンド）は、リスニング・リーディング・ライティング・スピーキングの4つのバンドを平均し、0.5刻みに丸めたものです。</p>
<h2>丸め方のルール</h2>
<ul><li>平均の端数が <strong>.25</strong> のときは、次の <strong>.5</strong> に切り上げ</li>
<li>平均の端数が <strong>.75</strong> のときは、次の <strong>整数</strong> に切り上げ</li>
<li>それ以外は一番近い0.5刻みに丸める（例: .125 は切り下げ、.375 は .5 へ）</li></ul>
<h2>公式の計算例</h2>
<table><tr><th>L</th><th>R</th><th>W</th><th>S</th><th>平均</th><th>オーバーオール</th></tr>
<tr><td>6.5</td><td>6.5</td><td>5.0</td><td>7.0</td><td>6.25</td><td>6.5</td></tr>
<tr><td>4.0</td><td>3.5</td><td>4.0</td><td>4.0</td><td>3.875</td><td>4.0</td></tr>
<tr><td>6.5</td><td>6.5</td><td>5.5</td><td>6.0</td><td>6.125</td><td>6.0</td></tr></table>
<h2>目標から逆算すると</h2>
<p>.25が切り上がるので、目標オーバーオールから0.25を引いた平均があれば届きます。たとえばオーバーオール7.0なら、平均6.75、つまり4技能の合計27.0が必要です。ライティング6.0・スピーキング6.5なら、リスニングとリーディングで合計14.5（例: 7.5と7.0）が必要です。</p>
<p>自分の数字で試すには<a href="{r}target.html">目標スコア逆算ツール</a>を使ってください。</p>
<p class="small">出典: IELTS公式サイト「IELTS scoring in detail」（ielts.org）。</p>""")

guide("writing-word-count", "IELTSライティングの語数ルールと時間配分",
      "IELTSライティングはTask 1が150語以上、Task 2が250語以上。試験時間60分の配分の目安と、語数が足りないときの注意点をまとめました。",
      """<p>IELTSのライティングは60分で2つの課題に答えます。それぞれに最低語数があります。</p>
<table><tr><th>課題</th><th>最低語数</th><th>時間の目安</th></tr>
<tr><td>Task 1</td><td>150語</td><td>約20分</td></tr>
<tr><td>Task 2</td><td>250語</td><td>約40分</td></tr></table>
<h2>語数が足りないと</h2>
<p>最低語数に届かない答案は、課題に十分答えていないと評価されやすく、不利になるとされています。一方で、長く書けば点が上がるわけではありません。Task 2なら260〜300語くらいで、内容と構成を整える練習をするのが現実的です。</p>
<h2>時間配分のコツ</h2>
<ul><li>先にTask 2を書く人もいる（語数も時間も多く、後回しにすると時間切れになりやすいため）</li>
<li>最初の3〜5分で段落ごとの主張を決めておく</li>
<li>最後の3分は見直し用に残す（三単現のs、冠詞、時制）</li></ul>
<p><a href="{r}writing.html">語数カウンター</a>には20分・40分のタイマーが付いているので、本番と同じ時間で練習できます。</p>""")

guide("speaking-part2", "IELTSスピーキング Part 2の流れと練習のコツ",
      "IELTSスピーキングPart 2（ロングターン）は、お題カードを見て1分準備し、1〜2分話します。流れと、話が止まらないための練習方法をまとめました。",
      """<p>Part 2では、試験官からお題カード（cue card）と紙・鉛筆を渡され、<strong>1分間</strong>準備したあと、<strong>1〜2分</strong>話します。話し終えると、同じテーマについて短い質問をされることがあります。</p>
<h2>1分の準備でやること</h2>
<ul><li>カードの4つの項目ごとに、キーワードを1〜2語だけメモする</li>
<li>最後の項目（and explain why...）に一番時間を使う話題を決める</li>
<li>文章を書こうとしない（1分では間に合わない）</li></ul>
<h2>話が止まらないための練習</h2>
<ul><li>毎回タイマーで2分話し切る練習をする</li>
<li>録音して聞き返し、詰まった所の言い回しを3つずつ準備する</li>
<li>「本・場所・人・物・出来事」など、使い回せる体験談をいくつか用意しておく</li></ul>
<p><a href="{r}speaking.html">Part 2練習タイマー</a>では、練習用のお題を出して、準備1分と話す時間を計れます。</p>""")

add("guide/index.html", "IELTS解説記事の一覧", "IELTSの換算表、オーバーオールの計算方法、ライティングの語数、スピーキングPart 2の解説記事の一覧です。",
    "<h1>解説記事</h1>" + "".join(f'<div class="card"><a href="{{r}}{p}"><strong>{e(t)}</strong></a><p class="small">{e(d)}</p></div>' for p, t, d in GUIDES),
    "", None, [("index.html", "ホーム"), ("guide/index.html", "解説記事")])

# ---------------- 運営者情報・ポリシー・問い合わせ ----------------
add("about.html", "運営者情報", f"{SITE}の運営者情報とサイトの目的です。",
    f"""<h1>運営者情報</h1>
<table style="text-align:left"><tr><th>サイト名</th><td style="text-align:left">{e(SITE)}</td></tr>
<tr><th>運営者</th><td style="text-align:left">{e(C["owner_name"])}</td></tr>
<tr><th>URL</th><td style="text-align:left">{BASE}/</td></tr>
<tr><th>お問い合わせ</th><td style="text-align:left"><a href="{{r}}contact.html">お問い合わせページ</a></td></tr></table>
<h2>サイトの目的</h2>
<p>IELTSを勉強している人が、模試や過去問の結果からすぐにバンドを確かめたり、目標までの距離をつかんだりできるように、無料のツールと解説をまとめています。運営者自身もIELTSのスコアアップに取り組んでいます。</p>
<p>本サイトは個人が運営する非公式のサイトで、IELTSの運営団体とは関係ありません。正式な試験情報は必ずIELTS公式サイトで確認してください。</p>""",
    "", None, [("index.html", "ホーム"), ("about.html", "運営者情報")])

contact_body = "<h1>お問い合わせ</h1>"
if C.get("contact_url"):
    contact_body += f'<p>ご意見・不具合のご報告は、<a href="{e(C["contact_url"])}" target="_blank" rel="noopener">お問い合わせフォーム</a>からお送りください。</p>'
elif C.get("contact_email"):
    contact_body += f'<p>ご意見・不具合のご報告は、次のメールアドレスまでお送りください。</p><p>{e(C["contact_email"]).replace("@", " [at] ")}</p><p class="small">［at］を@に置き換えてください。</p>'
else:
    contact_body += "<p>お問い合わせ窓口は準備中です。</p>"
contact_body += "<p class=\"small\">返信までお時間をいただく場合があります。個別の学習相談にはお答えできないことがあります。</p>"
add("contact.html", "お問い合わせ", f"{SITE}へのお問い合わせ方法です。", contact_body, "", None,
    [("index.html", "ホーム"), ("contact.html", "お問い合わせ")])

add("privacy.html", "プライバシーポリシー・免責事項", f"{SITE}のプライバシーポリシー、広告の配信、アクセス解析、免責事項について。",
    f"""<h1>プライバシーポリシー・免責事項</h1>
<h2>広告の配信について</h2>
<p>当サイトでは、第三者配信の広告サービス（Google アドセンス）を利用する場合があります。広告配信事業者は、ユーザーの興味に応じた広告を表示するためにCookie（クッキー）を使用することがあります。Cookieを使うことで、当サイトや他のサイトへのアクセス情報に基づいて広告が配信されます。</p>
<p>Googleによる広告でのCookieの使い方は<a href="https://policies.google.com/technologies/ads" target="_blank" rel="noopener">広告 – ポリシーと規約 – Google</a>をご覧ください。パーソナライズ広告は<a href="https://adssettings.google.com/" target="_blank" rel="noopener">広告設定</a>で無効にできます。</p>
<h2>アフィリエイトについて</h2>
<p>当サイトは、A8.netなどのアフィリエイトプログラムに参加する場合があります。アフィリエイトリンクを含む箇所には「PR」または「広告を含みます」と表示します。リンク先での購入・申し込みに関するお問い合わせは、各サービスの運営会社へお願いします。</p>
<h2>アクセス解析について</h2>
<p>当サイトでは、サイトの改善のためにGoogleアナリティクスを利用する場合があります。データの収集にCookieを使いますが、個人を特定する情報は含みません。収集はブラウザの設定でCookieを無効にすることで拒否できます。詳しくは<a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">Googleのポリシーと規約</a>をご覧ください。</p>
<h2>入力内容の取り扱い</h2>
<p>計算ツールやライティング語数カウンターに入力した内容は、お使いのブラウザ内だけで処理・保存され、当サイトのサーバーには送信されません。</p>
<h2>免責事項</h2>
<p>当サイトの換算・計算結果は、IELTS公式が示す目安などをもとにした参考値で、実際の試験結果を保証するものではありません。当サイトの情報を利用したことで生じた損害について、運営者は責任を負いかねます。リンク先の外部サイトの内容についても責任を負いません。</p>
<h2>著作権</h2>
<p>当サイトの文章・プログラムの無断転載はご遠慮ください。</p>
<h2>改定</h2>
<p>本ポリシーは必要に応じて見直し、このページで更新します。</p>
<p class="small">制定日: {TODAY}　運営者: {e(C["owner_name"])}</p>""", "", None,
    [("index.html", "ホーム"), ("privacy.html", "プライバシーポリシー")])

# ---------------- 404・アセット・sitemap ----------------
add("404.html", "ページが見つかりません", "お探しのページは見つかりませんでした。",
    '<h1>ページが見つかりません</h1><p><a href="{r}index.html">トップページ（バンドスコア計算）</a>へ戻る</p>')


def write(name, text):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)


src_assets = os.path.join(ROOT, "assets")
dst_assets = os.path.join(OUT, "assets")
os.makedirs(dst_assets, exist_ok=True)
for f in os.listdir(src_assets):
    shutil.copy(os.path.join(src_assets, f), os.path.join(dst_assets, f))

urls = [p for p in PAGES if p != "404.html"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in urls:
    loc = f"{BASE}/{p}"
    if p.endswith("index.html"):
        loc = loc[: -len("index.html")]
    sm.append(f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
write(".nojekyll", "")
if C.get("search_console_file"):
    write(C["search_console_file"], f"google-site-verification: {C['search_console_file']}")
if C.get("adsense_client"):
    pub = C["adsense_client"].replace("ca-pub-", "pub-")
    write("ads.txt", f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n")
print(f"built {len(PAGES)} pages -> {OUT}")
