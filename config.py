import os
from dotenv import load_dotenv

found_dotenv = load_dotenv()
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
BOT_PREFIX = "!"
