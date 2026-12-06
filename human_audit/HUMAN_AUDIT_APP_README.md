# Blinded human geometry audit app (Singapore attachment cases)

This app is an instrument for an independent, blinded human classification of the 188 attachment cases that were
audited earlier by a single AI rater (Devin) using OSM-only panels. It is not part of the scientific analysis.

## Launch

Requirements: Python 3.9+ and Flask (`pip install flask`). No internet connection, cloud service or login is needed.

```
cd street-hail-taxi/human_audit/human_geometry_audit_app
python app.py
```

The app prints `Human geometry audit: http://127.0.0.1:8765`. Open that address in a browser. Use `--port` to change the port. The app has no login, so it listens only on loopback addresses (127.0.0.1, localhost, ::1) and rejects saves from other sites.

## 評価者への説明（アプリの表示と同じ文言）

アプリの表示はすべて日本語です。判定とカテゴリのコード（VALID など）は、解析との対応を保つため英語のまま表示します。

- 症例は1件ずつ、`Case 001`〜`Case 188` として固定のランダム順（seed 20261206、毎回同じ順）で表示されます。
- 各症例には、保存済みの OpenStreetMap スナップショット（2026-11-15）から描いた地図が2枚あります。
  - 50 m 範囲：以前の監査パネルと同じ範囲・同じ描画コード（症例を識別できる見出しは削除）。
  - 200 m の周辺：点線の四角が 50 m 範囲です。
- どちらの地図にも縮尺バーと方位記号があります。地図をクリックすると拡大します。凡例はページ上にあります。

問い：緑の丸（歩行ネットワークのノード）にいる歩行者が、マゼンタの接続線を通って、オレンジの候補道路に立ち、タクシーを拾う（流し乗車）ことは妥当に可能ですか？

- 判定（必須）：`VALID`（妥当）、`INVALID`（妥当でない）、`UNCERTAIN`（判断できない）
- `INVALID` の場合は、主な失敗カテゴリを1つ選びます（必須）。
  - `CROSS_BARRIER`：接続線が物理的な障壁（別の道路、フェンス・壁、水域、鉄道、建物）を横切っている。
  - `OPPOSITE_CARRIAGEWAY`：接続線が、同じ道路または並行する道路の別の車道（中央分離帯のある道路の反対車線、側道、本線と側道の間など）に達している。
  - `GRADE_SEPARATED`：両端が異なる高さにある（橋、地下道、トンネル、屋内または高架の歩行路）。
  - `NON_PEDESTRIAN`：接続線が歩行者の通れない道を使っている（高速道路、歩道のない連絡路、私有の通路）。
  - `NON_HAIL_FEASIBLE`：候補道路そのものが、流し乗車のできる場所ではない。
  - `EXCESSIVE_OFFSET`：接続点が候補道路から離れすぎていて、その道路に立っているとはみなせない。
  - `OTHER`：その他の理由（説明欄に記入）。
- `OTHER` の場合は、説明欄に短い説明が必須です。メモは任意です。
- 地図から判断できない場合は `UNCERTAIN` を選んでください。`UNCERTAIN` を後で別の判定に置き換えることはありません。

## What the reviewer sees (English reference translation)

One case at a time, labelled `Case 001` to `Case 188` in a fixed random order (seed 20261206; the same order every session).
Each case shows two map panels drawn from the cached OpenStreetMap snapshot (2026-11-15): a 50 m window (the same window and
drawing code as the earlier audit panels, without their label-bearing titles) and a 200 m context window (the dotted square
marks the 50 m window). Both panels have a scale bar and a north arrow.

Question (reference translation of the Japanese question above): can a pedestrian at the green walk-network node plausibly
stand on the orange candidate road and hail a taxi (street hail), using the magenta attachment?

- `VALID`, `INVALID` or `UNCERTAIN` (required).
- If `INVALID`: one primary failure category (required):
  - `CROSS_BARRIER`: the attachment crosses a physical barrier (another street, fence/wall, water, rail, building).
  - `OPPOSITE_CARRIAGEWAY`: the attachment reaches another carriageway of the same or a parallel road (opposite carriageway of a divided road, slip road, frontage road, or main road versus its side road).
  - `GRADE_SEPARATED`: the two ends are on different levels (bridge, underpass, tunnel, indoor/elevated walkway).
  - `NON_PEDESTRIAN`: the attachment uses a way a pedestrian cannot use (expressway, slip road without footway, private access).
  - `NON_HAIL_FEASIBLE`: the candidate road itself is not a place where a street hail could be made.
  - `EXCESSIVE_OFFSET`: the attachment point is too far from the candidate road to represent standing on it.
  - `OTHER`: another reason (explain in the text box).
- `OTHER` requires a short explanation. Optional note.

## Navigation and storage

- 「前へ」（Previous）、「保存して次へ」（Save and Next）、「保存して未回答の症例へ」（Save and jump to unanswered）、「保存せずに次へ」（Skip）、ヘッダーの「未回答の症例へ移動」（Jump to unanswered）。
- The only progress indicator is 「188件中 X件完了」 (X of 188 completed). No totals, percentages or agreement statistics are shown.
- You can stop at any time and resume later, also after a browser or computer restart: the app reopens at the first unanswered case.
- Earlier answers can be changed. Every save is a new revision in an append-only SQLite history (`state/human_audit.sqlite3`);
  UPDATE and DELETE on the history table are blocked by triggers.
- After every save the app writes `../outputs/human_audit_responses.csv`, `../outputs/human_audit_response_history.csv` and
  `../outputs/human_audit_metadata.json`. `/export.csv` and `/export.json` download the same final responses.
- Automatically recorded: case ID, display order, UTC timestamps (first and final), seconds on the case (since it was last opened
  in the same browser session), a browser session identifier (random cookie), and the artifact revision of the case panels.

## After all 188 cases

The app shows 「監査完了（Audit complete）」. It never reveals earlier labels. The comparison is a separate command, run by the study team:

```
cd street-hail-taxi
python analysis/compare_human_vs_devin_geometry_audit.py
```

It refuses to run until all 188 cases have a final judgment, then writes `state/AUDIT_LOCKED.json` (the app then rejects
further changes) and writes `human_audit/comparison/`. Pre-specified metrics are in `HUMAN_AUDIT_PREREGISTRATION.md`.

## Files

| Path | Content |
|---|---|
| `human_geometry_audit_app/app.py` | Flask app |
| `human_geometry_audit_app/cases/cases.json` | neutral case list (display order, label, panel files, artifact revision) |
| `human_geometry_audit_app/cases/panels/` | 376 PNG panels named only by display order |
| `build_human_audit_cases.py` | builds panels, manifest, randomization (study team only) |
| `audit_human_app.py` | integrity and blinding audits (study team only) |
| `HUMAN_AUDIT_CASE_MANIFEST.csv`, `HUMAN_AUDIT_RANDOMIZATION.csv` | mapping to canonical case IDs and hashes; not served by the app |

The reviewer should use only the browser and should not open the repository files: the manifest and randomization files map
blinded cases to canonical IDs, and the earlier labels are in `sg_gate25/`.
