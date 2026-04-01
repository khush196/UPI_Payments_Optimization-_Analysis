"""
PostgreSQL Database Configuration
don't hardcode credentials, learned this the hard way lol
Use environment variables instead
"""

import os
from urllib.parse import quote_plus

# load from environment variables
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', '5432'))
DB_NAME = os.getenv('DB_NAME', 'upi_payments')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'Khush@1916')

# SQLAlchemy connection string
# format: postgresql://user:password@host:port/database
DATABASE_URL = f"postgresql://{DB_USER}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# for psycopg2 connection
DB_CONFIG = {
    'host': DB_HOST,
    'port': DB_PORT,
    'database': DB_NAME,
    'user': DB_USER,
    'password': DB_PASSWORD
}

def get_connection_string():
    """return the database connection string"""
    return DATABASE_URL

def get_connection_dict():
    """return the database connection dict (for psycopg2)"""
    return DB_CONFIG
