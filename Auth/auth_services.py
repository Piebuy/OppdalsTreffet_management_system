import keyring
from keyring.errors import PasswordDeleteError
import getpass
from argon2 import PasswordHasher

def store_password(username, password):

    username = username.lower()

    hashed_password = hash_password(password)
    keyring.set_password(
        "NBF",
        username,
        hashed_password
    )

    print("\nPassword stored")

def delete_password(username):

    username = username.lower()

    try:
        stored_password = keyring.get_password("NBF", username)
        if stored_password is None:
            print("\nNo password found for the given username.")
            return
        else:
            keyring.delete_password("NBF", username)
    except PasswordDeleteError:
        print("\nFailed to delete password. Please check if the username is correct and try again.")
        return

    print("\nPassword deleted")

def login(username):

    username = username.lower()

    entered_password = getpass.getpass("Enter password: ")
    stored_password = keyring.get_password("NBF", username)
    ph = PasswordHasher()

    try:
        ph.verify(stored_password, entered_password) # type: ignore
        print("\nAuthentiaction successful")
        return True, entered_password
    except Exception:
        print("\nInvalid username or password\n")
        return False, None
    

def hash_password(password):

    ph = PasswordHasher()
    hashed = ph.hash(password)
    return hashed