"""Accès base de données : profils joueurs, compositions, historique."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from database import cfg, db
from formations import POSITIONS, formation_slots
from utils import at, day_name, fdate, now, parse_hhmm


def stars(n: int) -> str:
    return "⭐" * max(0, min(5, int(n or 0)))


# ───────────────────────────── Profils ─────────────────────────────
async def get_profiles(uids: list[int]) -> dict[int, dict]:
    out = {u: {"main": None, "sec": []} for u in uids}
    if not uids:
        return out
    rows = await db.all(f"SELECT user_id,position,level,is_main FROM player_positions WHERE user_id IN ({','.join('?' * len(uids))}) "
                        "ORDER BY is_main DESC, level DESC, position", list(uids))
    for r in rows:
        (out[r["user_id"]].__setitem__("main", (r["position"], r["level"])) if r["is_main"]
         else out[r["user_id"]]["sec"].append((r["position"], r["level"])))
    return out


async def get_profile(uid: int) -> dict:
    return (await get_profiles([uid]))[uid]


async def _touch(uid: int, name: str):
    await db.run("INSERT INTO player_profiles(user_id,username,updated_at) VALUES(?,?,?) "
                 "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, updated_at=excluded.updated_at",
                 (uid, name, now().isoformat()))


async def _rewrite(uid: int, main: tuple[str, int] | None, secs: dict[str, int]):
    await db.run("DELETE FROM player_positions WHERE user_id=?", (uid,))
    if main:
        await db.run("INSERT INTO player_positions(user_id,position,level,is_main) VALUES(?,?,?,1)", (uid, main[0], main[1]))
    for pos, lvl in secs.items():
        await db.run("INSERT INTO player_positions(user_id,position,level,is_main) VALUES(?,?,?,0)", (uid, pos, lvl))


async def set_main(uid: int, name: str, pos: str) -> str:
    prof = await get_profile(uid)
    await _touch(uid, name)
    cur = prof["main"]
    if cur and cur[0] == pos:
        return ""
    secs = dict(prof["sec"])
    level = secs.pop(pos, 3)
    note = ""
    if cur:
        if len(secs) + 2 <= 5:
            secs[cur[0]] = cur[1]
        else:
            note = f"Ton ancien poste principal ({cur[0]}) a été retiré : 5 postes maximum."
    await _rewrite(uid, (pos, level), secs)
    return note


async def set_secondaries(uid: int, name: str, positions: list[str]) -> bool:
    prof = await get_profile(uid)
    if not prof["main"]:
        return False
    await _touch(uid, name)
    old = dict(prof["sec"])
    secs = {p: old.get(p, 3) for p in positions if p != prof["main"][0]}
    await _rewrite(uid, prof["main"], dict(list(secs.items())[:4]))
    return True


async def set_level(uid: int, name: str, pos: str, level: int):
    await _touch(uid, name)
    await db.run("UPDATE player_positions SET level=? WHERE user_id=? AND position=?", (level, uid, pos))


def fit(profile: dict | None, code: str) -> tuple[int, str]:
    """(score d'adéquation, texte court) d'un joueur pour un poste (code REM = remplaçant)."""
    if not profile or not profile["main"]:
        return -1, "❔ sans profil"
    mp, ml = profile["main"]
    if code == "REM":
        return 10 + ml, f"{mp} {stars(ml)}"
    if mp == code:
        return 100 + ml, f"{stars(ml)} (P)"
    for p, l in profile["sec"]:
        if p == code:
            return 50 + l, f"{stars(l)} (S)"
    return 0, "⚠️ hors poste"


# ───────────────────────────── Compositions ─────────────────────────────
def starters_count() -> int:
    try:
        return max(1, min(11, int(cfg.get("comp_starters"))))
    except ValueError:
        return 11


def subs_count() -> int:
    try:
        return max(0, min(12, int(cfg.get("comp_subs"))))
    except ValueError:
        return 7


def slot_defs(formation: str) -> list[dict]:
    subs = [{"key": f"R{i}", "code": "REM", "label": f"R{i}", "starter": False} for i in range(1, subs_count() + 1)]
    starters = formation_slots(formation)[:starters_count()]
    for s in starters:
        s["label"] = s["code"]
    return starters + subs


async def get_comp(comp_id: int):
    return await db.one("SELECT * FROM compositions WHERE id=?", (comp_id,))


async def get_comp_by_day(day_id: int):
    return await db.one("SELECT * FROM compositions WHERE day_id=? AND status!='cancelled'", (day_id,))


async def get_slots(comp_id: int) -> dict[str, dict]:
    rows = await db.all("SELECT slot_key,user_id,added_at FROM composition_slots WHERE comp_id=?", (comp_id,))
    return {r["slot_key"]: {"user_id": r["user_id"], "added_at": r["added_at"]} for r in rows}


def selected_ids(comp, slots: dict) -> list[int]:
    keys = [d["key"] for d in slot_defs(comp["formation"])]
    return [slots[k]["user_id"] for k in keys if k in slots]


async def get_responses(comp_id: int) -> dict[int, str]:
    return {r["user_id"]: r["status"] for r in await db.all("SELECT user_id,status FROM composition_responses WHERE comp_id=?", (comp_id,))}


async def add_history(comp_id: int, actor_id: int | None, action: str, detail: str = ""):
    await db.run("INSERT INTO composition_history(comp_id,actor_id,action,detail,created_at) VALUES(?,?,?,?,?)",
                 (comp_id, actor_id, action, detail, now().isoformat()))


async def load_day(day_id: int):
    return await db.one("SELECT v.*, a.guild_id FROM av_days v JOIN availabilities a ON a.id=v.availability_id WHERE v.id=?", (day_id,))


def compute_deadline(day_date: str, base_now: datetime) -> datetime:
    """Heure limite de confirmation : au moins le délai minimum après la publication."""
    base = at(date.fromisoformat(day_date), parse_hhmm(cfg.get("comp_deadline_time")))
    try:
        mind = timedelta(minutes=int(cfg.get("comp_min_delay")))
    except ValueError:
        mind = timedelta(minutes=60)
    return max(base, base_now + mind)


def is_closed(comp) -> bool:
    if comp["sanctions_done"] == 1:
        return True
    return bool(comp["deadline_at"] and now() >= datetime.fromisoformat(comp["deadline_at"]))


async def change_formation(comp_id: int, new_formation: str):
    """Change la formation en conservant les joueurs (postes identiques d'abord, puis premiers postes libres, puis remplaçants)."""
    comp = await get_comp(comp_id)
    slots = await get_slots(comp_id)
    old_defs = {d["key"]: d for d in slot_defs(comp["formation"])}
    players = [(k, v) for k, v in sorted(slots.items(), key=lambda kv: int(kv[0][1:])) if k.startswith("T")]
    new_defs = [d for d in slot_defs(new_formation) if d["starter"]]
    taken: dict[str, dict] = {}
    left = []
    for k, v in players:
        code = old_defs[k]["code"] if k in old_defs else None
        target = next((d for d in new_defs if d["code"] == code and d["key"] not in taken), None)
        if target:
            taken[target["key"]] = v
        else:
            left.append(v)
    for v in list(left):
        target = next((d for d in new_defs if d["key"] not in taken), None)
        if target:
            taken[target["key"]] = v
            left.remove(v)
    free_subs = [f"R{i}" for i in range(1, subs_count() + 1) if f"R{i}" not in slots]
    dropped = []
    for v in left:
        if free_subs:
            slots[free_subs[0]] = v
            await db.run("INSERT OR REPLACE INTO composition_slots(comp_id,slot_key,user_id,added_at) VALUES(?,?,?,?)", (comp_id, free_subs.pop(0), v["user_id"], v["added_at"]))
        else:
            dropped.append(v["user_id"])
    await db.run("DELETE FROM composition_slots WHERE comp_id=? AND slot_key LIKE 'T%'", (comp_id,))
    for key, v in taken.items():
        await db.run("INSERT INTO composition_slots(comp_id,slot_key,user_id,added_at) VALUES(?,?,?,?)", (comp_id, key, v["user_id"], v["added_at"]))
    await db.run("UPDATE compositions SET formation=? WHERE id=?", (new_formation, comp_id))
    return dropped


async def comp_report_text(day_id: int) -> str | None:
    """Résumé de la composition pour le rapport journalier (None s'il n'y en a pas)."""
    comp = await get_comp_by_day(day_id)
    if not comp:
        return None
    slots = await get_slots(comp["id"])
    ids = selected_ids(comp, slots)
    resp = await get_responses(comp["id"])
    acc = [u for u in ids if resp.get(u) == "accept"]
    ref = [u for u in ids if resp.get(u) == "refuse"]
    pend = [u for u in ids if u not in resp]
    ev = await db.all("SELECT user_id,kind FROM day_events WHERE day_id=? AND kind IN ('comp_sanction','comp_kick')", (day_id,))
    sanc = [r["user_id"] for r in ev if r["kind"] == "comp_sanction"]
    status = {"draft": "brouillon", "ready": "validée", "published": "publiée"}.get(comp["status"], comp["status"])
    lines = [f"**{comp['formation']}** • {status} • **{len(ids)}** sélectionné(s)",
             f"✅ {len(acc)} • ❌ {len(ref)} • ⏳ {len(pend)}"]
    if comp["sanctions_done"] == 1:
        lines.append("⚠️ Non confirmé : " + (" ".join(f"<@{u}>" for u in sanc) if sanc else "aucune sanction"))
    return "\n".join(lines)[:1000]
