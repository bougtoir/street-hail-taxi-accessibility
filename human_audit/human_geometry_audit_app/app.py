#!/usr/bin/env python3
"""Blinded local web app for the independent human geometry audit (Singapore Gate 2.5, 188 cases).

Run:  python app.py            (serves http://127.0.0.1:8765)
The app reads only cases/cases.json (neutral case labels, panel files, artifact revisions). It has no access to
prior labels, automated flags, strata or outcome values. Responses are stored append-only in SQLite (state/)."""
import os, sys, csv, json, uuid, sqlite3, hashlib, argparse, datetime as dt
from flask import Flask, request, redirect, url_for, render_template, send_from_directory, abort, make_response, g

HERE = os.path.dirname(os.path.abspath(__file__))
JUDGMENTS = ("VALID", "INVALID", "UNCERTAIN")
CATEGORIES = ("CROSS_BARRIER", "OPPOSITE_CARRIAGEWAY", "GRADE_SEPARATED", "NON_PEDESTRIAN", "NON_HAIL_FEASIBLE", "EXCESSIVE_OFFSET", "OTHER")
# Shown to the reviewer (Japanese). CATEGORY_TEXT is the English reference translation used in the preregistration and README.
QUESTION_JA = "緑の丸（歩行ネットワークのノード）にいる歩行者が、マゼンタの接続線を通って、オレンジの候補道路に立ち、タクシーを拾う（流し乗車）ことは妥当に可能ですか？"
JUDGMENT_TEXT_JA = {"VALID": "妥当", "INVALID": "妥当でない", "UNCERTAIN": "判断できない"}
CATEGORY_TEXT_JA = {
    "CROSS_BARRIER": "接続線が物理的な障壁（別の道路、フェンス・壁、水域、鉄道、建物）を横切っている。",
    "OPPOSITE_CARRIAGEWAY": "接続線が、同じ道路または並行する道路の別の車道（中央分離帯のある道路の反対車線、側道、本線と側道の間など）に達している。",
    "GRADE_SEPARATED": "両端が異なる高さにある（橋、地下道、トンネル、屋内または高架の歩行路）。",
    "NON_PEDESTRIAN": "接続線が歩行者の通れない道を使っている（高速道路、歩道のない連絡路、私有の通路）。",
    "NON_HAIL_FEASIBLE": "候補道路そのものが、流し乗車のできる場所ではない。",
    "EXCESSIVE_OFFSET": "接続点が候補道路から離れすぎていて、その道路に立っているとはみなせない。",
    "OTHER": "その他の理由（説明欄に記入）。",
}
LOCKED_JA = "監査はロックされています。回答はもう変更できません。"
SAVE_REJECTED_JA = "別のサイトからの保存、またはセッション Cookie のない保存は受け付けません。"
CATEGORY_TEXT = {
    "CROSS_BARRIER": "The attachment crosses a physical barrier (another street, fence/wall, water, rail, building).",
    "OPPOSITE_CARRIAGEWAY": "The attachment reaches another carriageway of the same or a parallel road (opposite carriageway of a divided road, slip road, frontage road, or main road versus its side road).",
    "GRADE_SEPARATED": "The two ends are on different levels (bridge, underpass, tunnel, indoor/elevated walkway).",
    "NON_PEDESTRIAN": "The attachment uses a way a pedestrian cannot use (expressway, slip road without footway, private access).",
    "NON_HAIL_FEASIBLE": "The candidate road itself is not a place where a street hail could be made.",
    "EXCESSIVE_OFFSET": "The attachment point is too far from the candidate road to represent standing on it.",
    "OTHER": "Another reason (explain in the text box).",
}
EXPORT_FIELDS = ["case_id", "display_order", "human_judgment", "human_failure_category", "human_other_text", "human_note",
                 "timestamp_first", "timestamp_final", "revision_count", "seconds_on_case_final", "artifact_revision"]
