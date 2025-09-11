from pathlib import Path
from dotenv import load_dotenv, find_dotenv
import os
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

# Explicitly find and load the correct .env
dotenv_path = find_dotenv(".env", raise_error_if_not_found=True)
print("Loading .env from:", dotenv_path)
load_dotenv(dotenv_path, override=True)  # override ensures old values are replaced

mongo_url = os.environ.get('MONGO_URL')
db_name = os.environ.get('DB_NAME')

print("Mongo URL:", mongo_url)
print("DB Name:", db_name)

client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

async def test():
    try:
        collections = await db.list_collection_names()
        print("Connected! Collections:", collections)
    except Exception as e:
        print("Connection failed:", e)

asyncio.run(test())
