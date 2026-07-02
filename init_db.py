"""One-shot DB initialiser — run with: python init_db.py"""
import sqlite3, hashlib, os

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "apiculture.db")

db = sqlite3.connect(DB)
c  = db.cursor()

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
    token    TEXT PRIMARY KEY,
    user_id  INTEGER NOT NULL,
    created  TEXT DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS hives (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id  INTEGER NOT NULL,
    hive_id  TEXT NOT NULL,
    name     TEXT NOT NULL,
    apiary   TEXT NOT NULL,
    lat      REAL, lng REAL,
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
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id  INTEGER NOT NULL,
    hive_ref TEXT NOT NULL,
    type     TEXT NOT NULL,
    notes    TEXT,
    created  TEXT DEFAULT (datetime('now'))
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

pw = hashlib.sha256(b"admin123").hexdigest()
try:
    c.execute(
        "INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)",
        ("Admin Beekeeper", "admin@apis.com", pw, "admin")
    )
    uid = c.lastrowid

    c.executemany(
        "INSERT INTO hives (user_id,hive_id,name,apiary,lat,lng,temp,humidity,weight,hatching,varroa,sound,status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (uid,"HIVE-01","Hive-01","Apex Apiary",  17.4485,81.7771,34.8,58,85.2,91.2,3.2, "Normal Buzz",        "Excellent"),
            (uid,"HIVE-02","Hive-02","Apex Apiary",  17.4475,81.7761,34.2,60,78.4,89.8,4.5, "Normal Buzz",        "Healthy"),
            (uid,"HIVE-03","Hive-03","Valley Apiary",17.4395,81.7681,29.5,72,92.1,78.6,12.8,"High Frequency Pitch","Warning"),
            (uid,"HIVE-04","Hive-04","Valley Apiary",17.4405,81.7691,34.9,56,68.8,92.5,2.1, "Normal Buzz",        "Excellent"),
        ]
    )
    c.executemany(
        "INSERT INTO ledger (user_id,tx_id,hive_ref,weight_kg,quality,status,tx_hash) VALUES (?,?,?,?,?,?,?)",
        [
            (uid,"TX-90218","HIVE-01",15.0,"Grade-A","Hive Harvested",        "0x8fa12cfd901a88b5...a90b"),
            (uid,"TX-90219","HIVE-01",15.0,"Grade-A","Centrifugal Extraction","0x98bc7d6f5ea2d810...5d3c"),
            (uid,"TX-90220","HIVE-01",14.8,"Grade-A","Sealed & Labeled",      "0x12c4de6f7e8a9b0c...fe3d"),
        ]
    )
    c.executemany(
        "INSERT INTO inspections (user_id,hive_ref,type,notes,created) VALUES (?,?,?,?,?)",
        [
            (uid,"HIVE-03","Routine Inspection","Varroa presence suspected via drone tracking anomaly.","2026-07-02 08:30"),
            (uid,"HIVE-01","Honey Harvest",     "Harvested 15 kg Grade-A honey. Moisture 17.8%.",      "2026-07-01 14:15"),
            (uid,"HIVE-04","Routine Inspection","Queen spotted laying in healthy concentric circles.",   "2026-06-30 10:00"),
        ]
    )
    c.execute(
        "INSERT INTO alerts (user_id,hive_ref,level,message) VALUES (?,?,?,?)",
        (uid,"HIVE-03","danger","Varroa density 12.8% detected via acoustic signature analysis!")
    )
    print("Seeded demo admin + 4 hives + ledger + inspections + alert")
except sqlite3.IntegrityError:
    print("Demo data already present — skipping seed")

db.commit()
db.close()
print(f"DB ready: {os.path.getsize(DB):,} bytes -> {DB}")
