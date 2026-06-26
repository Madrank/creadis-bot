import discord, os
from discord import app_commands
import random
import asyncio

TOKEN = os.getenv("DISCORD_TOKEN", "TON_TOKEN_ICI")
GUILD_ID = int(os.getenv("GUILD_ID", "1519977639367147630"))

RESSOURCES = {
    "python": {
        "docs": "https://docs.python.org/fr/3/",
        "tutos": [
            ("Automate the Boring Stuff", "https://automatetheboringstuff.com/"),
            ("Real Python", "https://realpython.com/"),
            ("Python Cheatsheet", "https://quickref.me/python.html"),
        ],
    },
    "javascript": {
        "docs": "https://developer.mozilla.org/fr/docs/Web/JavaScript",
        "tutos": [
            ("FreeCodeCamp JS", "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/"),
            ("JavaScript.info", "https://javascript.info/"),
            ("Node.js docs", "https://nodejs.org/docs/latest/api/"),
        ],
    },
    "react": {
        "docs": "https://react.dev/",
        "tutos": [
            ("Next.js", "https://nextjs.org/docs"),
            ("React Tutorial", "https://react.dev/learn"),
        ],
    },
    "docker": {
        "docs": "https://docs.docker.com/",
        "tutos": [
            ("Docker Compose", "https://docs.docker.com/compose/"),
            ("Play with Docker", "https://labs.play-with-docker.com/"),
        ],
    },
    "git": {
        "docs": "https://git-scm.com/doc",
        "tutos": [
            ("Learn Git Branching", "https://learngitbranching.js.org/"),
            ("GitHub Skills", "https://skills.github.com/"),
        ],
    },
    "rust": {
        "docs": "https://doc.rust-lang.org/book/",
        "tutos": [
            ("Rust by Example", "https://doc.rust-lang.org/stable/rust-by-example/"),
            ("Rustlings", "https://github.com/rust-lang/rustlings"),
        ],
    },
}

TIPS = [
    "Utilise `if __name__ == '__main__'` en Python pour que ton script soit importable sans s'exécuter.",
    "`git stash` sauvegarde tes modifications temporairement sans les commit.",
    "En Rust, `unwrap()` est pratique mais préfère `match` ou `?` pour la gestion d'erreurs.",
    "Docker : préfère les images slim (python:3.11-slim) pour réduire la taille.",
    "En JavaScript, `===` compare valeur ET type, `==` fait coercion.",
    "React : utilise `useMemo` et `useCallback` uniquement si tu as un problème de perf mesuré.",
    "La règle d'or : **ton code doit être lisible par quelqu'un qui n'est pas toi**.",
    "Un bon commit message : verbe impératif + pourquoi, pas quoi. Ex: `fix: gère le cas où l'API timeout`",
    "`f-string` en Python 3.6+ est plus lisible et plus rapide que `%` ou `.format()`.",
    "En Go, les goroutines sont légères : tu peux en lancer des milliers sans souci.",
]

COURSES = {
    "python": {
        "title": "🐍 Apprendre Python",
        "resources": [
            "[Débutant] Python au lycée : https://python.lycee.free.fr/",
            "[Intermédiaire] Real Python : https://realpython.com/",
            "[Projet] Automate the Boring Stuff : https://automatetheboringstuff.com/",
            "[Exercices] Codewars Python : https://www.codewars.com/",
            "[Certification] freeCodeCamp Python : https://www.freecodecamp.org/learn/scientific-computing-with-python/",
        ],
    },
    "web": {
        "title": "🌐 Développement Web",
        "resources": [
            "[Débutant] The Odin Project : https://www.theodinproject.com/",
            "[HTML/CSS] MDN Learn : https://developer.mozilla.org/fr/docs/Learn",
            "[JS] JavaScript.info : https://javascript.info/",
            "[React] Official Tutorial : https://react.dev/learn",
            ["[Fullstack] FreeCodeCamp : https://www.freecodecamp.org/learn/"],
        ],
    },
    "devops": {
        "title": "⚙️ DevOps",
        "resources": [
            "[Linux] Linux Journey : https://linuxjourney.com/",
            "[Docker] Docker Curriculum : https://docker-curriculum.com/",
            "[CI/CD] GitHub Actions docs : https://docs.github.com/en/actions",
            "[Infra] Roadmap DevOps : https://roadmap.sh/devops",
        ],
    },
}

INTENTS = discord.Intents.default()
INTENTS.message_content = True
INTENTS.members = True


