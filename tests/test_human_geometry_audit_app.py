"""Tests for the blinded human geometry audit app (human_audit/human_geometry_audit_app).
All responses written here go to pytest temporary directories; they are test fixtures, not human ratings."""
import os, re, sys, json, struct, importlib.util
import numpy as np, pandas as pd, pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HA = f"{ROOT}/human_audit"; APPDIR = f"{HA}/human_geometry_audit_app"
sys.path.insert(0, APPDIR)
import app as audit_app  # noqa: E402

def _load_compare():
    spec = importlib.util.spec_from_file_location("cmp", f"{ROOT}/analysis/compare_human_vs_devin_geometry_audit.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

N = 188
DEVIN = pd.read_csv(f"{ROOT}/sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv")
FORBIDDEN = (["O-IMP", "S-IMP", "S-LEG", "S-BAR", "S-OK", "E-IMP", "stratum", "implausible", "true_invalid", "false_positive", "false_negative",
              "gate2", "Gate 2", "flagged", "Devin", "devin", "repaired", "proxy", "vacant", "pickup", "availability", "outcome", "net improvement",
              "permutation", "confidence", "audit_id", "origin", "selected", "entry", "kappa", "agreement"]
             + sorted(set(DEVIN.category) - set(audit_app.CATEGORIES)) + list(DEVIN.audit_id))
AUDIT_ID = re.compile(r"\bA\d{3}\b")

@pytest.fixture
def mk(tmp_path):
    def make():
        a = audit_app.create_app(state_dir=str(tmp_path / "state"), output_dir=str(tmp_path / "out")); a.testing = True
        c = a.test_client(); c.get("/", follow_redirects=True)
        return a, c
    return make

def save(c, d, j, cat="", other="", note="", action="save_next"):
    return c.post(f"/case/{d}", data={"judgment": j, "failure_category": cat, "other_text": other, "note": note, "action": action})

def leaks(text):
    found = [t for t in FORBIDDEN if t in text]
    if AUDIT_ID.search(text): found.append(AUDIT_ID.search(text).group())
    return found

def test_exactly_188_unique_cases():
    C = json.load(open(f"{APPDIR}/cases/cases.json"))
    assert C["n_cases"] == N and [c["display_order"] for c in C["cases"]] == list(range(1, N + 1))
    assert len({c["case_label"] for c in C["cases"]}) == N
    M = pd.read_csv(f"{HA}/HUMAN_AUDIT_CASE_MANIFEST.csv"); R = pd.read_csv(f"{HA}/HUMAN_AUDIT_RANDOMIZATION.csv")
    assert len(M) == N and M.case_id.is_unique and set(M.case_id) == set(DEVIN.audit_id)
    assert len(R) == N and R.case_id.is_unique and sorted(R.display_order) == list(range(1, N + 1))
    assert len(os.listdir(f"{APPDIR}/cases/panels")) == 2 * N

def test_deterministic_randomization():
    R = pd.read_csv(f"{HA}/HUMAN_AUDIT_RANDOMIZATION.csv").sort_values("display_order")
    assert R.seed.nunique() == 1
    perm = np.random.default_rng(int(R.seed.iloc[0])).permutation(N)
    assert (R.source_row.to_numpy() == perm).all()
    assert (DEVIN.audit_id.to_numpy()[perm] == R.case_id.to_numpy()).all()

def test_case_json_has_only_neutral_fields():
    C = json.load(open(f"{APPDIR}/cases/cases.json"))
    for c in C["cases"]:
        assert set(c) == {"display_order", "case_label", "panels", "artifact_revision"}
        assert c["panels"] == {"local": f"case_{c['display_order']:03d}_local.png", "context": f"case_{c['display_order']:03d}_context.png"}
    assert not leaks(open(f"{APPDIR}/cases/cases.json").read())

def png_text_chunks(path):
    b = open(path, "rb").read(); i = 8; out = []
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8])
        if t in (b"tEXt", b"iTXt", b"zTXt"): out.append(b[i + 8:i + 8 + n])
        i += 12 + n
    return out

