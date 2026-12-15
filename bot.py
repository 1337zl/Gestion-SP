"""Gestion SP — bot Discord Club Pro XI PROJECT (FIFA 27)   by ¡BooP!"""
from __future__ import annotations

import logging
import traceback

import discord
from discord import app_commands
from discord.ext import commands

from cogs.availability import AvButton
from cogs.compositions import CompConfirmButton, CompOpenButton
from cogs.support import TicketButton
from config import SYNC_GUILD_IDS, TOKEN
from database import cfg, db
from utils import RED, err, mk_embed

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
EXTENSIONS = ["cogs.availability", "cogs.scheduler", "cogs.members", "cogs.support", "cogs.panel", "cogs.messaging", "cogs.help", "cogs.profiles", "cogs.compositions"]


class GestionSP(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True  # privilégié : à activer dans le portail développeur
        super().__init__(command_prefix=commands.when_mentioned, intents=intents, help_command=None)

    async def setup_hook(self):
        await db.connect()
        await cfg.load()
        for ext in EXTENSIONS:
            await self.load_extension(ext)
        self.add_dynamic_items(AvButton, TicketButton, CompConfirmButton, CompOpenButton)
        self.tree.on_error = self.on_tree_error
        await self.sync_commands()

    async def sync_commands(self):
        """Global par défaut ; par serveur si SYNC_GUILD_IDS (les commandes globales sont alors retirées : pas de doublons)."""
        if SYNC_GUILD_IDS:
            for gid in SYNC_GUILD_IDS:
                g = discord.Object(gid)
                self.tree.copy_global_to(guild=g)
                await self.tree.sync(guild=g)
            self.tree.clear_commands(guild=None)
            await self.tree.sync()
        else:
            await self.tree.sync()
        logging.info("Commandes / synchronisées.")

    async def apply_presence(self):
        try:
            await self.change_presence(activity=discord.Streaming(name=cfg.get("stream_text"), url=cfg.get("stream_url")), status=discord.Status.online)
        except Exception:
            logging.exception("Statut streaming")

    async def apply_identity(self, try_username: bool = False) -> str:
        name, notes = cfg.get("bot_name"), []
        for g in self.guilds:
            try:
                if g.me.nick != name:
                    await g.me.edit(nick=name)
            except discord.HTTPException:
                notes.append(f"Surnom non modifiable sur **{g.name}** (permission « Changer le pseudo »).")
        if try_username and self.user.name != name:
            try:
                await self.user.edit(username=name)
                notes.append("Nom d'utilisateur mis à jour.")
            except discord.HTTPException:
                notes.append("Nom d'utilisateur non modifié (limite Discord : 2 changements/heure). Change-le dans le portail développeur si besoin.")
        return "Surnom appliqué sur les serveurs." + ("\n" + "\n".join(notes) if notes else "")

    async def on_ready(self):
        await self.apply_presence()
        await self.apply_identity()
        logging.info("Connecté : %s (%d serveur(s))", self.user, len(self.guilds))

    async def send_log(self, key: str, embed: discord.Embed):
        if not cfg.bool("feat_logs"):
            return
        cid = cfg.int(key)
        ch = self.get_channel(cid) if cid else None
        if ch is None:
            return
        try:
            await ch.send(embed=embed)
        except discord.HTTPException:
            logging.warning("Log impossible dans %s", key)

    async def on_tree_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        tb = "".join(traceback.format_exception(type(error), error, error.__traceback__))[-1200:]
        logging.error(tb)
        await self.send_log("log_system", mk_embed("💥 Erreur de commande", f"`/{interaction.command.name if interaction.command else '?'}` par {interaction.user.mention}\n```{tb}```", RED, ts=True))
        msg = err("Une erreur est survenue. Le staff a été prévenu dans les logs.")
        try:
            if interaction.response.is_done():
                await interaction.followup.send(embed=msg, ephemeral=True)
            else:
                await interaction.response.send_message(embed=msg, ephemeral=True)
        except discord.HTTPException:
            pass

    async def on_guild_join(self, guild: discord.Guild):
        await self.apply_identity()


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("DISCORD_TOKEN manquant : copie .env.example en .env et remplis-le.")
    GestionSP().run(TOKEN, log_handler=None)
