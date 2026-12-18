import asyncio
from collections import defaultdict, deque
import logging
import random
from pathlib import Path
import shutil

import discord
import yt_dlp
from wordfreq import top_n_list

from config import ALLOWED_USERS, POOPLE_CHANNEL_IDS


logger = logging.getLogger(__name__)
CARD_IMAGE_PATH = Path(__file__).resolve().parent / "cards" / "bloodmoon_ursaluna_ex.png"
NOT_POOP_CARD_IMAGE_PATH = Path(__file__).resolve().parent / "cards" / "grimmsnarl_ex.png"
DOGGIE_CHANNEL_URL = "https://www.youtube.com/@DoggieDasher"
DOGGIE_LIVE_URL = f"{DOGGIE_CHANNEL_URL}/live"
SNEAKERS_REEL_URL = "https://www.instagram.com/reels/DSYH6ygCQ6G/"
POOPLE_TARGET = "poop"
POOPLE_WORDS = {
    word
    for word in top_n_list("en", 50000)
    if len(word) == 4 and word.isalpha()
}
POOPLE_WORDS.update({
    "risk", "rise", "rose", "pose", "pome", "pomp", "poop",
    "fire", "five", "dive", "dove", "love", "lope", "pope",
    "cart", "card", "cord", "word", "wood", "wool", "pool",
    "mate", "male", "pale", "pole", "poll",
})
POOPLE_MIN_START_DISTANCE = 3
POOPLE_MAX_START_DISTANCE = 10


# Structure:
# {
#     server_id: {user_id_1, user_id_2, ...}
# }
TARGET_USERS = {}
POOPLE_GAMES = {}


def build_poople_start_words():
    word_patterns = defaultdict(list)

    for word in POOPLE_WORDS:
        for index in range(4):
            pattern = f"{word[:index]}_{word[index + 1:]}"
            word_patterns[pattern].append(word)

    distances = {POOPLE_TARGET: 0}
    words_to_visit = deque([POOPLE_TARGET])

    while words_to_visit:
        current_word = words_to_visit.popleft()
        current_distance = distances[current_word]

        for index in range(4):
            pattern = f"{current_word[:index]}_{current_word[index + 1:]}"

            for neighbor in word_patterns[pattern]:
                if neighbor not in distances:
                    distances[neighbor] = current_distance + 1
                    words_to_visit.append(neighbor)

    eligible_words = [
        word
        for word, distance in distances.items()
        if POOPLE_MIN_START_DISTANCE <= distance <= POOPLE_MAX_START_DISTANCE
    ]

    return tuple(sorted(eligible_words))


POOPLE_START_WORDS = build_poople_start_words()


def poople_start_word():
    return random.choice(POOPLE_START_WORDS)


def one_letter_different(first_word, second_word):
    return sum(
        first_character != second_character
        for first_character, second_character in zip(first_word, second_word)
    ) == 1


def check_doggie_live():
    options = {
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 10,
    }

    try:
        with yt_dlp.YoutubeDL(options) as youtube:
            stream = youtube.extract_info(DOGGIE_LIVE_URL, download=False)
    except yt_dlp.utils.DownloadError as error:
        if "not currently live" in str(error):
            return None
        raise

    if stream.get("is_live") is True or stream.get("live_status") == "is_live":
        return stream.get("webpage_url") or DOGGIE_LIVE_URL

    return None


def get_instagram_audio(url):
    options = {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 15,
    }

    with yt_dlp.YoutubeDL(options) as youtube:
        return youtube.extract_info(url, download=False)


def is_allowed_user(ctx):
    return ctx.author.id in ALLOWED_USERS


