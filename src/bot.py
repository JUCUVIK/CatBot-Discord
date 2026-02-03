import os
import sys
from pathlib import Path
import logging
import discord
from discord.ext import commands
from dotenv import load_dotenv
from keep_alive import keep_alive

# Asegurar que el directorio `src` está en sys.path cuando se ejecuta desde la raíz
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cat import fetch_cat_images, search_breeds

# Basic logging
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# Load config
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
PREFIX = os.getenv('COMMAND_PREFIX', '!')

# Intents
intents = discord.Intents.default()
intents.guilds = True
intents.messages = True
intents.message_content = True

# Bot
activity = discord.Activity(type=discord.ActivityType.watching, name=f"Gatos | {PREFIX}cat")
bot = commands.Bot(command_prefix=PREFIX, intents=intents, activity=activity)


@bot.event
async def on_ready():
    logger.info('------------------------------------')
    logger.info(f'🤖 Bot conectado como: {bot.user}')
    logger.info(f'🆔 ID: {bot.user.id}')
    logger.info('------------------------------------')


@bot.command(name='cat')
async def cat(ctx, *args):
    """
    Busca fotos de gatos usando TheCatAPI (SFW).
    Uso flexible:
    - `!cat` → 1 gato aleatorio
    - `!cat siamese 3` → 3 gatos de la raza Siamese
    """
    # Parse args: último arg puede ser cantidad
    amount = 1
    query_parts = []
    if args:
        try:
            possible_amount = int(args[-1])
            amount = possible_amount
            query_parts = list(args[:-1])
        except Exception:
            query_parts = list(args)

    if amount < 1:
        amount = 1
    if amount > 10:
        amount = 10
        await ctx.send("⚠️ Máximo 10 imágenes a la vez.")

    query = ' '.join(query_parts).strip()

    loading_embed = discord.Embed(
        description=f"😺 Buscando gatitos...\nFiltro: `{query or 'aleatorio'}` | Cantidad: `{amount}`",
        color=discord.Color.blurple(),
    )
    status_msg = await ctx.send(embed=loading_embed)

    try:
        images = await fetch_cat_images(query=query, amount=amount)

        if not images:
            error_embed = discord.Embed(
                title="❌ Sin resultados",
                description="No encontré gatos con ese filtro. Prueba con otra raza o déjalo vacío.",
                color=discord.Color.orange(),
            )
            await status_msg.edit(embed=error_embed)
            return

        await status_msg.delete()
        for i, url in enumerate(images):
            embed = discord.Embed(color=discord.Color.green())
            embed.set_image(url=url)

            footer_icon = None
            try:
                footer_icon = ctx.author.avatar.url if ctx.author.avatar else None
            except Exception:
                footer_icon = None

            embed.set_footer(
                text=f"Gato {i+1} de {len(images)} • Pedido por {ctx.author.display_name}",
                icon_url=footer_icon,
            )

            embed.description = f"[🔗 Abrir en navegador]({url})"
            await ctx.send(embed=embed)

    except Exception as e:
        logger.exception('Error en comando cat')
        try:
            await status_msg.edit(content=f"💥 Error: {e}")
        except Exception:
            pass


@bot.command(name='catlist')
async def catlist(ctx, query: str = ''):
    """
    Sugiere razas de gatos a partir de un prefijo.
    """
    msg = await ctx.send(f"🔎 Buscando razas que empiecen por `{query}`...")

    try:
        breeds_found = await search_breeds(query)

        if not breeds_found:
            embed = discord.Embed(
                title="❌ Sin resultados",
                description="No encontré razas con ese prefijo.",
                color=discord.Color.red()
            )
            await msg.edit(content=None, embed=embed)
            return

        description_text = "\n".join(breeds_found)
        embed = discord.Embed(
            title=f"🏷️ Razas encontradas para: '{query}'",
            description=description_text,
            color=discord.Color.blue()
        )
        embed.set_footer(text="Tip: Usa !cat <nombre> para ver fotos de esa raza")

        await msg.edit(content=None, embed=embed)

    except Exception:
        logger.exception('Error en comando catlist')
        await msg.edit(content="💥 Error buscando razas.")


if __name__ == '__main__':
    if not TOKEN:
        logger.error('Falta el DISCORD_TOKEN en el archivo .env')
    else:
        try:
            logger.info('Iniciando bot...')
            keep_alive()
            bot.run(TOKEN)
        except Exception:
            logger.exception('Fallo al iniciar el bot')