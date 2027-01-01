# 中高生のための商学入門

パン屋の一日から、経済・経営・会計のつながりを学ぶ公開教材です。

[Web版](https://ootakazuhiko.github.io/commerce-for-teens/) ・ [入門編PDF](https://ootakazuhiko.github.io/commerce-for-teens/pdf/overview.pdf) ・ [理論編PDF](https://ootakazuhiko.github.io/commerce-for-teens/pdf/theory.pdf)

| 教材 | 原稿 | 内容 |
| --- | --- | --- |
| 入門編 | [まちのパン屋から見る経済・経営・会計](docs/01-overview/index.md) | 改訂版、28ページ |
| 理論編 | [経済と企業活動の仕組み](docs/02-theory/index.md) | 初稿、６部18章、160ページ |
| 実践編 | [公開中のスーパー経営教材](https://ootakazuhiko.github.io/SuperMarket-book/) | 別リポジトリ。章の対応は [実践編案内](docs/04-practice/index.md) |

## 編集と検証

編集者は作業ブランチで Markdown と SVG を編集し、main 宛てのプルリクエストで確認します。本文は docs、構成案は [curriculum](curriculum/02-theory.md)、印刷用 CSS は templates にあります。生成先の docs/pdf と site はコミットしません。

Ubuntu 24.04、Python 3.12、Git を想定します。公開前のローカル検証例です。

```bash
sudo apt-get update
sudo apt-get install -y git python3-venv fonts-noto-cjk libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0
git clone https://github.com/ootakazuhiko/commerce-for-teens.git "$HOME/commerce-for-teens"
cd "$HOME/commerce-for-teens"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build.py
.venv/bin/python scripts/check.py
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory site
```

[ローカルのトップ](http://127.0.0.1:8000/) で本文・目次・ダウンロードを確認します。終了は Ctrl+C。既存の作業コピーでは再クローンせず、そのルートで作業します。

## 自動生成と公開

初回は管理者が [Settings → Pages](https://github.com/ootakazuhiko/commerce-for-teens/settings/pages) の Source に GitHub Actions を選びます。[Books and Pages](https://github.com/ootakazuhiko/commerce-for-teens/actions/workflows/books.yml) は main 向けPRで２冊とサイトを検証し、PDFを commerce-pdf に保存します。main への反映または main を選択した手動実行で検証後に公開します。PRの内容は公開しません。

検証失敗時は当該ページの原稿、フォントまたはリンクを修正し、同じPRで再実行します。配信だけ失敗した場合は Pages の Source と環境の許可を確認し、失敗ジョブを再実行します。公開後の回帰は原因のPRを Revert した修正PRで戻し、再公開します。履歴の強制更新は行いません。