def test_no_labels_in_ui_api_static_or_images(mk):
    a, c = mk()
    bodies = [c.get("/", follow_redirects=True).get_data(as_text=True)]
    for d in range(1, N + 1):
        r = c.get(f"/case/{d}"); assert r.status_code == 200; bodies.append(r.get_data(as_text=True))
    for p in ("/export.csv", "/export.json", "/static/style.css", "/static/form.js"): bodies.append(c.get(p).get_data(as_text=True))
    for b in bodies: assert not leaks(b), leaks(b)
    for f in os.listdir(f"{APPDIR}/cases/panels"):
        assert re.fullmatch(r"case_\d{3}_(local|context)\.png", f)
        assert png_text_chunks(f"{APPDIR}/cases/panels/{f}") == []
    for f in os.listdir(f"{APPDIR}/templates"): assert not leaks(open(f"{APPDIR}/templates/{f}").read())
    assert c.get("/panel/1/local").status_code == 200 and c.get("/panel/1/labels").status_code == 404 and c.get("/panel/999/local").status_code == 404

def test_response_save_and_outputs(mk):
    a, c = mk()
    r = save(c, 1, "VALID", note="clear"); assert r.status_code == 302 and r.headers["Location"].endswith("/case/2")
    rows = c.get("/export.json").get_json()["responses"]
    assert len(rows) == 1 and rows[0]["human_judgment"] == "VALID" and rows[0]["human_note"] == "clear" and rows[0]["case_id"] == "Case 001"
    out = os.path.dirname(a.config["DB"]).replace("state", "out")
    H = pd.read_csv(f"{out}/human_audit_responses.csv"); assert list(H.columns) == audit_app.EXPORT_FIELDS and len(H) == 1

def test_edit_keeps_history(mk):
    a, c = mk()
    save(c, 5, "VALID"); save(c, 5, "INVALID", cat="CROSS_BARRIER")
    rows = c.get("/export.json").get_json()["responses"]
    assert rows[0]["human_judgment"] == "INVALID" and rows[0]["revision_count"] == 2 and rows[0]["timestamp_first"] <= rows[0]["timestamp_final"]
    out = os.path.dirname(a.config["DB"]).replace("state", "out")
    Hh = pd.read_csv(f"{out}/human_audit_response_history.csv"); assert list(Hh.judgment) == ["VALID", "INVALID"] and list(Hh.revision_number) == [1, 2]
    import sqlite3
    con = sqlite3.connect(a.config["DB"])
    with pytest.raises(sqlite3.DatabaseError): con.execute("UPDATE history SET judgment='VALID'"); con.commit()
    with pytest.raises(sqlite3.DatabaseError): con.execute("DELETE FROM history"); con.commit()

def test_resume_same_order_and_position(mk):
    a, c = mk()
    for d in (1, 2, 4): save(c, d, "VALID")
    a2, c2 = mk()   # new app instance and new browser: same state dir
    assert c2.get("/").headers["Location"].endswith("/case/3")
    assert a2.config["CASES"][3]["case_label"] == a.config["CASES"][3]["case_label"] == "Case 003"
    assert "188件中 3件完了" in c2.get("/case/3").get_data(as_text=True)

def test_invalid_requires_category_and_other_requires_text(mk):
    a, c = mk()
    assert save(c, 1, "INVALID").status_code == 400
    assert save(c, 1, "INVALID", cat="NOT_A_CATEGORY").status_code == 400
    assert save(c, 1, "INVALID", cat="OTHER").status_code == 400
    assert save(c, 1, "MAYBE").status_code == 400
    assert c.get("/export.json").get_json()["responses"] == []
    assert save(c, 1, "INVALID", cat="OTHER", other="kerb gap").status_code == 302

