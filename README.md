# modeling

3Dモデル（STL）を Blender のヘッドレス Python で検査・修正する作業場。

- **[PLAYBOOK.md](PLAYBOOK.md)** — 汎用の知見。**作業を始める前にまずこれを読む**
  （ブーリアンの癖、メッシュ検査のレシピ、FDMの設計限界、Cherry MX寸法）
- `lib/helpers.py` — 共通関数
- `projects/<名前>/` — 案件ごと。`NOTES.md` に寸法と経緯、`stl/` `scripts/` `blend/` `renders/`

## 適用できる条件

数値は、次の環境での試し刷りと検証から得たもの。

| 項目 | 条件 |
|---|---|
| プリンタ | Bambu Lab X2D（FDM、造形範囲 256×256×260 mm） |
| ノズル | 0.4 mm。0.2 mm ノズルの値は目安 |
| 層の厚さ | 主に 0.08〜0.2 mm |
| 材料 | 主に PLA。ASA は「ASA（FDM）で分かった限界」の節だけ |
| スライサー | Bambu Studio 2.9 系 |
| Blender | 5.2 LTS（ブーリアンの挙動は版によって変わる） |
| OS | macOS。コマンドのパスは macOS の標準の場所 |

- **そのまま使いやすいもの：** メッシュ検査の手順、干渉チェックの考え方、設計の進め方。
- **条件が違えば試し刷りで確かめ直すもの：** はめ合いのすき間、オーバーハングの角度、細部の最小寸法、
  ヒンジの厚さ、反り。機種・ノズル・材料・層の厚さで変わる。
- 光造形（SLA）や粉末方式（SLS）は対象外。
- 少ない試作から得た値が多く、強度や安全を保証するものではない。「未検証」と書いた項目は実物で確かめていない。

## 公開範囲

公開しているのは汎用の知見と共通の道具だけ。案件（`projects/` など）は `.gitignore` で外してある。
`PLAYBOOK.md` の案件名やそのスクリプトへの参照は、手元にだけあるもの。

## ライセンス

MIT License（[LICENSE](LICENSE)）。

## 実行

```bash
cd projects/<名前>/scripts
/Applications/Blender.app/Contents/MacOS/Blender -b --python <script>.py
```
