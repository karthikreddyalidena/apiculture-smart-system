"""
ApisSync 6G Apiculture Smart System - Flask Backend
Serves all API endpoints + static frontend files
"""
import os, json, hashlib, random, math, time, sqlite3, datetime
from flask import Flask, request, jsonify, send_from_directory, g
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "apiculture.db")

app = Flask(__name__, static_folder=BASE_DIR)
CORS(app)

# ─────────────────────────────────────────
# DB helpers
# ─────────────────────────────────────────
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop("db", None)
    if db: db.close()

def init_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    c = db.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        name     TEXT NOT NULL,
        email    TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role     TEXT DEFAULT 'beekeeper',
        created  TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS sessions (
        token   TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        created TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS hives (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id  INTEGER NOT NULL,
        hive_id  TEXT NOT NULL,
        name     TEXT NOT NULL,
        apiary   TEXT NOT NULL,
        lat      REAL,
        lng      REAL,
        temp     REAL DEFAULT 34.5,
        humidity REAL DEFAULT 58.0,
        weight   REAL DEFAULT 80.0,
        hatching REAL DEFAULT 89.5,
        varroa   REAL DEFAULT 4.0,
        sound    TEXT DEFAULT 'Normal Buzz',
        status   TEXT DEFAULT 'Healthy',
        updated  TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS inspections (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id   INTEGER NOT NULL,
        hive_ref  TEXT NOT NULL,
        type      TEXT NOT NULL,
        notes     TEXT,
        created   TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS ledger (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id   INTEGER NOT NULL,
        tx_id     TEXT NOT NULL,
        hive_ref  TEXT NOT NULL,
        weight_kg REAL,
        quality   TEXT,
        status    TEXT,
        tx_hash   TEXT,
        created   TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS alerts (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id  INTEGER NOT NULL,
        hive_ref TEXT NOT NULL,
        level    TEXT DEFAULT 'warning',
        message  TEXT,
        resolved INTEGER DEFAULT 0,
        created  TEXT DEFAULT (datetime('now'))
    );
    """)

    # Seed demo admin user
    pw = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        c.execute("INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)",
                  ("Admin Beekeeper","admin@apis.com", pw, "admin"))
        uid = c.lastrowid
        # Seed 4 hives
        hives_seed = [
            (uid,"HIVE-01","Hive-01","Apex Apiary",  17.4485,81.7771,34.8,58,85.2,91.2,3.2,"Normal Buzz","Excellent"),
            (uid,"HIVE-02","Hive-02","Apex Apiary",  17.4475,81.7761,34.2,60,78.4,89.8,4.5,"Normal Buzz","Healthy"),
            (uid,"HIVE-03","Hive-03","Valley Apiary",17.4395,81.7681,29.5,72,92.1,78.6,12.8,"High Frequency Pitch","Warning"),
            (uid,"HIVE-04","Hive-04","Valley Apiary",17.4405,81.7691,34.9,56,68.8,92.5,2.1,"Normal Buzz","Excellent"),
        ]
        c.executemany("""INSERT INTO hives
            (user_id,hive_id,name,apiary,lat,lng,temp,humidity,weight,hatching,varroa,sound,status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""", hives_seed)

        # Seed ledger
        ledger_seed = [
            (uid,"TX-90218","HIVE-01",15.0,"Grade-A","Hive Harvested",   "0x8fa12cfd901a88b5...a90b"),
            (uid,"TX-90219","HIVE-01",15.0,"Grade-A","Centrifugal Extraction","0x98bc7d6f5ea2d810...5d3c"),
            (uid,"TX-90220","HIVE-01",14.8,"Grade-A","Sealed & Labeled", "0x12c4de6f7e8a9b0c...fe3d"),
        ]
        c.executemany("""INSERT INTO ledger
            (user_id,tx_id,hive_ref,weight_kg,quality,status,tx_hash)
            VALUES (?,?,?,?,?,?,?)""", ledger_seed)

        # Seed inspections
        insp_seed = [
            (uid,"HIVE-03","Routine Inspection","Varroa presence suspected due to drone tracking anomaly.","2026-07-02 08:30"),
            (uid,"HIVE-01","Honey Harvest",     "Harvested 15kg Grade-A honey. Moisture 17.8%.","2026-07-01 14:15"),
            (uid,"HIVE-04","Routine Inspection","Queen spotted laying in healthy concentric circles.","2026-06-30 10:00"),
        ]
        c.executemany("""INSERT INTO inspections (user_id,hive_ref,type,notes,created)
            VALUES (?,?,?,?,?)""", insp_seed)

        # Seed alert
        c.execute("""INSERT INTO alerts (user_id,hive_ref,level,message)
            VALUES (?,?,?,?)""",
            (uid,"HIVE-03","danger",
             "Varroa mite density 12.8% detected via acoustic signature analysis. Immediate intervention required."))
    except sqlite3.IntegrityError:
        pass  # already seeded

    db.commit()
    db.close()

# ─────────────────────────────────────────
# Auth helpers
# ─────────────────────────────────────────
def make_token(email, password):
    raw = f"{email}:{password}:{time.time()}"
    return hashlib.sha256(raw.encode()).hexdigest()

def get_user_from_token(token):
    if not token: return None
    db = get_db()
    row = db.execute(
        "SELECT u.* FROM users u JOIN sessions s ON u.id=s.user_id WHERE s.token=?",
        (token,)).fetchone()
    return row

def require_auth(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = request.args.get("token") or request.headers.get("X-Token","")
        user  = get_user_from_token(token)
        if not user:
            return jsonify({"error":"Unauthorized"}), 401
        g.user = user
        return fn(*args, **kwargs)
    return wrapper

# ─────────────────────────────────────────
# Static file serving
# ─────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "login.html")

@app.route("/dashboard")
def dashboard():
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE_DIR, filename)

# ─────────────────────────────────────────
# Auth endpoints
# ─────────────────────────────────────────
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json or {}
    name     = data.get("name","").strip()
    email    = data.get("email","").strip().lower()
    password = data.get("password","")
    if not name or not email or not password:
        return jsonify({"error":"All fields required"}), 400
    if len(password) < 6:
        return jsonify({"error":"Password must be at least 6 characters"}), 400

    pw_hash = hashlib.sha256(password.encode()).hexdigest()
    db = get_db()
    try:
        c = db.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)",
                       (name, email, pw_hash))
        uid = c.lastrowid
        # Give new user 4 default hives
        hives_seed = [
            (uid,"HIVE-A","Hive-A","Main Apiary",  17.4485,81.7771,34.8,58,85.2,91.2,3.2,"Normal Buzz","Excellent"),
            (uid,"HIVE-B","Hive-B","Main Apiary",  17.4475,81.7761,34.2,60,78.4,89.8,4.5,"Normal Buzz","Healthy"),
            (uid,"HIVE-C","Hive-C","Forest Apiary",17.4395,81.7681,34.5,61,72.0,87.3,5.1,"Normal Buzz","Healthy"),
            (uid,"HIVE-D","Hive-D","Forest Apiary",17.4405,81.7691,34.9,56,68.8,92.5,2.1,"Normal Buzz","Excellent"),
        ]
        db.executemany("""INSERT INTO hives
            (user_id,hive_id,name,apiary,lat,lng,temp,humidity,weight,hatching,varroa,sound,status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""", hives_seed)
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error":"Email already registered"}), 409

    token = make_token(email, pw_hash)
    db.execute("INSERT INTO sessions (token,user_id) VALUES (?,?)", (token, uid))
    db.commit()
    return jsonify({"token": token, "name": name, "email": email})

@app.route("/api/auth/login", methods=["POST"])
def login():
    data     = request.json or {}
    email    = data.get("email","").strip().lower()
    password = data.get("password","")
    pw_hash  = hashlib.sha256(password.encode()).hexdigest()
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE email=? AND password=?", (email, pw_hash)).fetchone()
    if not user:
        return jsonify({"error":"Invalid email or password"}), 401
    token = make_token(email, pw_hash)
    db.execute("INSERT OR REPLACE INTO sessions (token,user_id) VALUES (?,?)",
               (token, user["id"]))
    db.commit()
    return jsonify({"token": token, "name": user["name"], "email": user["email"], "role": user["role"]})

@app.route("/api/auth/logout", methods=["POST"])
@require_auth
def logout():
    token = request.args.get("token")
    get_db().execute("DELETE FROM sessions WHERE token=?", (token,))
    get_db().commit()
    return jsonify({"ok": True})

# ─────────────────────────────────────────
# Hives
# ─────────────────────────────────────────
@app.route("/api/hives")
@require_auth
def get_hives():
    rows = get_db().execute(
        "SELECT * FROM hives WHERE user_id=? ORDER BY id", (g.user["id"],)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/hives/tick", methods=["POST"])
@require_auth
def tick_hives():
    """Simulate realistic sensor values matching real-world diurnal & homeostatic cycles"""
    db  = get_db()
    uid = g.user["id"]
    rows = db.execute("SELECT * FROM hives WHERE user_id=?", (uid,)).fetchall()
    updated = []
    
    # Real-world diurnal factors based on current hour
    now = datetime.datetime.now()
    hour = now.hour
    minute = now.minute
    time_factor = hour + (minute / 60.0)

    for r in rows:
        h = dict(r)
        
        # 1. Temperature homeostasis simulation
        if h["hive_id"] == "HIVE-03" and h["status"] == "Warning":
            # Hive-03 has poor regulation due to Varroa stress
            base_temp = 29.5
            temp_var = 0.6 * math.sin(time_factor * math.pi / 12) + random.uniform(-0.1, 0.1)
        else:
            # Healthy hives keep tight regulation between 34.4C and 35.2C
            base_temp = 34.8
            temp_var = 0.25 * math.sin(time_factor * math.pi / 12) + random.uniform(-0.04, 0.04)
        h["temp"] = round(base_temp + temp_var, 2)

        # 2. Diurnal Humidity Cycle (highest at night/dawn, lowest at midday)
        # Peak at 4 AM (68%), trough at 4 PM (48%)
        base_humidity = 58.0
        humidity_cycle = 10.0 * math.cos((time_factor - 4) * math.pi / 12)
        h["humidity"] = round(max(35, min(95, base_humidity + humidity_cycle + random.uniform(-0.8, 0.8))), 1)

        # 3. Foraging Weight Cycle & Honey accumulation
        # Weight drops mid-morning as bees leave (8:00 - 12:00), peaks as they return (14:00 - 18:00)
        # Plus a slow positive net growth representing real-time honey collection
        forage_cycle = 0.0
        if 8.0 <= time_factor <= 18.0:
            # Sinusoidal dip representing bee departure/return
            forage_cycle = -0.9 * math.sin((time_factor - 8.0) * math.pi / 10.0)
        
        # Slow daily accumulation of honey (net +0.1kg to +0.3kg per day)
        daily_accumulation = (time_factor / 24.0) * 0.25
        
        # We start with the base seed weight and apply cycles
        base_weights = {
            "HIVE-01": 85.2, "Hive-01": 85.2,
            "HIVE-02": 78.4, "Hive-02": 78.4,
            "HIVE-03": 92.1, "Hive-03": 92.1,
            "HIVE-04": 68.8, "Hive-04": 68.8,
            "HIVE-A": 85.2, "HIVE-B": 78.4, "HIVE-C": 72.0, "HIVE-D": 68.8
        }
        ref_weight = base_weights.get(h["hive_id"], 80.0)
        h["weight"] = round(ref_weight + forage_cycle + daily_accumulation + random.uniform(-0.03, 0.03), 2)

        # 4. Varroa Mite infestation growth (climbs slowly by ~0.04% per tick if untreated)
        if h["hive_id"] == "HIVE-03" and h["status"] == "Warning":
            h["varroa"] = round(h["varroa"] + random.uniform(0.01, 0.06), 2)
        else:
            h["varroa"] = round(max(0.5, h["varroa"] + random.uniform(-0.02, 0.03)), 2)

        # Auto-update status based on Varroa thresholds
        if h["varroa"] > 8:
            h["status"] = "Warning"
            h["sound"] = "High Frequency Pitch"
            # Auto-create alert if none active
            existing = db.execute(
                "SELECT id FROM alerts WHERE user_id=? AND hive_ref=? AND resolved=0",
                (uid, h["hive_id"])).fetchone()
            if not existing:
                db.execute("""INSERT INTO alerts (user_id,hive_ref,level,message)
                    VALUES (?,?,?,?)""",
                    (uid, h["hive_id"], "danger",
                     f"Acoustic anomaly: Varroa mite density estimated at {h['varroa']}%!"))
        else:
            h["status"] = "Healthy" if h["varroa"] < 5 else "Caution"
            h["sound"]  = "Normal Buzz"

        db.execute("""UPDATE hives SET temp=?,humidity=?,weight=?,varroa=?,sound=?,status=?,
                      updated=datetime('now') WHERE id=?""",
                   (h["temp"], h["humidity"], h["weight"], h["varroa"], h["sound"], h["status"], h["id"]))
        updated.append(h)

    db.commit()
    return jsonify(updated)

@app.route("/api/hives/<hive_id>/resolve", methods=["POST"])
@require_auth
def resolve_hive(hive_id):
    db  = get_db()
    uid = g.user["id"]
    db.execute("""UPDATE hives SET varroa=2.1, status='Healthy', sound='Normal Buzz',
                  updated=datetime('now') WHERE user_id=? AND hive_id=?""", (uid, hive_id))
    db.execute("UPDATE alerts SET resolved=1 WHERE user_id=? AND hive_ref=?", (uid, hive_id))
    db.commit()
    return jsonify({"ok": True})

# ─────────────────────────────────────────
# Alerts
# ─────────────────────────────────────────
@app.route("/api/alerts")
@require_auth
def get_alerts():
    rows = get_db().execute(
        "SELECT * FROM alerts WHERE user_id=? AND resolved=0 ORDER BY id DESC",
        (g.user["id"],)).fetchall()
    return jsonify([dict(r) for r in rows])

# ─────────────────────────────────────────
# Inspections
# ─────────────────────────────────────────
@app.route("/api/inspections")
@require_auth
def get_inspections():
    rows = get_db().execute(
        "SELECT * FROM inspections WHERE user_id=? ORDER BY id DESC LIMIT 50",
        (g.user["id"],)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/inspections", methods=["POST"])
@require_auth
def add_inspection():
    data = request.json or {}
    db   = get_db()
    db.execute("""INSERT INTO inspections (user_id,hive_ref,type,notes)
        VALUES (?,?,?,?)""",
        (g.user["id"], data.get("hive_ref"), data.get("type"), data.get("notes")))
    db.commit()
    return jsonify({"ok": True})

# ─────────────────────────────────────────
# Supply Chain Ledger
# ─────────────────────────────────────────
@app.route("/api/ledger")
@require_auth
def get_ledger():
    rows = get_db().execute(
        "SELECT * FROM ledger WHERE user_id=? ORDER BY id DESC",
        (g.user["id"],)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/ledger", methods=["POST"])
@require_auth
def add_ledger():
    data     = request.json or {}
    db       = get_db()
    tx_id    = f"TX-{random.randint(90000,99999)}"
    tx_hash  = "0x" + hashlib.sha256(f"{tx_id}{time.time()}".encode()).hexdigest()[:32] + "...f2a0"
    uid      = g.user["id"]

    statuses = ["Hive Harvested", "Centrifugal Extraction", "Sealed & Labeled"]
    for s in statuses:
        db.execute("""INSERT INTO ledger (user_id,tx_id,hive_ref,weight_kg,quality,status,tx_hash)
            VALUES (?,?,?,?,?,?,?)""",
            (uid, tx_id, data.get("hive_ref","HIVE-01"),
             data.get("weight_kg", 12.0), data.get("quality","Grade-A"), s, tx_hash))
    db.commit()
    return jsonify({"ok": True, "tx_id": tx_id})

# ─────────────────────────────────────────
# Stats overview for header cards
# ─────────────────────────────────────────
@app.route("/api/stats")
@require_auth
def stats():
    db  = get_db()
    uid = g.user["id"]
    hives   = db.execute("SELECT * FROM hives WHERE user_id=?", (uid,)).fetchall()
    total_w = sum(h["weight"] for h in hives)
    avg_hat = sum(h["hatching"] for h in hives)/len(hives) if hives else 0
    avg_var = sum(h["varroa"]   for h in hives)/len(hives) if hives else 0
    alerts  = db.execute("SELECT count(*) as c FROM alerts WHERE user_id=? AND resolved=0",(uid,)).fetchone()
    return jsonify({
        "hive_count":    len(hives),
        "total_weight":  round(total_w, 1),
        "avg_hatching":  round(avg_hat, 1),
        "avg_varroa":    round(avg_var, 1),
        "active_alerts": alerts["c"]
    })

# ─────────────────────────────────────────
# Boot
# ─────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print("\n" + "="*60)
    print("  ApisSync 6G Apiculture Backend")
    print("  Running on  -> http://localhost:5000")
    print("  Demo login  -> admin@apis.com / admin123")
    print("="*60 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
