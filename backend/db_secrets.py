# DB_NAME='tododb'
# DB_USER='postgres'
# DB_PASSWORD='P@ssw0rd'
# DB_HOST='192.168.1.9'
# DB_PORT='5432'



import os

DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")