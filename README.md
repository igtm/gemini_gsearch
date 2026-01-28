# gsearch

`gsearch` は、Google Gemini の **Google Search Retrieval (Grounding)** 機能を活用した、軽量で高速な Python 製 CLI ツールです。

## 特徴

- **最新情報へのアクセス**: `google_search` ツールを標準で利用し、為替レートやニュース、天気などのリアルタイム情報を取得して回答します。
- **軽量・高速**: 余分な依存関係を排除し、`uv` による高速な実行と管理を実現しています。
- **既存の認証を流用**: 公式の Gemini CLI (`gemini`) が使用する認証情報を再利用するため、追加のログイン作業なしですぐに使えます。
- **ストリーミング対応**: 生成されるテキストをリアルタイムに出力します。

## 動作要件

- Python 3.13 以上
- [uv](https://github.com/astral-sh/uv)
- 公式 Gemini CLI (`gemini`) でログイン済みであること
  - `~/.gemini/oauth_creds.json` が存在する必要があります。

## インストール

### GitHub から直接インストール (推奨)

[uv](https://github.com/astral-sh/uv) がインストールされている環境であれば、以下のコマンドで直接インストールしてツールとして利用できます。

```bash
uv tool install git+https://github.com/igtm/gemini_gsearch.git
```

### ローカルからインストール

リポジトリをクローンして手動でインストールする場合：

```bash
uv tool install .
```

## 使い方

### 基本的な検索

```bash
gsearch "現在のドル円の為替レートを教えて"
```

### オプション

- `--no-stream`: ストリーミング出力を無効化し、回答が完成してから一括で表示します。
- `--model`, `-m`: 使用するモデルを指定します（デフォルト: `gemini-3-flash-preview`）。

```bash
gsearch "今日の東京の天気を教えて" --no-stream --model gemini-2.0-flash
```

## 仕組み

このツールは Google の内部的な Code Assist API (`cloudcode-pa.googleapis.com`) を直接利用しています。公式 CLI の OAuth2 トークンを読み取り、必要に応じて自動的にリフレッシュを行います。