def test_uncertain_and_valid_clear_category(mk):
    a, c = mk()
    save(c, 1, "UNCERTAIN", cat="CROSS_BARRIER", other="x")
    r = c.get("/export.json").get_json()["responses"][0]
    assert r["human_judgment"] == "UNCERTAIN" and r["human_failure_category"] == "" and r["human_other_text"] == ""

def test_no_aggregate_feedback_before_completion(mk):
    a, c = mk()
    for d in range(1, 30): save(c, d, ["VALID", "INVALID", "UNCERTAIN"][d % 3], cat="CROSS_BARRIER")
    for p in ("/case/30", "/case/1"):
        t = c.get(p).get_data(as_text=True)
        assert "188件中 29件完了" in t and not re.search(r"\d+(\.\d+)?\s*%", t)
        for w in ("kappa", "agreement", "percent", "total", "VALID:", "INVALID:", "一致", "κ", "割合", "合計", "件数"): assert w not in t
    assert c.get("/complete").status_code == 302

def fill_all(c, rng=np.random.default_rng(0)):
    for d in range(1, N + 1):
        j = ["VALID", "INVALID", "UNCERTAIN"][int(rng.integers(3))]
        save(c, d, j, cat=audit_app.CATEGORIES[int(rng.integers(7))] if j == "INVALID" else "", other="test fixture")

def test_completion_state_and_export(mk):
    a, c = mk(); fill_all(c)
    r = c.get("/", follow_redirects=True); t = r.get_data(as_text=True)
    assert "Audit complete" in t and not leaks(t)
    j = c.get("/export.json").get_json(); assert len(j["responses"]) == N and j["metadata"]["complete"]
    assert set(j["responses"][0]) == set(audit_app.EXPORT_FIELDS)
    csvt = c.get("/export.csv").get_data(as_text=True); assert csvt.splitlines()[0].split(",") == audit_app.EXPORT_FIELDS and not leaks(csvt)

def test_compare_refuses_incomplete_and_locks_after(mk, tmp_path):
    cmp_ = _load_compare(); a, c = mk()
    out = os.path.dirname(a.config["DB"]).replace("state", "out"); st = os.path.dirname(a.config["DB"])
    save(c, 1, "VALID")
    with pytest.raises(SystemExit) as e: cmp_.main(["--responses", f"{out}/human_audit_responses.csv", "--state-dir", st, "--out-dir", str(tmp_path / "cmp")])
    assert "NOT RUN" in str(e.value) and not os.path.exists(f"{st}/AUDIT_LOCKED.json")
    fill_all(c)
    res = cmp_.main(["--responses", f"{out}/human_audit_responses.csv", "--state-dir", st, "--out-dir", str(tmp_path / "cmp")])
    assert os.path.exists(f"{st}/AUDIT_LOCKED.json") and save(c, 1, "INVALID", cat="OTHER", other="x").status_code == 409
    nu = res["human_counts"]["UNCERTAIN"]
    assert res["primary_binary_excluding_uncertain"]["n"] == N - nu and res["secondary_three_category"]["n"] == N
    assert res["secondary_three_category"]["n_uncertain"] == nu
    ci = res["confusion_human_x_devin"]; assert sum(sum(v.values()) for v in ci.values()) == N
    assert "ground truth" not in json.dumps(res).replace("not ground truth", "")


def test_cross_origin_or_cookieless_save_rejected(mk):
    a, c = mk()
    r = c.post("/case/1", data={"judgment": "VALID"}, headers={"Sec-Fetch-Site": "cross-site"}); assert r.status_code == 403
    r = c.post("/case/1", data={"judgment": "VALID"}, headers={"Origin": "http://evil.example"}); assert r.status_code == 403
    fresh = a.test_client(); assert fresh.post("/case/1", data={"judgment": "VALID"}).status_code == 403
    assert c.post("/case/1", data={"judgment": "VALID"}, headers={"Sec-Fetch-Site": "same-origin"}).status_code == 302
    assert c.get("/export.json").get_json()["metadata"]["n_revisions"] == 1

