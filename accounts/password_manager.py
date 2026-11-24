from django.contrib.auth.hashers import make_password, check_password


def hash_password(password):
    """
    Convert a plain password into a secure hash.
    """
    return make_password(password)


def verify_password(password, password_hash):
    """
    Check whether the entered password matches the stored hash.
    """
    return check_password(password, password_hash)