def setup_commands(bot):
    disconnecting_voice_clients = set()

    async def disconnect_after_playback(guild, voice_client):
        if (
            id(voice_client) not in disconnecting_voice_clients
            and guild.voice_client is voice_client
            and voice_client.is_connected()
            and not voice_client.is_playing()
        ):
            await voice_client.disconnect()

    @bot.command()
    async def poople(ctx, guess: str = None):
        if ctx.channel.id not in POOPLE_CHANNEL_IDS:
            return

        game_key = (ctx.guild.id if ctx.guild else None, ctx.author.id)
        game = POOPLE_GAMES.get(game_key)
        requested_new_game = guess is not None and guess.lower().strip() == "new"

        if requested_new_game or (guess is None and game and game["won"]):
            game = None
            guess = None

        if game is None:
            start_word = poople_start_word()
            game = {
                "current": start_word,
                "guesses": [start_word],
                "won": False,
            }
            POOPLE_GAMES[game_key] = game

        if guess is None:
            if game["won"]:
                await ctx.send(
                    f"💩 You already reached **POOP** in "
                    f"{len(game['guesses']) - 1} guesses."
                )
                return

            await ctx.send(
                f"💩 Your Poople starts at **{game['current'].upper()}**. "
                "Use `!poople WORD` to change one letter, or "
                "`!poople new` for a new puzzle."
            )
            return

        guess = guess.lower().strip()

        if game["won"]:
            await ctx.send("💩 You already solved this Poople. Use `!poople new` to play again.")
            return

        if guess not in POOPLE_WORDS:
            await ctx.send("❌ That doesn't look like a recognized four-letter word.")
            return

        if not one_letter_different(game["current"], guess):
            await ctx.send(
                f"❌ **{guess.upper()}** must differ from "
                f"**{game['current'].upper()}** by exactly one letter."
            )
            return

        game["current"] = guess
        game["guesses"].append(guess)

        if guess == POOPLE_TARGET:
            game["won"] = True
            await ctx.send(
                f"🎉 You reached **POOP** in "
                f"{len(game['guesses']) - 1} guesses!"
            )
            return

        await ctx.send(
            f"✅ **{guess.upper()}** accepted. Your next word must change "
            f"one letter from **{guess.upper()}**."
        )

    @bot.command()
    async def doggie(ctx):
        try:
            live_url = await asyncio.to_thread(check_doggie_live)
        except Exception:
            await ctx.send(
                "❌ I couldn't check Doggie's live status right now."
            )
            return

        if live_url:
            await ctx.send(
                f"🔴 Doggie is live! {live_url}"
            )
            return

        await ctx.send(
            f"⚫ Doggie is not live right now. {DOGGIE_CHANNEL_URL}"
        )

    @bot.command()
    async def sneakers(ctx):
        if ctx.guild is None:
            await ctx.send("❌ Run this command in a server.")
            return

        if ctx.author.voice is None or ctx.author.voice.channel is None:
            await ctx.send("❌ Join a voice channel first.")
            return

        if shutil.which("ffmpeg") is None:
            await ctx.send(
                "❌ FFmpeg isn't installed or isn't on the bot's PATH. "
                "Install FFmpeg and restart the bot."
            )
            return

        try:
            info = await asyncio.to_thread(
                get_instagram_audio,
                SNEAKERS_REEL_URL,
            )
        except yt_dlp.utils.DownloadError:
            await ctx.send(
                "❌ I couldn't retrieve that Reel. It may be private, "
                "unavailable, or require an Instagram login."
            )
            return

        audio_url = info.get("url") if info else None
        if not audio_url:
            await ctx.send("❌ The Reel didn't provide a playable audio stream.")
            return

        voice_client = ctx.guild.voice_client
        try:
            if voice_client is None:
                voice_client = await ctx.author.voice.channel.connect()
            elif voice_client.channel != ctx.author.voice.channel:
                await voice_client.move_to(ctx.author.voice.channel)
        except discord.Forbidden as error:
            logger.warning(
                "Voice connection denied in guild %s, channel %s: %s",
                ctx.guild.id,
                ctx.author.voice.channel.id,
                error,
            )
            await ctx.send("❌ Couldn't connect to voice.")
            return
        except (asyncio.TimeoutError, OSError, discord.ClientException):
            logger.exception(
                "Voice connection failed in guild %s, channel %s",
                ctx.guild.id,
                ctx.author.voice.channel.id,
            )
            await ctx.send("❌ Couldn't connect to voice.")
            return

        if voice_client.is_playing() or voice_client.is_paused():
            voice_client.stop()

        def on_audio_finished(_error):
            bot.loop.call_soon_threadsafe(
                lambda: bot.loop.create_task(
                    disconnect_after_playback(ctx.guild, voice_client)
                )
            )

        source = None
        try:
            source = discord.FFmpegPCMAudio(
                audio_url,
                before_options=(
                    "-reconnect 1 -reconnect_streamed 1 "
                    "-reconnect_delay_max 5"
                ),
                options="-vn",
            )
            voice_client.play(source, after=on_audio_finished)
        except (OSError, discord.ClientException):
            logger.exception(
                "Failed to start audio playback in guild %s",
                ctx.guild.id,
            )
            if source is not None:
                source.cleanup()

            disconnecting_voice_clients.add(id(voice_client))
            try:
                if voice_client.is_connected():
                    await voice_client.disconnect()
            finally:
                disconnecting_voice_clients.discard(id(voice_client))

            await ctx.send("❌ Couldn't play audio.")
            return

    @bot.command()
    async def stop(ctx):
        if ctx.guild is None:
            await ctx.send("❌ Run this command in a server.")
            return

        voice_client = ctx.guild.voice_client
        if voice_client is None:
            await ctx.send("❌ I'm not in a voice channel.")
            return

        voice_client_id = id(voice_client)
        if voice_client_id in disconnecting_voice_clients:
            return

        disconnecting_voice_clients.add(voice_client_id)
        try:
            if voice_client.is_playing() or voice_client.is_paused():
                voice_client.stop()

            await voice_client.disconnect()
        finally:
            disconnecting_voice_clients.discard(voice_client_id)

        await ctx.send("⏹️ Playback stopped and I left the voice channel.")

    @bot.command()
    async def poopcard(ctx):

        if not CARD_IMAGE_PATH.is_file():
            await ctx.send("No card is poop 💩")
            return

        await ctx.send(
            "This card is poop 💩",
            file=discord.File(CARD_IMAGE_PATH)
        )

    @bot.command()
    async def notpoopcard(ctx):

        if not NOT_POOP_CARD_IMAGE_PATH.is_file():
            await ctx.send("The not-poop card image has not been added yet.")
            return

        await ctx.send(
            "This card is not poop.",
            file=discord.File(NOT_POOP_CARD_IMAGE_PATH)
        )

    @bot.command()
    async def poopify(ctx, member: discord.Member):

        if not is_allowed_user(ctx):
            await ctx.send(
                "❌ You don't have permission to use this command."
            )
            return

        # Get this server's target set.
        # If it doesn't exist yet, create it.
        server_targets = TARGET_USERS.setdefault(
            ctx.guild.id,
            set()
        )

        # Check if they're already targeted
        if member.id in server_targets:
            await ctx.send(
                f"💩 **{member.display_name}** is already being poopified."
            )
            return

        # Add the user
        server_targets.add(member.id)

        await ctx.send(
            f"💩 Poopify enabled for **{member.display_name}**."
        )


    @bot.command()
    async def stoppoop(ctx, member: discord.Member):

        if not is_allowed_user(ctx):
            await ctx.send(
                "❌ You don't have permission to use this command."
            )
            return

        server_targets = TARGET_USERS.get(
            ctx.guild.id,
            set()
        )

        if member.id not in server_targets:
            await ctx.send(
                f"❌ **{member.display_name}** is not currently being poopified."
            )
            return

        server_targets.remove(member.id)

        await ctx.send(
            f"💩 Poopify disabled for **{member.display_name}**."
        )


    @bot.command()
    async def stoppoopall(ctx):

        if not is_allowed_user(ctx):
            await ctx.send(
                "❌ You don't have permission to use this command."
            )
            return

        TARGET_USERS[ctx.guild.id] = set()

        await ctx.send(
            "💩 Poopify disabled for everyone in this server."
        )


    @bot.command()
    async def poopstatus(ctx):

        if not is_allowed_user(ctx):
            await ctx.send(
                "❌ You don't have permission to use this command."
            )
            return

        server_targets = TARGET_USERS.get(
            ctx.guild.id,
            set()
        )

        if not server_targets:
            await ctx.send(
                "💩 Nobody is currently being poopified."
            )
            return

        names = []

        for user_id in server_targets:
            member = ctx.guild.get_member(user_id)

            if member is not None:
                names.append(member.display_name)
            else:
                names.append(str(user_id))

        target_list = ", ".join(names)

        await ctx.send(
            f"💩 Currently poopifying: **{target_list}**"
        )