# IELTSスコアラボ（IELTS無料ツールサイト）

日本語のIELTS学習者向け無料ツールサイト。サーバー不要の静的サイトで、維持費0円（独自ドメインを使う場合のみ年に数百〜数千円）。

## 中身
| ページ | 内容 |
|---|---|
| index.html | バンドスコア計算（正解数→バンド、オーバーオール自動計算） |
| target.html | 目標スコア逆算（目標に必要な正解数の組み合わせ） |
| writing.html | ライティング語数カウンター＋20/40分タイマー（入力はブラウザ内保存のみ） |
| speaking.html | スピーキングPart 2タイマー＋練習用お題20個 |
| guide/ | 解説記事4本（換算表、オーバーオール計算、語数ルール、Part 2） |
| about / privacy / contact | 運営者情報・プライバシーポリシー（AdSense/アフィリエイト/解析の記載）・問い合わせ |
| sitemap.xml, robots.txt, 404.html | SEOの基本 |

## 設定と生成
`config.json` を書き換えて `python3 build.py` を実行すると `docs/` が作り直されます。

| 項目 | 入れるもの |
|---|---|
| base_url | 公開URL（独自ドメインにしたら `https://あなたのドメイン`） |
| owner_name | 運営者名（ニックネーム可） |
| contact_url | GoogleフォームのURL（おすすめ）または contact_email |
| adsense_client | AdSenseの `ca-pub-…`（入れると広告タグとads.txtが自動で入る） |
| ga4_id | Googleアナリティクスの `G-…`（任意） |
| search_console_verification | Search Consoleの確認コード（任意） |
| affiliates | `[{"name":"サービス名","url":"アフィリエイトリンク","note":"一言"}]`（入れると「PR」付きの枠が自動で出る） |

## 公開（GitHub Pages・無料）
1. GitHubでリポジトリ `Claude-duet`（現在は非公開）を Settings → General → Change visibility で公開にする
2. Settings → Pages → Branch: `main` / フォルダ: `/docs`
3. `https://sei10824game-del.github.io/Claude-duet/` で公開される

## 収益化（本人の手続き）
1. 運営者名とお問い合わせ先（Googleフォーム）を config.json に入れる
2. Google Search Console に登録し、sitemap.xml を送る
3. アフィリエイト：A8.net や もしもアフィリエイト に登録 → 「IELTS」「オンライン英会話」の案件に提携申請 → 承認されたリンクを affiliates に入れる
4. AdSense：github.io のような共有ドメインでは審査が通らない報告が多いので、独自ドメインを取ってから申請 → ca-pub を adsense_client に入れて再生成
5. 解説記事を週1本ずつ増やす（自分の勉強で調べたこと・模試の結果の使い方など）

## 収益の目安（保証ではない）
- AdSense：日本の個人ブログのページRPMは200〜400円程度という報告 → 月5,000円には月12,500〜25,000PVが目安
- アフィリエイト：英会話・IELTS講座の申込1件ごとの報酬。案件ごとに違うのでASPの管理画面で確認
- 新しいサイトが検索から人を集めるまでには数か月かかることが多い
