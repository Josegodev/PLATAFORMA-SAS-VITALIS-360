import os


DB_PATH = os.getenv("VITALIS_DB_PATH", "./data/vitalis.db")
ALLOWED_ORIGINS = os.getenv("VITALIS_ALLOWED_ORIGINS", "http://localhost:5173").split(",")
