"""Configuration statique + valeurs par défaut de /panel — Gestion SP by ¡BooP!"""
import os
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
DB_PATH = os.getenv("DB_PATH", "data/gestion_sp.db")
TZ = ZoneInfo("Europe/Paris")
SIGNATURE = "by ¡BooP!"


def _ids(name: str) -> list[int]:
    return [int(x) for x in os.getenv(name, "").replace(" ", "").split(",") if x.isdigit()]


OWNER_IDS = _ids("OWNER_IDS")
SYNC_GUILD_IDS = _ids("SYNC_GUILD_IDS")
MAIN_GUILD_ID = int(os.getenv("MAIN_GUILD_ID") or 0)
LOG_GUILD_ID = int(os.getenv("LOG_GUILD_ID") or 0)

FR_DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

# ───────────────────────── Réglages (tous modifiables via /panel) ─────────────────────────
DEFAULTS: dict[str, str] = {
    # Identité
    "bot_name": "Gestion SP",
    "club_name": "XI PROJECT",
    "game": "FIFA 27",
    "stream_text": "XI PROJECT • FIFA 27 | Gestion SP",
    "stream_url": "https://www.twitch.tv/xiproject",
    # Fonctionnalités (1 = activée)
    "feat_auto_cycle": "1", "feat_lock": "1",
    "feat_reminder_dm": "1", "feat_reminder_channel": "1",
    "feat_close_dm": "1", "feat_close_channel": "1",
    "feat_thanks_dm": "1", "feat_sanctions": "1", "feat_kick": "1",
    "feat_absence": "1", "feat_paypal": "1", "feat_support": "1",
    "feat_reports": "1", "feat_logs": "1", "feat_sanction_post": "1", "feat_sanction_manual": "1",
    "feat_composition": "1", "feat_comp_sanction": "1", "feat_comp_notify": "1", "feat_comp_dm": "1",
    # Horaires / seuils (Europe/Paris)
    "reminder_time": "13:00", "close_time": "16:00",
    "publish_day": "dimanche", "publish_time": "00:00",
    # « Jeudi soir à 00h00 » = minuit à la fin du jeudi = vendredi 00:00
    "delete_day": "vendredi", "delete_time": "00:00",
    "av_days": "dimanche,lundi,mardi,mercredi,jeudi",
    "default_start": "21:00", "default_end": "23:00",
    "sanction_threshold": "3",
    # Salons (ID) et rôles (ID) — vides tant que non configurés
    "av_channel": "", "general_channel": "", "ticket_channel": "", "sanction_channel": "",
    "comp_channel": "", "comp_confirm_channel": "", "log_comp": "",
    "log_av": "", "log_dm": "", "log_close": "", "log_absence": "",
    "log_ticket": "", "log_system": "", "log_report": "",
    "player_role": "", "exempt_role": "", "staff_role": "",
    # Mention à l'ouverture d'un ticket : "everyone", "none" ou ID d'un rôle
    "ticket_ping_role": "everyone", "coach_role": "",
    # Compositions (Europe/Paris)
    "comp_publish_time": "16:00", "comp_deadline_time": "18:00", "comp_min_delay": "60",
    "comp_starters": "11", "comp_subs": "7",
    # Divers
    "av_extra": "",
    "paypal_link": "https://paypal.me/",
    "last_publish_key": "",
    # ───────── Textes (placeholders : {user} {name} {day} {date} {start} {end} {close_time}
    # {reminder_time} {sanctions} {threshold} {club} {bot} {game} {reason} {missing} {link}) ─────────
    "av_explain": (
        "📖 **Comment ça marche ?**\n"
        "• Clique sur ✅ **Accepter** ou ❌ **Refuser** sous chaque jour.\n"
        "• Tu peux changer d'avis tant que c'est ouvert.\n"
        "• 🔒 **Fermeture à {close_time}** (heure de Paris) le jour même : après, plus aucune réponse ni modification.\n"
        "• ⚠️ Pas de réponse à temps = **1 sanction** — **{threshold} sanctions = expulsion**.\n"
        "• 🩹 Absence prévue ? Utilise `/absence`."
    ),
    "msg_thanks_accept": (
        "✅ Merci {user} ! Ta **présence** est enregistrée pour **{day} {date}** ({start} – {end}).\n"
        "Tu peux encore modifier ta réponse jusqu'à **{close_time}**."
    ),
    "msg_thanks_refuse": (
        "❌ Merci {user}, ton **indisponibilité** est enregistrée pour **{day} {date}**.\n"
        "Tu peux encore modifier ta réponse jusqu'à **{close_time}**."
    ),
    "msg_closed": (
        "🔒 Les disponibilités du **{day} {date}** sont **fermées** depuis {close_time}. "
        "Tu ne peux plus t'inscrire ni modifier ta réponse."
    ),
    "msg_remind_dm": (
        "⏰ Salut {user} ! Tu n'as **pas encore** mis ta disponibilité pour **{day} {date}** ({start} – {end}).\n"
        "Réponds **avant {close_time}** (heure de Paris) : {link}"
    ),
    "msg_remind_channel": (
        "⏰ **Rappel — {day} {date}**\n{missing}\n"
        "Vous n'avez pas encore mis votre disponibilité. Merci de répondre **avant {close_time}** (heure de Paris) !"
    ),
    "msg_close_dm": (
        "🔒 Les disponibilités du **{day} {date}** sont **fermées** et tu n'as pas répondu à temps."
    ),
    "msg_sanction_dm": (
        "⚠️ **Sanction appliquée : {sanctions}/{threshold}.** "
        "À {threshold} sanctions, tu seras expulsé de **{club}**."
    ),
    "msg_close_channel": (
        "🔒 **Disponibilités du {day} {date} fermées.**\n"
        "Sans réponse à temps : {missing}"
    ),
    "msg_sanction_channel": (
        "⚠️ **Sanctions — {day} {date}**\n"
        "Voici les membres qui n'ont **pas mis leur disponibilité** à temps. "
        "Le chiffre indique leur nombre de sanctions (**{threshold} = expulsion**) :"
    ),
    "msg_sanction_footer": (
        "💬 Une erreur dans ta sanction ? Écris-moi en **message privé** : "
        "je te réponds et le staff vérifiera ta situation."
    ),
    "msg_sanction_manual_dm": (
        "⚠️ Une **sanction** t'a été appliquée par le staff de **{club}**.\n"
        "**Motif :** {reason}\n**Total : {sanctions}/{threshold}** — à {threshold} sanctions, tu seras expulsé."
    ),
    "msg_sanction_removed_dm": (
        "✅ Une sanction t'a été **retirée** par le staff de **{club}**.\n"
        "**Motif :** {reason}\n**Total : {sanctions}/{threshold}**"
    ),
    "msg_absence_deleted": "🗑️ Absence supprimée : {date}. Tu seras de nouveau suivi pour ces jours.",
    "msg_comp_dm": (
        "⚽ Salut {user} ! Tu es **{role}** pour le match du **{day} {date}** ({start} – {end}).\n"
        "Confirme ta place **avant {deadline}** (heure de Paris) : {link}\n"
        "Sans réponse avant cette heure, tu recevras une sanction."
    ),
    "msg_comp_refuse_coach": "❌ **{name}** a refusé la composition du **{day} {date}**. Pense à le remplacer : {link}",
    "msg_comp_sanction_dm": "🔒 Tu n'as **pas confirmé** la composition du **{day} {date}** avant {deadline}.",
    "msg_comp_sanction_channel": (
        "⚠️ **Sanctions — composition du {day} {date}**\n"
        "Voici les joueurs sélectionnés qui n'ont **pas confirmé** leur place à temps. "
        "Le chiffre indique leur nombre de sanctions (**{threshold} = expulsion**) :"
    ),
    "msg_kick_dm": (
        "🚪 {user}, tu as été **exclu** de **{club}**.\n"
        "**Raison :** {reason}\n**Détail des sanctions :**\n{detail}"
    ),
    "msg_paypal": "💸 Tu peux soutenir l'équipe **{club}** via PayPal : {paypal_link}",
    "msg_absence_ok": (
        "🩹 Absence enregistrée {user} !\n**Période :** {date}\n**Motif :** {reason}\n"
        "Tu ne seras ni mentionné ni sanctionné pendant cette période."
    ),
    "support_greet": (
        "👋 Salut {user} ! Je suis **{bot}**, l'assistant de l'équipe **{club}** ⚽\n"
        "En quoi puis-je t'aider ? **Réponds en une seule phrase**, s'il te plaît."
    ),
    "support_ask": (
        "Est-ce que tu veux que je te mette en relation avec un membre du staff ? "
        "Réponds juste **oui** ou **non**."
    ),
    "support_no": "✅ Pas de souci, j'ai fermé ta demande. Réécris-moi quand tu veux !",
    "support_yes": "Je te mets en relation avec un membre du staff, veuillez patienter.",
    "support_invalid": "Réponds simplement par **oui** ou **non**, s'il te plaît.",
    "support_claimed": "🎫 **{staff}** a pris ton ticket en charge. Il te répond ici même, en message privé.",
    "support_closed": "🔒 Ton ticket a été **fermé** par le staff. Merci ! Écris-moi si tu as de nouveau besoin d'aide.",
}

