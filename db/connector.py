import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

import os

import mariadb
import sqlalchemy

from mariadb import Connection
from dotenv import load_dotenv

load_dotenv()

db_config = {
    'host': os.getenv('MARIADB_HOST'),
    'user': os.getenv('MARIADB_USER'),
    'password': os.getenv('MARIADB_PASS'),
    # Port needs to be an integer. We default to 3306 if not found.
    'port': int(os.getenv('MARIADB_PORT', 3306)),
    'database': os.getenv('MARIADB_DATABASE')
}


def connect() -> Connection:
    db = mariadb.connect(**db_config)
    return db

conn_string = f"mariadb+mariadbconnector://{db_config["user"]}:{db_config["password"]}@{db_config["host"]}:{db_config["port"]}/{db_config["database"]}"
db_engine = sqlalchemy.create_engine(conn_string)
