import hashlib

from app.security import hash_password, verify_password


def test_scrypt_password_hash_verification():
    stored_hash = hash_password("my-secret-password")
    assert stored_hash != "my-secret-password"
    assert verify_password("my-secret-password", stored_hash)
    assert not verify_password("wrong-password", stored_hash)


def test_legacy_sha256_password_is_verified():
    legacy_hash = hashlib.sha256("old-password".encode("utf-8")).hexdigest()
    assert verify_password("old-password", legacy_hash)
    assert not verify_password("wrong-password", legacy_hash)