FEATURES = [
    ("feat_auto_cycle", "Cycle auto (publication/suppression)"),
    ("feat_lock", "Verrouillage à l'heure de clôture"),
    ("feat_reminder_dm", "Rappel en MP"),
    ("feat_reminder_channel", "Rappel dans le salon général"),
    ("feat_close_dm", "MP de clôture"),
    ("feat_close_channel", "Message de clôture (salon général)"),
    ("feat_thanks_dm", "MP de remerciement"),
    ("feat_sanctions", "Sanctions automatiques"),
    ("feat_kick", "Expulsion automatique au seuil"),
    ("feat_absence", "Commande /absence"),
    ("feat_paypal", "Commande /paypal"),
    ("feat_support", "Support MP + tickets"),
    ("feat_sanction_post", "Publication des sanctions (salon)"),
    ("feat_sanction_manual", "Sanctions manuelles (commandes)"),
    ("feat_composition", "Système de composition"),
    ("feat_comp_sanction", "Sanctions de non-confirmation"),
    ("feat_comp_notify", "Alerte du coach si refus"),
    ("feat_comp_dm", "MP aux joueurs sélectionnés"),
    ("feat_reports", "Rapports par jour"),
    ("feat_logs", "Logs (serveur de logs)"),
]

MESSAGES = [
    ("av_explain", "Explication (message dispo)"),
    ("av_extra", "Ligne supplémentaire (message dispo)"),
    ("msg_thanks_accept", "MP remerciement : Accepté"),
    ("msg_thanks_refuse", "MP remerciement : Refusé"),
    ("msg_closed", "Réponse : dispos fermées"),
    ("msg_remind_dm", "Rappel 13h : MP"),
    ("msg_remind_channel", "Rappel 13h : salon général"),
    ("msg_close_dm", "Clôture 16h : MP"),
    ("msg_sanction_dm", "Clôture : ligne sanction (MP)"),
    ("msg_close_channel", "Clôture 16h : salon général"),
    ("msg_sanction_channel", "Sanctions : en-tête du message (salon)"),
    ("msg_sanction_footer", "Sanctions : phrase du bas (salon)"),
    ("msg_sanction_manual_dm", "Sanction manuelle : MP"),
    ("msg_sanction_removed_dm", "Sanction retirée : MP"),
    ("msg_absence_deleted", "Confirmation : absence supprimée"),
    ("msg_comp_dm", "Composition : MP de confirmation"),
    ("msg_comp_refuse_coach", "Composition : alerte refus (coach)"),
    ("msg_comp_sanction_dm", "Composition : MP de sanction"),
    ("msg_comp_sanction_channel", "Composition : en-tête des sanctions"),
    ("msg_kick_dm", "MP d'expulsion"),
    ("msg_paypal", "Commande /paypal"),
    ("paypal_link", "Lien PayPal"),
    ("msg_absence_ok", "Confirmation /absence"),
    ("support_greet", "Support : accueil"),
    ("support_ask", "Support : demande de mise en relation"),
    ("support_no", "Support : réponse « non »"),
    ("support_yes", "Support : réponse « oui »"),
    ("support_invalid", "Support : réponse invalide"),
    ("support_claimed", "Support : ticket pris en charge (MP)"),
    ("support_closed", "Support : ticket fermé (MP)"),
]

CHANNEL_KEYS = [
    ("av_channel", "Salon des disponibilités"),
    ("general_channel", "Salon général"),
    ("sanction_channel", "Salon des sanctions"),
    ("comp_channel", "Salon des compositions"),
    ("comp_confirm_channel", "Salon des confirmations (facultatif)"),
    ("ticket_channel", "Salon des tickets (staff)"),
    ("log_av", "Logs : disponibilités"),
    ("log_dm", "Logs : rappels / MP"),
    ("log_close", "Logs : clôtures / sanctions / kicks"),
    ("log_absence", "Logs : absences"),
    ("log_ticket", "Logs : tickets / support"),
    ("log_system", "Logs : commandes / erreurs"),
    ("log_report", "Rapports par jour"),
    ("log_comp", "Logs : compositions / profils"),
]

ROLE_KEYS = [
    ("player_role", "Rôle joueurs (suivis)"),
    ("exempt_role", "Rôle exempté (jamais sanctionné)"),
    ("staff_role", "Rôle staff (tickets / gestion)"),
    ("ticket_ping_role", "Mention à l'ouverture d'un ticket"),
    ("coach_role", "Rôle coach (compositions)"),
]
