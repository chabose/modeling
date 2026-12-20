# modeling

3Dモデル（STL）を Blender のヘッドレス Python で検査・修正する作業場。

- **[PLAYBOOK.md](PLAYBOOK.md)** — 汎用の知見。**作業を始める前にまずこれを読む**
  （ブーリアンの癖、メッシュ検査のレシピ、FDMの設計限界、Cherry MX寸法）
- `lib/helpers.py` — 共通関数
- `projects/<名前>/` — 案件ごと。`NOTES.md` に寸法と経緯、`stl/` `scripts/` `blend/` `renders/`

## 公開範囲

公開しているのは汎用の知見と共通の道具だけ。案件（`projects/` など）は `.gitignore` で外してある。
`PLAYBOOK.md` の案件名やそのスクリプトへの参照は、手元にだけあるもの。

## 実行

```bash
cd projects/<名前>/scripts
/Applications/Blender.app/Contents/MacOS/Blender -b --python <script>.py
```
