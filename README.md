# SEO Release Diff v1.0.0

サイト改修前後の静的HTML・HTTP情報を比較し、SEO設定の変更と確認すべき点を一覧化する無料のツールです。

![ブラウザ版・架空データの実行結果](docs/ogp-ashiato-57adf3706920.png)

ブラウザ版はASHIATO参考のUI、青グラデーションヘッダー、同梱Webフォントによる表示に更新しています。比較機能・サンプル結果は従来どおりです。固定配布版v1.0.0のZIPと当時の検証資料は変更していません。ブラウザ版のフォントはSIL Open Font License 1.1に従い、[利用条件](assets/fonts/OFL.txt)をソースとは別に保管しています。

[ブラウザで試す](https://atsushi-sunaga.github.io/seo-release-diff/) ｜ [固定版v1.0.0のZIPを取得](https://raw.githubusercontent.com/atsushi-sunaga/seo-release-diff/a6fdb8c2e1bb6bb82382cd650c54dbd1fe599a1a/release.zip)

[承認済み固定版のソースと検証記録](https://github.com/atsushi-sunaga/seo-release-diff/tree/a6fdb8c2e1bb6bb82382cd650c54dbd1fe599a1a)

## 使い方
1. 上記のブラウザ版を開くか、固定版v1.0.0のZIPを取得・展開して index.html をブラウザで開きます。
2. 「架空サンプルを試す」を選択すると、重要確認3件・変更あり5件・未確認0件が表示されます。
3. 自分のページを比較する場合は、改修前後のHTMLファイルまたは capture.py で保存したJSONを読み込んでください。
4. HTMLだけを入力する場合は、相対リンク解決用のページURLを入力します。HTTP状態やX-Robots-Tagが未取得の場合は、未確認のまま扱ってください。
5. 差分をチェックし、必要に応じて表示を絞り込み、CSVを保存します。

ブラウザ内の比較処理にサーバーや外部API、会員登録は不要です。URL入力欄はリンク解決用であり、画面から取得対象のサイトへアクセスしません。

### URLから情報を取得する場合
Python 3.10以上の標準ライブラリだけで、明示指定したHTTP(S)ページを1件取得します。自分が利用権限を持つURLを指定してください。取得結果にはページ本文が含まれるため、取り扱いに注意し、機密情報や顧客データを公開しないでください。

    python3 capture.py https://example.com/ --output before.json
    # 改修後、別ファイルに保存
    python3 capture.py https://example.com/ --output after.json

上記はURL指定方法の例です。付属の架空データと同じ結果になるという意味ではありません。取得コマンドは指定先へ通信します。リダイレクトは追跡せず、認証情報を含むURL・80/443以外のポートは拒否します。既存ファイルへの上書きは行いません。

## 比較対象と制約
- HTTPステータス、Location、title、description、H1、HTML canonical、Google向けnoindex、robots設定、同一オリジン内部リンクの増減、JSON-LDの個数・構文エラー・@type集合を比較します。
- HTTP状態・ヘッダーが不足する場合、確認できる情報と未確認を区別します。
- 内部リンクは各ページと同じオリジンのa要素をパス＋クエリで比較し、重複とフラグメントは除きます。
- JSON-LDの意味・属性値・リッチリザルト適格性、HTTP Linkヘッダーのcanonical、Google選択canonical、robots.txt、実インデックス、JavaScript描画後のDOM、リダイレクト先は判定しません。
- HTMLは各4 MiB、JSONファイルは各8 MiB、HTML要素数は50,000まで。
- 重要確認は本ツール独自の確認区分です。SEO効果や順位を予測するものではありません。

## 再検証
    python3 -m unittest discover -s tests -p 'test_capture.py'
    python3 tests/test_browser.py

ブラウザ検査には開発環境のPlaywrightとChrome/Chromiumが必要です。利用者の通常操作にはPlaywrightは不要です。配布版のテストは samples/expected.json と samples/output.csv に照合します。

制作：株式会社unravel。2026年12月11日にv1.0.0をMITライセンスで一般公開しました。固定版の配布ZIP・ソース・検査結果は当時の状態を保持しており、一部文書にある「非公開」「承認待ち」は公開準備時点の記録です。

## 制作・お問い合わせ

株式会社unravelが制作した無料ツールです。サイト改修・SEO設定の検証についてご相談がある場合は、[お問い合わせはこちら](https://unravelling-the-world.co.jp/media/contact/?utm_source=github&utm_medium=tool&utm_campaign=seo_release_diff)。
