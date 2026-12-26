"""SQLite storage: users, doctors, appointments."""
import hashlib, hmac, io, os, sqlite3, uuid
from contextlib import closing
from PIL import Image, ImageOps

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "clinic.db")
UPLOADS = os.path.join(BASE, "uploads")

# Phone numbers from Google listings, December 2026. Call to confirm before relying on them.
DOCTORS = [
    ("Dr. Mohan Shendre", "Mohan Skin Care Clinic", "Koppikar Road", "+91 99645 19764"),
    ("Dr. Pallavi Kanakpur", "Vijaya Skin & Bone Clinic", "3rd Cross, Vidya Nagar", "+91 98734 30182"),
    ("Dr. Girish Kumar", "G Square Clinic", "Near New Court, Kallur Layout", "+91 91106 10004"),
    ("Jeevannavar Skin Care", "Jeevannavar Skin Care Clinic", "Deshpande Nagar", "+91 83174 53945"),
    ("Dr. Arpitha R Hassan", "Mediface", "Vidya Nagar", "+91 82839 09944"),
    ("Dr. Suman Odugoudar", "Twacha Skin Hair Laser Clinic", "Opp. BVB College, Vidya Nagar", "+91 95354 74155"),
]

def run(sql, args=()):
    with closing(sqlite3.connect(DB_PATH, timeout=10)) as con:
        con.row_factory = sqlite3.Row
        with con:
            return [dict(r) for r in con.execute(sql, args).fetchall()]

def init():
    os.makedirs(UPLOADS, exist_ok=True)
    run("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE,
           name TEXT, phone TEXT, salt BLOB, hash BLOB, role TEXT DEFAULT 'patient')""")
    run("""CREATE TABLE IF NOT EXISTS doctors(id INTEGER PRIMARY KEY, name TEXT UNIQUE,
           clinic TEXT, area TEXT, phone TEXT)""")
    run("""CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY, user_id INTEGER,
           doctor_id INTEGER, preferred_date TEXT, symptoms TEXT, image TEXT, prediction TEXT,
           status TEXT DEFAULT 'Pending', appt_date TEXT DEFAULT '', appt_time TEXT DEFAULT '',
           note TEXT DEFAULT '', created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    if "doctor_id" not in [c["name"] for c in run("PRAGMA table_info(users)")]:
        run("ALTER TABLE users ADD COLUMN doctor_id INTEGER")
    for d in DOCTORS:
        run("INSERT OR IGNORE INTO doctors(name,clinic,area,phone) VALUES(?,?,?,?)", d)

def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)

def create_user(username, password, name, phone, role="patient", doctor_id=None):
    salt = os.urandom(16)
    try:
        run("INSERT INTO users(username,name,phone,salt,hash,role,doctor_id) VALUES(?,?,?,?,?,?,?)",
            (username.strip().lower(), name, phone, salt, _hash(password, salt), role, doctor_id))
        return True
    except sqlite3.IntegrityError:
        return False

def login(username, password):
    rows = run("SELECT * FROM users WHERE username=?", (username.strip().lower(),))
    if rows and hmac.compare_digest(rows[0]["hash"], _hash(password, rows[0]["salt"])):
        return {k: rows[0][k] for k in ("id", "name", "phone", "role", "doctor_id")}
    return None

def save_image(data):
    """Re-encode as JPEG (drops location metadata) under a random name."""
    name = uuid.uuid4().hex + ".jpg"
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.save(os.path.join(UPLOADS, name), quality=92)
    return name
def reset_admin_password(password):
    rows = run("SELECT * FROM users WHERE username='admin'")

    if rows:
        salt = os.urandom(16)
        password_hash = _hash(password, salt)

        run(
            "UPDATE users SET salt=?, hash=?, role='admin' WHERE username='admin'",
            (salt, password_hash)
        )
    else:
        create_user("admin", password, "Admin", "", "admin")
