# Poop Bot

A Discord bot that turns selected members' nouns and adjectives into poop-themed text, and includes card images, a word game, and a couple of media commands.

## Set up your own bot

1. Install Python and clone this repository. From the project folder, install the dependencies:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. In the [Discord Developer Portal](https://discord.com/developers/applications), create an application and add a bot under **Bot**. Copy its token and keep it secret.
3. Under **Bot > Privileged Gateway Intents**, enable **Message Content Intent** and **Server Members Intent**.
4. Under **OAuth2 > URL Generator**, select the `bot` scope and grant the permissions the bot needs: **View Channels**, **Send Messages**, and **Attach Files**. Also grant **Connect** and **Speak** if you want to use `!sneakers`. Open the generated URL to invite the bot to your server.
5. Copy `.env.example` to `.env` in the project folder, then fill in your bot token and the Discord IDs:

   ```env
   DISCORD_TOKEN=your_bot_token
   ALLOWED_USER_IDS=your_discord_user_id
   POOPLE_CHANNEL_IDS=your_channel_id,another_channel_id
   ```

   `ALLOWED_USER_IDS` controls who can use the poopification management commands. `POOPLE_CHANNEL_IDS` lists the channels where `!poople` responds. Both accept comma-separated IDs. To copy IDs in Discord, enable **User Settings > Advanced > Developer Mode**, then right-click a user or channel and choose **Copy ID**.
6. Start the bot:

   ```powershell
   python bot.py
   ```

The first use of text poopification may require NLTK's English POS tagger data. Install it with `python -m nltk.downloader averaged_perceptron_tagger_eng` if NLTK reports that it is missing.

## Commands

- `!poopify @user`, `!stoppoop @user`, `!stoppoopall`, and `!poopstatus` manage text poopification. These controls are limited to user IDs listed in `ALLOWED_USER_IDS`.
- `!poople` starts a word ladder to **POOP**; use `!poople WORD` to guess or `!poople new` to start over. It only responds in configured `POOPLE_CHANNEL_IDS`.
- `!poopcard` and `!notpoopcard` share the images in `cards/`.
- `!doggie` checks whether Doggie is live.
- `!sneakers` plays the configured Instagram Reel audio in your voice channel. FFmpeg must be installed and available on `PATH`; use `!stop` to disconnect.

### Voice connection troubleshooting

If `!sneakers` cannot connect, first check the bot's **Connect** and **Speak** permissions. On Windows, VPNs, proxies, or network restrictions can interrupt Discord voice connections. If Windows reports that an Application Control policy blocked FFmpeg, ask your administrator to approve a trusted FFmpeg executable; do not bypass the policy.
