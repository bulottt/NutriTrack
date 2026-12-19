import hashlib
import hmac
import secrets


_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1


def hash_password(password: str) -> str:
    """Создаёт новый хеш пароля с индивидуальной случайной солью."""
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
    )
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """
    Проверяет новый Scrypt-хеш, а также старый SHA-256-хеш из учебного seed.py.
    Поддержка SHA-256 нужна только для мягкого перехода со старой базы.
    """
    if not isinstance(stored_hash, str):
        return False

    try:
        if stored_hash.startswith("scrypt$"):
            algorithm, salt_hex, digest_hex = stored_hash.split("$", maxsplit=2)
            if algorithm != "scrypt":
                return False
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(digest_hex)
            actual = hashlib.scrypt(
                password.encode("utf-8"),
                salt=salt,
                n=_SCRYPT_N,
                r=_SCRYPT_R,
                p=_SCRYPT_P,
            )
            return hmac.compare_digest(actual, expected)

        legacy_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return hmac.compare_digest(legacy_hash, stored_hash)
    except (ValueError, TypeError):
        return False
