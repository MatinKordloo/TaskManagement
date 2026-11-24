# Import Django functions for hashing and checking passwords
from django.contrib.auth.hashers import make_password, check_password


# Convert a plain password into a secure hash
def hash_password(password):
    """
    Convert a plain password into a secure hash.
    """

    # Hash the password before storing it in the database
    return make_password(password)


# Check whether the entered password matches the stored hash
def verify_password(password, password_hash):
    """
    Check whether the entered password matches the stored hash.
    """

    # Compare the entered password with the stored password hash
    return check_password(password, password_hash)