HISTORY_FIELDS = ["revision_id", "case_id", "display_order", "judgment", "failure_category", "other_text", "note",
                  "saved_utc", "session_id", "seconds_on_case", "artifact_revision", "revision_number"]
MAX_TEXT = 1000

LOOPBACK = ("127.0.0.1", "localhost", "::1")
def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def create_app(state_dir=None, output_dir=None, cases_path=None):
    app = Flask(__name__, template_folder=f"{HERE}/templates", static_folder=f"{HERE}/static")
    state_dir = state_dir or os.environ.get("HUMAN_AUDIT_STATE_DIR", f"{HERE}/state")
    output_dir = output_dir or os.environ.get("HUMAN_AUDIT_OUTPUT_DIR", f"{HERE}/../outputs")
    cases_path = cases_path or f"{HERE}/cases/cases.json"
    os.makedirs(state_dir, exist_ok=True); os.makedirs(output_dir, exist_ok=True)
    C = json.load(open(cases_path)); cases = {c["display_order"]: c for c in C["cases"]}; N = C["n_cases"]
    assert sorted(cases) == list(range(1, N + 1))
    app.config.update(STATE_DIR=state_dir, OUTPUT_DIR=output_dir, DB=f"{state_dir}/human_audit.sqlite3", N=N, CASES=cases,
                      LOCK=f"{state_dir}/AUDIT_LOCKED.json", CASES_SHA=hashlib.sha256(open(cases_path, "rb").read()).hexdigest())

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB"]); g.db.row_factory = sqlite3.Row
        return g.db
    @app.teardown_appcontext
    def _close(_):
        d = g.pop("db", None)
        if d is not None: d.close()
    with app.app_context():
        d = db()
        d.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (session_id TEXT PRIMARY KEY, started_utc TEXT, user_agent TEXT);
        CREATE TABLE IF NOT EXISTS views (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, display_order INTEGER, opened_utc TEXT);
        CREATE TABLE IF NOT EXISTS history (revision_id INTEGER PRIMARY KEY AUTOINCREMENT, display_order INTEGER NOT NULL,
            judgment TEXT NOT NULL, failure_category TEXT, other_text TEXT, note TEXT, saved_utc TEXT NOT NULL, session_id TEXT,
            seconds_on_case REAL, artifact_revision TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS history_no_update BEFORE UPDATE ON history BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
        CREATE TRIGGER IF NOT EXISTS history_no_delete BEFORE DELETE ON history BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
        """); d.commit()

    def history_rows():
        return db().execute("SELECT * FROM history ORDER BY revision_id").fetchall()
    def final_by_case():
        out = {}
        for r in history_rows(): out.setdefault(r["display_order"], []).append(r)
        return out
    def n_done(): return db().execute("SELECT COUNT(DISTINCT display_order) FROM history").fetchone()[0]
    def first_unanswered():
        done = {r[0] for r in db().execute("SELECT DISTINCT display_order FROM history")}
        return next((i for i in range(1, N + 1) if i not in done), None)
    def locked(): return os.path.exists(app.config["LOCK"])
    def same_origin():
        if not request.cookies.get("audit_session"): return False
        if request.headers.get("Sec-Fetch-Site") in ("cross-site", "same-site"): return False
        if request.headers.get("Sec-Fetch-Site"): return True
        origin = request.headers.get("Origin")
        return origin is None or origin.rstrip("/") == request.host_url.rstrip("/")
    def session_id():
        sid = request.cookies.get("audit_session")
        if not sid or len(sid) != 32 or not all(ch in "0123456789abcdef" for ch in sid): sid = uuid.uuid4().hex
        db().execute("INSERT OR IGNORE INTO sessions VALUES (?,?,?)", (sid, now(), request.headers.get("User-Agent", "")[:300])); db().commit()
        return sid

    def export_rows():
        rows = []
        for d, revs in sorted(final_by_case().items()):
            f = revs[-1]
            rows.append({"case_id": cases[d]["case_label"], "display_order": d, "human_judgment": f["judgment"],
                         "human_failure_category": f["failure_category"] or "", "human_other_text": f["other_text"] or "", "human_note": f["note"] or "",
                         "timestamp_first": revs[0]["saved_utc"], "timestamp_final": f["saved_utc"], "revision_count": len(revs),
                         "seconds_on_case_final": "" if f["seconds_on_case"] is None else f["seconds_on_case"], "artifact_revision": f["artifact_revision"]})
        return rows
    def history_export():
        cnt = {}; out = []
        for r in history_rows():
            cnt[r["display_order"]] = cnt.get(r["display_order"], 0) + 1
            out.append({"revision_id": r["revision_id"], "case_id": cases[r["display_order"]]["case_label"], "display_order": r["display_order"],
                        "judgment": r["judgment"], "failure_category": r["failure_category"] or "", "other_text": r["other_text"] or "", "note": r["note"] or "",
                        "saved_utc": r["saved_utc"], "session_id": r["session_id"], "seconds_on_case": "" if r["seconds_on_case"] is None else r["seconds_on_case"],
                        "artifact_revision": r["artifact_revision"], "revision_number": cnt[r["display_order"]]})
        return out
    def metadata():
        n = n_done()
        return {"instrument": "blinded human geometry audit app (188 attachment cases)", "n_cases": N, "n_completed": n,
                "complete": n == N, "locked": locked(), "cases_json_sha256": app.config["CASES_SHA"],
                "n_revisions": db().execute("SELECT COUNT(*) FROM history").fetchone()[0],
                "n_sessions": db().execute("SELECT COUNT(*) FROM sessions").fetchone()[0],
                "storage": "SQLite (append-only history table with UPDATE/DELETE triggers)", "exported_utc": now()}
    def write_outputs():
        od = app.config["OUTPUT_DIR"]
        for name, fields, rows in (("human_audit_responses.csv", EXPORT_FIELDS, export_rows()), ("human_audit_response_history.csv", HISTORY_FIELDS, history_export())):
            tmp = f"{od}/.{name}.tmp"
            with open(tmp, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
            os.replace(tmp, f"{od}/{name}")
        tmp = f"{od}/.meta.tmp"
        with open(tmp, "w", encoding="utf-8") as fh: json.dump(metadata(), fh, indent=1)
        os.replace(tmp, f"{od}/human_audit_metadata.json")
    app.write_outputs = write_outputs
    app.export_on_start = lambda: None if locked() else write_outputs()

    def page(name, **kw):
        sid = kw.pop("_sid", None) or session_id()
        resp = make_response(render_template(name, n_total=N, n_done=n_done(), **kw))
        resp.set_cookie("audit_session", sid, max_age=3600 * 24 * 365, samesite="Strict", httponly=True)
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/")
    def index():
        nxt = first_unanswered()
        return redirect(url_for("complete") if nxt is None else url_for("case", d=nxt))

    @app.get("/case/<int:d>")
    def case(d):
        if d not in cases: abort(404)
        sid = session_id()
        db().execute("INSERT INTO views (session_id, display_order, opened_utc) VALUES (?,?,?)", (sid, d, now())); db().commit()
        revs = final_by_case().get(d, []); cur = revs[-1] if revs else None
        return page("case.html", c=cases[d], d=d, cur=cur, judgments=JUDGMENTS, categories=CATEGORIES, category_text=CATEGORY_TEXT_JA, judgment_text=JUDGMENT_TEXT_JA, question=QUESTION_JA, locked_text=LOCKED_JA,
                    error=request.args.get("error"), locked=locked(), has_prev=d > 1, has_next=d < N, _sid=sid)

    @app.post("/case/<int:d>")
    def save(d):
        if d not in cases: abort(404)
        if not same_origin(): return make_response(SAVE_REJECTED_JA, 403)
        if locked(): return make_response(LOCKED_JA, 409)
        f = request.form; j = f.get("judgment", ""); cat = f.get("failure_category", "") or None
        other = (f.get("other_text", "") or "").strip()[:MAX_TEXT] or None; note = (f.get("note", "") or "").strip()[:MAX_TEXT] or None
        err = None
        if j not in JUDGMENTS: err = "VALID・INVALID・UNCERTAIN のいずれかを選んでください。"
        elif j == "INVALID" and cat not in CATEGORIES: err = "INVALID の場合は、失敗カテゴリを1つ選んでください。"
        elif j == "INVALID" and cat == "OTHER" and not other: err = "OTHER の場合は、説明欄に短い説明を記入してください。"
        if err:
            return make_response(render_template("case.html", c=cases[d], d=d, cur=None, judgments=JUDGMENTS, categories=CATEGORIES, category_text=CATEGORY_TEXT_JA, judgment_text=JUDGMENT_TEXT_JA, question=QUESTION_JA, locked_text=LOCKED_JA,
                                                 error=err, locked=False, has_prev=d > 1, has_next=d < N, n_total=N, n_done=n_done(), form=f), 400)
        if j != "INVALID": cat = None; other = None
        elif cat != "OTHER": other = None
        sid = session_id()
        v = db().execute("SELECT opened_utc FROM views WHERE session_id=? AND display_order=? ORDER BY id DESC LIMIT 1", (sid, d)).fetchone()
        secs = None
        if v: secs = round((dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(v["opened_utc"])).total_seconds(), 1)
        db().execute("INSERT INTO history (display_order, judgment, failure_category, other_text, note, saved_utc, session_id, seconds_on_case, artifact_revision) VALUES (?,?,?,?,?,?,?,?,?)",
                     (d, j, cat, other, note, now(), sid, secs, cases[d]["artifact_revision"]))
        if locked():
            db().rollback(); return make_response(LOCKED_JA, 409)
        db().commit()
        write_outputs()
        if f.get("action") == "save_unanswered" or d == N:
            return redirect(url_for("index"))
        return redirect(url_for("case", d=d + 1))

    @app.get("/next-unanswered")
    def next_unanswered(): return redirect(url_for("index"))

    @app.get("/complete")
    def complete():
        if first_unanswered() is not None: return redirect(url_for("index"))
        return page("complete.html", locked=locked())

    @app.get("/panel/<int:d>/<view>")
    def panel(d, view):
        if d not in cases or view not in cases[d]["panels"]: abort(404)
        resp = send_from_directory(f"{HERE}/cases/panels", cases[d]["panels"][view], mimetype="image/png", max_age=0)
        return resp

    @app.get("/export.csv")
    def export_csv():
        import io
        buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=EXPORT_FIELDS); w.writeheader(); w.writerows(export_rows())
        r = make_response(buf.getvalue()); r.headers["Content-Type"] = "text/csv"; r.headers["Content-Disposition"] = "attachment; filename=human_audit_responses.csv"
        return r
    @app.get("/export.json")
    def export_json():
        r = make_response(json.dumps({"metadata": metadata(), "responses": export_rows()}, indent=1)); r.headers["Content-Type"] = "application/json"
        r.headers["Content-Disposition"] = "attachment; filename=human_audit_responses.json"; return r
    return app

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765); ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--export-only", action="store_true", help="write outputs/ files and exit")
    a = ap.parse_args()
    if a.host not in LOOPBACK: sys.exit(f"Refusing to listen on {a.host}: the app has no authentication; use a loopback address ({', '.join(LOOPBACK)}).")
    app = create_app()
    with app.app_context(): app.export_on_start()
    if a.export_only: sys.exit(0)
    print(f"Human geometry audit: http://{a.host}:{a.port}", flush=True)
    app.run(host=a.host, port=a.port, debug=False)
