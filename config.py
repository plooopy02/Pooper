import os

from dotenv import load_dotenv


load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")


def _load_discord_ids(variable_name):
    configured_ids = os.getenv(variable_name, "")
    if not configured_ids.strip():
        return set()

    discord_ids = set()
    for configured_id in configured_ids.split(","):
        configured_id = configured_id.strip()
        try:
            discord_id = int(configured_id)
        except ValueError as error:
            raise ValueError(
                f"{variable_name} must be a comma-separated list of positive "
                f"Discord IDs; found {configured_id!r}."
            ) from error

        if discord_id <= 0:
            raise ValueError(
                f"{variable_name} must be a comma-separated list of positive "
                f"Discord IDs; found {configured_id!r}."
            )

        discord_ids.add(discord_id)

    return discord_ids


ALLOWED_USERS = _load_discord_ids("ALLOWED_USER_IDS")
POOPLE_CHANNEL_IDS = _load_discord_ids("POOPLE_CHANNEL_IDS")
