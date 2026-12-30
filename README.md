# RYX-KOKURYU OS — Open Edition

Pain in. Product out. 完成までが仕事。

情報・経験・感性・判断を、使える成果物へ変える日本語のAI作業フレームです。人間が目的と最終判断を持ち、本体1つと8つの専門領域で制作・分析・実務を進めます。

**R3.2 対応版（3.2.0-open.2）**　2026年12月30日

利用者が目的と最終判断を担い、AIが根拠・反証・選択肢を整理します。個人設定や実際の案件記録は含みません。

## 音楽制作の更新　RYX MUSIC 3.5

[曲名・作詞と和洋の様式](skills/ryx-music/references/song-style.md) ／ [声とメロディーの設計](skills/ryx-music/references/listen-to-lyrics.md)

曲名は短く、歌の核になる一行から声質と旋律を一緒に選びます。性別やジャンルで声を固定せず、利用者の指定を優先します。参考曲では音楽・歌詞・声の変化を同じ時刻で聴き比べます。昭和の楽曲を今ならどう聴かせるか、原曲・リマスター・リミックスを比べる手順も収録しました。

手元の音源を調べる場合は、リポジトリのルートで次のコマンドを実行できます。[音源情報](scripts/probe_audio.py)には ffprobe、[試聴区間の候補](scripts/listening_map.py)には ffmpeg と ffprobe が必要です。これらは別途用意してください。スクリプトは音源を外部に送信しません。

```sh
python3 scripts/probe_audio.py "sample.wav"
python3 scripts/listening_map.py "sample.wav"
```

実際のファイル名に置き換えてください。結果の時刻は秒単位です。無音区間が曲中の休止である場合や、曲間に無音がない場合があります。歌詞や声は実際の試聴で確認してください。

## R3.2の主な手順

- **共通**　使用した版、根拠と反証、納品条件を記録し、前後の比較で改善を確かめます。
- **競馬**　[TENSEI](skills/ryx-racing/SKILL.md)で基本7頭を比較します。WIN5は各レースの勝者候補と点数を別に決めます。原案・独立案・融合案の結果と判断を分けます。
- **音楽**　[WORLD TO SONG 2.0](skills/ryx-music/references/world-to-song.md)は6シリーズの一つです。[音楽制作](skills/ryx-music/SKILL.md)では単発・週次とも指定がなければSuno、Mureka、ACE Musicの順に英語入力を3本作ります。過去作との比較は8項目です。
- **画像**　[画像制作](skills/ryx-visual/SKILL.md)では4K PNGを標準に、個別指定を優先します。人物・表記の維持と構図の違いを点検します。
- **AI**　[CatAI](skills/ryx-ai/SKILL.md)の7機能で調査から改善までの手順を整理します。各機能は利用先で実行するためのガイドです。

## 最初に読む

- [1本で読む全文Markdown](RYX-KOKURYU-OS.md)
- [本体スキル](skills/ryx-os/SKILL.md)
- [MIT License](LICENSE)

## 使い方

1. このリポジトリをダウンロードするか、全文Markdownを取得します。
2. AIへ「このフレームを今回の作業に適用し、最初にryx-osを読んで、主領域を1つ選んで進めて」と依頼します。
3. 目的、完成物、期限、利用可能な情報源、許可する操作を伝えます。

スキル読込に対応した環境では、利用先が指定する場所へskills配下の各フォルダを配置してください。配置先・検出方式は利用先の仕様に従います。このリポジトリだけでアカウント接続・API実行・自動投稿は始まりません。

作業場の入口として使う場合の参照例です。既存ルールを上書きせず、パスは配置先に合わせてください。

```markdown
この作業場でRYX-KOKURYU OSを使う依頼は、最初にskills/ryx-os/SKILL.mdを読む。
MAIN DOMAINを原則1つ選び、必要最小限のSUPPORT DOMAINを加える。
事実・解釈・未確認を分け、GO / PIVOT / NOと解除条件付きHOLDを使う。
完成物または次の行動まで落とし、目的と最終判断は利用者が持つ。
利用先のシステム・安全・権限・開発者・組織・具体的な作業場規則を優先する。
```

