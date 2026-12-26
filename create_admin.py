"""Run once: python create_admin.py"""
from getpass import getpass
import db

db.init()
username = input("Admin username: ")
password = getpass("Admin password (8+ characters, typing stays hidden): ")
if len(password) < 8:
    print("Password too short.")
elif db.create_user(username, password, "Admin", "", role="admin"):
    print("Admin created.")
else:
    print("That username already exists.")
