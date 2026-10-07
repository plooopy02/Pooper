import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

import commands as poop_commands
from utils import poopify_text


# Load environment variables
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")


if TOKEN is None:
    raise ValueError(
        "Discord token not found. Make sure DISCORD_TOKEN is set in your .env file."
    )


# Discord intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True


# Create bot
bot = commands.Bot(
    command_prefix="!",
    intents=intents
)


# Load commands
poop_commands.setup_commands(bot)


@bot.event
async def on_ready():
    print("--------------------------------")
    print(f"Logged in as: {bot.user}")
    print(f"Bot ID: {bot.user.id}")
    print("Poop Bot is ready!")
    print("--------------------------------")


@bot.event
async def on_message(message):

    # Ignore bots
    if message.author.bot:
        return

    # Process commands, but don't poopify command messages
    if message.content.startswith("!"):
        await bot.process_commands(message)
        return

    # Ignore direct messages
    # The targeting system is server-based
    if message.guild is None:
        return

    # Get targets for this specific server
    server_targets = poop_commands.TARGET_USERS.get(
        message.guild.id,
        set()
    )

    # Ignore users who aren't targeted
    if message.author.id not in server_targets:
        return

    # Ignore empty messages
    if not message.content.strip():
        return

    # Transform message
    transformed_message, replaced_something = poopify_text(
        message.content
    )

    # Only send if something actually changed
    if not replaced_something:
        return

    await message.channel.send(
        transformed_message
    )


@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.MemberNotFound):

        await ctx.send(
            "❌ I couldn't find that user. Try mentioning them."
        )


    elif isinstance(error, commands.MissingRequiredArgument):

        # Gives a more useful message depending on the command
        if ctx.command and ctx.command.name == "stoppoop":
            await ctx.send(
                "❌ Mention the user you want to stop poopifying. "
                "Example: `!stoppoop @user`"
            )

        elif ctx.command and ctx.command.name == "poopify":
            await ctx.send(
                "❌ Mention someone. Example: `!poopify @user`"
            )

        else:
            await ctx.send(
                "❌ This command is missing an argument."
            )


    elif isinstance(error, commands.CommandNotFound):

        return


    else:
        raise error


bot.run(TOKEN)