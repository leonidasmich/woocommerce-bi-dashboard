import os
from dotenv import load_dotenv

load_dotenv()

WC_API_URL=os.environ.get("WC_API_URL")
WC_API_KEY=os.environ.get("WC_API_KEY")
WC_API_SECRET=os.environ.get("WC_API_SECRET")

DB_PATH = "store.db"