"""SQLite (aiosqlite) + réglages persistants — Gestion SP by ¡BooP!"""
import os
import aiosqlite
from config import DB_PATH, DEFAULTS

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS availabilities(
  id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, guild_id INTEGER, channel_id INTEGER,
  message_id INTEGER, week_key TEXT, delete_at TEXT, active INTEGER DEFAULT 1,
  created_by INTEGER, created_at TEXT);
CREATE TABLE IF NOT EXISTS av_days(
  id INTEGER PRIMARY KEY AUTOINCREMENT, availability_id INTEGER NOT NULL, day_date TEXT NOT NULL,
  start_time TEXT, end_time TEXT, reminder_done INTEGER DEFAULT 0, close_done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS responses(
  day_id INTEGER, user_id INTEGER, status TEXT, updated_at TEXT, PRIMARY KEY(day_id, user_id));
CREATE TABLE IF NOT EXISTS sanctions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, day_id INTEGER, reason TEXT, created_at TEXT,
  UNIQUE(user_id, day_id));
CREATE TABLE IF NOT EXISTS absences(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, start_date TEXT, end_date TEXT,
  reason TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS exempt(user_id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS day_events(
  day_id INTEGER, user_id INTEGER, kind TEXT, ok INTEGER DEFAULT 1, PRIMARY KEY(day_id, user_id, kind));
CREATE TABLE IF NOT EXISTS dm_sessions(
  user_id INTEGER PRIMARY KEY, state TEXT, request TEXT, ticket_id INTEGER);
CREATE TABLE IF NOT EXISTS player_profiles(
  user_id INTEGER PRIMARY KEY, username TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS player_positions(
  user_id INTEGER, position TEXT, level INTEGER DEFAULT 3, is_main INTEGER DEFAULT 0,
  PRIMARY KEY(user_id, position));
CREATE TABLE IF NOT EXISTS compositions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, day_id INTEGER NOT NULL, guild_id INTEGER, formation TEXT,
  status TEXT DEFAULT 'draft', channel_id INTEGER, message_id INTEGER,
  confirm_channel_id INTEGER, confirm_message_id INTEGER, panel_channel_id INTEGER, panel_message_id INTEGER,
  created_by INTEGER, created_at TEXT, validated_by INTEGER, published_by INTEGER, published_at TEXT,
  deadline_at TEXT, sanctions_done INTEGER DEFAULT 0, sanctions_at TEXT, last_error TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS ux_comp_day ON compositions(day_id) WHERE status != 'cancelled';
CREATE TABLE IF NOT EXISTS composition_slots(
  comp_id INTEGER, slot_key TEXT, user_id INTEGER, added_at TEXT,
  PRIMARY KEY(comp_id, slot_key), UNIQUE(comp_id, user_id));
CREATE TABLE IF NOT EXISTS composition_responses(
  comp_id INTEGER, user_id INTEGER, status TEXT, responded_at TEXT, PRIMARY KEY(comp_id, user_id));
CREATE TABLE IF NOT EXISTS composition_history(
  id INTEGER PRIMARY KEY AUTOINCREMENT, comp_id INTEGER, actor_id INTEGER, action TEXT, detail TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS tickets(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, thread_id INTEGER, request TEXT,
  status TEXT DEFAULT 'open', created_at TEXT, closed_at TEXT, closed_by INTEGER,
  claimed_by INTEGER, claimed_at TEXT);
"""


class Database:
    def __init__(self):
        self.conn: aiosqlite.Connection | None = None

    async def connect(self, path: str = DB_PATH):
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.conn = await aiosqlite.connect(path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.execute("PRAGMA journal_mode=WAL")
        await self.conn.executescript(SCHEMA)
        cur = await self.conn.execute("PRAGMA table_info(tickets)")
        cols = {r["name"] for r in await cur.fetchall()}
        for name, typ in (("claimed_by", "INTEGER"), ("claimed_at", "TEXT")):
            if name not in cols:
                await self.conn.execute(f"ALTER TABLE tickets ADD COLUMN {name} {typ}")
        await self.conn.commit()

    async def run(self, sql: str, params=()):
        cur = await self.conn.execute(sql, params)
        await self.conn.commit()
        return cur

    async def one(self, sql: str, params=()):
        cur = await self.conn.execute(sql, params)
        row = await cur.fetchone()
        await cur.close()
        return row

    async def all(self, sql: str, params=()):
        cur = await self.conn.execute(sql, params)
        rows = await cur.fetchall()
        await cur.close()
        return rows


class Settings:
    """Réglages en cache, persistés en SQLite. Vide => valeur par défaut (pour les textes)."""

    def __init__(self):
        self._c: dict[str, str] = {}

    async def load(self):
        self._c = {r["key"]: r["value"] for r in await db.all("SELECT key, value FROM settings")}

    def get(self, key: str) -> str:
        v = self._c.get(key)
        default = DEFAULTS.get(key, "")
        if v is None or (v == "" and default != "" and not key.endswith(("_channel", "_role")) and not key.startswith("log_")):
            return default
        return v

    def int(self, key: str) -> int:
        v = self.get(key)
        return int(v) if v and v.isdigit() else 0

    def bool(self, key: str) -> bool:
        return self.get(key).lower() in ("1", "true", "oui", "on")

    async def set(self, key: str, value: str):
        self._c[key] = value
        await db.run("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))


db = Database()
cfg = Settings()