def test_non_ascii_note_survives_restart(mk):
    a, c = mk(); assert save(c, 1, "UNCERTAIN", note="歩道橋の下 ✓ ü").status_code == 302
    out = os.path.dirname(a.config["DB"]).replace("state", "out")
    assert "歩道橋の下 ✓ ü" in open(f"{out}/human_audit_responses.csv", encoding="utf-8").read()
    a2, c2 = mk(); assert c2.get("/export.json").get_json()["responses"][0]["human_note"] == "歩道橋の下 ✓ ü"

def test_refuses_non_loopback_host():
    import subprocess, sys as _s
    r = subprocess.run([_s.executable, os.path.join(audit_app.HERE, "app.py"), "--host", "0.0.0.0", "--port", "8799"], capture_output=True, text=True, timeout=60)
    assert r.returncode != 0 and "Refusing" in r.stderr

def test_kappa_se_matches_fleiss_cohen_everitt():
    cohens_kappa = pytest.importorskip("statsmodels.stats.inter_rater").cohens_kappa
    cmp_ = _load_compare(); rng = np.random.default_rng(1)
    h = rng.choice(["VALID", "INVALID"], 150, p=[0.6, 0.4]); d = np.where(rng.random(150) < 0.8, h, rng.choice(["VALID", "INVALID"], 150))
    k = cmp_.kappa(h, d, ("VALID", "INVALID"))
    t = pd.crosstab(pd.Categorical(h, ["VALID", "INVALID"]), pd.Categorical(d, ["VALID", "INVALID"]), dropna=False).to_numpy()
    ref = cohens_kappa(t)
    assert abs(k["kappa"] - ref.kappa) < 1e-12 and abs(k["kappa_se_fleiss_cohen_everitt"] - ref.std_kappa) < 1e-12


def test_japanese_reviewer_text_matches_documents():
    HA = os.path.dirname(audit_app.HERE)
    readme = open(f"{HA}/HUMAN_AUDIT_APP_README.md", encoding="utf-8").read()
    handoff = open(f"{HA}/HUMAN_AUDIT_APP_HANDOFF.txt", encoding="utf-8").read()
    prereg = open(f"{HA}/HUMAN_AUDIT_PREREGISTRATION.md", encoding="utf-8").read()
    assert set(audit_app.CATEGORY_TEXT_JA) == set(audit_app.CATEGORY_TEXT) == set(audit_app.CATEGORIES)
    assert set(audit_app.JUDGMENT_TEXT_JA) == set(audit_app.JUDGMENTS)
    for doc in (readme, handoff): assert audit_app.QUESTION_JA in doc
    for k in audit_app.CATEGORIES:
        assert f"`{k}`：{audit_app.CATEGORY_TEXT_JA[k]}" in readme
        en = audit_app.CATEGORY_TEXT[k]; assert f"`{k}`: {en[0].lower() + en[1:]}" in readme
        assert k in prereg
    for j, ja in audit_app.JUDGMENT_TEXT_JA.items(): assert f"`{j}`（{ja}）" in readme


def test_locked_outputs_not_overwritten_on_fresh_start(tmp_path):
    st, od = tmp_path / "state", tmp_path / "out"; st.mkdir(); od.mkdir()
    (st / "AUDIT_LOCKED.json").write_text("{}", encoding="utf-8")
    final = "case_id,human_judgment\nA000,VALID\n"
    for n in ("human_audit_responses.csv", "human_audit_response_history.csv"): (od / n).write_text(final, encoding="utf-8")
    a = audit_app.create_app(state_dir=str(st), output_dir=str(od))
    with a.app_context(): a.export_on_start()
    for n in ("human_audit_responses.csv", "human_audit_response_history.csv"): assert (od / n).read_text(encoding="utf-8") == final
    with a.app_context(): a.write_outputs()  # a save committed just before the lock must still reach the CSV
    assert (od / "human_audit_responses.csv").read_text(encoding="utf-8") != final