## 8領域

| 領域 | 完成物の例 |
|---|---|
| RACING | 指定情報源での競馬分析、7役、WIN5、回顧 |
| MUSIC | 曲の設計、歌詞、Suno・Mureka・ACE Music入力、実音源基準の字幕MV |
| VISUAL | 画像、ジャケット、LINEスタンプと検品 |
| PUBLISH | YouTube概要欄、SNS投稿案、ブログ紹介文 |
| WEB | 原本を保全したサイト改修と検証 |
| WORK | 文書、議事録、担当・期限、依頼範囲での読み取り監視 |
| KNOWLEDGE | 調査、Markdownノート、活動レビュー |
| AI | Pain起点のツール・スキル・実装改善 |

依頼例：「新曲の歌詞とSUNO入力を作って」「このCSVを集計して文書にして」「netkeiba限定で全馬を比較して」「今週の活動を根拠付きでレビューして」。実データや対応ツールがない工程は、その不足と解除条件を示します。

## 競馬の回顧を集計する

[集計プログラム](scripts/review_causes.py)はローカルで動きます。次の架空例では勝ち馬を選べましたが、先行馬の残り方を読み違えています。公開リポジトリには実際の記録を追加せず、手元のファイルに保存してください。

```json
[
  {"case_id":"EX-01","revision":"v2","target":"winner","outcome":"hit","evidence":"予想2／結果1"},
  {"case_id":"EX-01","revision":"v2","target":"front_place","outcome":"miss","cause":"pace","evidence":"予想2／結果1／通過順位"}
]
```

上の配列を `reviews.json` として保存し、リポジトリのルートで実行します。

```sh
python3 scripts/review_causes.py < reviews.json
```

| 項目 | 記入する内容 |
|---|---|
| `case_id`・`revision` | 開催日・場・レース番号などの識別子と、発走前に確定した最終版。実券は券種も識別子に含め、WIN5は対象セット単位で記録 |
| `target` | 勝者選抜 `winner`、先行馬の2・3着残り `front_place`、実購入券 `ticket`、WIN5全対象の勝者包含 `win5` |
| `outcome` | 事前条件を満たした場合は `hit`、外れた場合は `miss`、判定保留は `pending` |
| `cause` | `miss` の場合だけ主因を1件記入。資料 `data`、条件 `condition`、展開 `pace`、位置 `position`、持続力 `stamina`、選抜 `selection`、買い目 `ticket`、実行 `execution`、その他 `other`、未特定 `unknown` |
| `evidence` | 予想・結果や、不足資料を記録した箇所への参照 |

事前に評価した対象だけを記録します。集計結果は対象ごとの総数・成功・不成功・保留・主因別件数です。版が違っても同じ案件と対象の重複はエラーになります。プログラムは根拠資料の内容や事前性を判定しません。

## ソースと再生成

編集原本はskills配下です。Python 3.10以上の標準ライブラリで全文Markdown・マニフェストを再生成し、参照先と収録範囲を検証できます。

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests
```

[検証範囲](VALIDATION.md)を確認してください。スキル形式・リンク・収録の検証は、実サービスの動作・将来の成果・競馬の的中や利益を保証しません。

## ライセンスと貢献

本リポジトリのスキル本文・文書・スクリプトは[MITライセンス](LICENSE)です。著作権表示とライセンス表示を保持して、商用利用・改変・再配布ができます。条件の原文はLICENSEを参照してください。

外部記事・第三者の画像・音源・商標権・外部サービスの利用権は配布に含みません。[NOTICE](NOTICE.md)と[貢献方法](CONTRIBUTING.md)も参照してください。

利用者自身の個人設定やメール、業務情報、APIキーを追加する場合は公開ファイルへ混ぜず、利用先の権限と情報源の境界を守ってください。RYUKOKU MIKOTO NEXUSへの再帰・同期は行いません。