class CREADISBot(discord.Client):
    def __init__(self):
        super().__init__(intents=INTENTS)
        self.tree = app_commands.CommandTree(self)
        self.daily_channel_id = None

    async def setup_hook(self):
        await self.tree.sync(guild=discord.Object(id=GUILD_ID))
        print("Commandes slash synchronisées")

    async def on_ready(self):
        print(f"{self.user} est connecté")
        self.daily_channel_id = self._find_ressources_channel()
        if self.daily_channel_id:
            self.loop.create_task(self.daily_tip_loop())

    def _find_ressources_channel(self):
        guild = self.get_guild(GUILD_ID)
        if not guild:
            return None
        for ch in guild.text_channels:
            if "ressource" in ch.name or "general" in ch.name:
                return ch.id
        return guild.text_channels[0].id if guild.text_channels else None

    async def daily_tip_loop(self):
        await self.wait_until_ready()
        while not self.is_closed():
            now = discord.utils.utcnow()
            target = now.replace(hour=9, minute=0, second=0, microsecond=0)
            if now >= target:
                target += discord.utils.timedelta(days=1)
            await discord.utils.sleep_until(target)
            channel = self.get_channel(self.daily_channel_id)
            if channel:
                tip = random.choice(TIPS)
                embed = discord.Embed(
                    title="💡 Astuce du jour",
                    description=tip,
                    color=0xF1C40F,
                    footer="Astuce quotidienne CREADIS",
                )
                await channel.send(embed=embed)

    async def on_message(self, message):
        if message.author.bot:
            return
        code_blocks = message.content.count("```")
        if code_blocks > 0 and code_blocks % 2 != 0:
            await message.reply(
                "⚠️ Il manque un **\`\`\`** pour fermer ton bloc de code ! "
                "Utilise ````langage\\n ton code \\n````"
            )


bot = CREADISBot()


@bot.tree.command(
    name="ping",
    description="Voir la latence du bot",
    guild=discord.Object(id=GUILD_ID),
)
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong ! `{latency}ms`")


@bot.tree.command(
    name="docs",
    description="Obtenir le lien de documentation d'un langage/outil",
    guild=discord.Object(id=GUILD_ID),
)
@app_commands.describe(sujet="Langage ou outil (python, js, react, docker, git, rust)")
async def docs(interaction: discord.Interaction, sujet: str):
    sujet = sujet.lower().strip()
    if sujet in RESSOURCES:
        data = RESSOURCES[sujet]
        embed = discord.Embed(
            title=f"📖 Documentation {sujet.title()}",
            url=data["docs"],
            color=0x3498DB,
        )
        embed.add_field(name="🔗 Lien", value=data["docs"], inline=False)
        embed.set_footer(text="Documentation officielle")
        await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message(
            f"❌ Langage `{sujet}` pas trouvé. Disponibles : {', '.join(RESSOURCES.keys())}",
            ephemeral=True,
        )


@bot.tree.command(
    name="cours",
    description="Obtenir une liste de cours pour un sujet",
    guild=discord.Object(id=GUILD_ID),
)
@app_commands.describe(sujet="Sujet : python, web, devops")
async def cours(interaction: discord.Interaction, sujet: str):
    sujet = sujet.lower().strip()
    if sujet in COURSES:
        data = COURSES[sujet]
        embed = discord.Embed(title=data["title"], color=0x2ECC71)
        embed.add_field(
            name="📚 Ressources",
            value="\n".join(data["resources"]),
            inline=False,
        )
        embed.set_footer(text="Bonne formation !")
        await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message(
            f"❌ Sujet `{sujet}` pas trouvé. Disponibles : {', '.join(COURSES.keys())}",
            ephemeral=True,
        )


@bot.tree.command(
    name="stats",
    description="Afficher les stats du serveur",
    guild=discord.Object(id=GUILD_ID),
)
async def stats(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title=f"📊 Stats de {guild.name}", color=0x9B59B6)
    embed.add_field(name="👥 Membres", value=guild.member_count, inline=True)
    embed.add_field(name="💬 Salons", value=len(guild.channels), inline=True)
    embed.add_field(name="🎭 Rôles", value=len(guild.roles), inline=True)
    embed.add_field(name="🚀 Créé le", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="👑 Propriétaire", value=guild.owner.mention, inline=True)
    embed.set_footer(text="CREADIS Bot")
    await interaction.response.send_message(embed=embed)


@bot.tree.command(
    name="ressource",
    description="Obtenir une ressource aléatoire",
    guild=discord.Object(id=GUILD_ID),
)
async def ressource(interaction: discord.Interaction):
    lang = random.choice(list(RESSOURCES.keys()))
    data = RESSOURCES[lang]
    tuto = random.choice(data["tutos"])
    embed = discord.Embed(
        title=f"🎲 Ressource : {lang.title()}",
        description=f"[{tuto[0]}]({tuto[1]})",
        color=0xE67E22,
        footer="Utilise /docs <langage> pour la doc officielle",
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(
    name="tip",
    description="Astuce de programmation aléatoire",
    guild=discord.Object(id=GUILD_ID),
)
async def tip(interaction: discord.Interaction):
    tip = random.choice(TIPS)
    embed = discord.Embed(
        title="💡 Astuce",
        description=tip,
        color=0xF1C40F,
    )
    await interaction.response.send_message(embed=embed)


if __name__ == "__main__":
    bot.run(TOKEN)
