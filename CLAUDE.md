# modeling

3Dモデル（STL）を Blender のヘッドレス Python で検査・修正する作業場。

## 作業を始める前に

**`PLAYBOOK.md` を読む。** Blender のブーリアンの癖、メッシュ検査のレシピ、
FDM の設計限界（オーバーハング角、細部の解像度、嵌合のクリアランス）が書いてある。
同じ失敗を繰り返さないための場所。

案件固有の寸法や経緯は `projects/<名前>/NOTES.md`。

## 作業のあとに

- **汎用の知見が出たら `PLAYBOOK.md` に追記する。** ソルバの挙動、印刷で分かった限界値、
  うまくいった手順。既存の記述と食い違う結果なら、上書きせず「条件付きでこうなる」と書き分ける。
- **案件固有の判断は `projects/<名前>/NOTES.md` に残す。** 寸法だけでなく
  「なぜその値にしたか」「何を試して駄目だったか」を書く。
- 新しい案件は `projects/<名前>/` を作り、`stl/{source,intermediate,final,test}` を切る。
  `stl/source/` は受け取ったまま変更しない。

### 記録漏れの確認（Stop hook）

成果物（STL・スクリプト・図面など）を変えたのに `NOTES.md` か `PLAYBOOK.md` が更新されていないと、
終わる前に1回だけ止められる。止められたら記録するか、汎用の知見が無いことを1行で伝える。
本体は `.claude/hooks/check_knowhow.py`、登録は `.claude/settings.json`。
上のフォルダからセッションを始める場合は、そちらの設定にも同じ hook を登録する。

### 公開リポジトリ

このフォルダは公開リポジトリ。`.gitignore` は許可したものだけ載せる方式で、案件は載らない。
`PLAYBOOK.md`・`README.md`・`CLAUDE.md` は公開されるので、会社や製品の名前、個人情報、未公開の仕様、自分の環境だけの絶対パス（ホームフォルダなど）を書かない。
案件の一覧は `projects/README.md`（非公開）。

## 実行

```bash
cd projects/<名前>/scripts
/Applications/Blender.app/Contents/MacOS/Blender -b --python <script>.py -- <引数>
```

共通関数は `lib/helpers.py`。各スクリプト冒頭で
`from pathlib import Path; exec(open(Path(__file__).resolve().parents[3] / "lib/helpers.py").read())` して使う
（`projects/<名前>/scripts/` に置いた場合）。

変更したら必ず `report()` で連結成分数・非マニフォールド辺数・体積を確認する。
レンダーだけで判断しない。
