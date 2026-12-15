"""Postes et formations. Pour ajouter une formation : ajoute une entrée dans FORMATIONS (lignes du gardien vers l'attaque)."""

POSITIONS = {
    "GB": "Gardien", "DC": "Défenseur central", "DD": "Défenseur droit", "DG": "Défenseur gauche",
    "MDC": "Milieu défensif", "MC": "Milieu central", "MOC": "Milieu offensif",
    "AD": "Ailier droit", "AG": "Ailier gauche", "BU": "Buteur",
}

# Chaque formation = liste de lignes (du gardien vers l'attaque), de la gauche vers la droite.
FORMATIONS = {
    "4-3-3": [["GB"], ["DG", "DC", "DC", "DD"], ["MC", "MDC", "MC"], ["AG", "BU", "AD"]],
    "4-2-3-1": [["GB"], ["DG", "DC", "DC", "DD"], ["MDC", "MDC"], ["AG", "MOC", "AD"], ["BU"]],
    "4-4-2": [["GB"], ["DG", "DC", "DC", "DD"], ["AG", "MC", "MC", "AD"], ["BU", "BU"]],
    "3-5-2": [["GB"], ["DC", "DC", "DC"], ["DG", "MC", "MDC", "MC", "DD"], ["BU", "BU"]],
    "3-4-3": [["GB"], ["DC", "DC", "DC"], ["DG", "MC", "MC", "DD"], ["AG", "BU", "AD"]],
    "5-3-2": [["GB"], ["DG", "DC", "DC", "DC", "DD"], ["MC", "MDC", "MC"], ["BU", "BU"]],
    "4-1-2-1-2": [["GB"], ["DG", "DC", "DC", "DD"], ["MDC"], ["MC", "MC"], ["MOC"], ["BU", "BU"]],
}
DEFAULT_FORMATION = "4-3-3"


def formation_slots(name: str) -> list[dict]:
    """Slots des titulaires : clés T0, T1, … (dans l'ordre gardien -> attaque)."""
    rows = FORMATIONS.get(name) or FORMATIONS[DEFAULT_FORMATION]
    out, i = [], 0
    for r, row in enumerate(rows):
        for c, code in enumerate(row):
            out.append({"key": f"T{i}", "code": code, "row": r, "col": c, "ncols": len(row), "nrows": len(rows), "starter": True})
            i += 1
    return out
