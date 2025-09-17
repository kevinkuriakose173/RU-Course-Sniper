import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

# Rutgers SOC API for Fall 2025, CS (01:198)
RUTGERS_API = "https://sis.rutgers.edu/soc/api/courses.json?year=2025&term=9&campus=NB&subject=198"
