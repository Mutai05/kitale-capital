"""
accounts/totp_service.py — TOTP two-factor authentication helpers.

Uses pyotp (RFC 6238) — compatible with Google Authenticator, Authy,
and any standard TOTP app.
"""

import pyotp
import qrcode
import io
import base64
import secrets


ISSUER = "Kitale Capital"


def generate_secret() -> str:
    """Generate a new TOTP secret for a user."""
    return pyotp.random_base32()


def get_provisioning_uri(user, secret: str) -> str:
    """Return the otpauth:// URI for QR code generation."""
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(name=user.email, issuer_name=ISSUER)


def get_qr_code_base64(provisioning_uri: str) -> str:
    """Return a base64-encoded PNG QR code for the provisioning URI."""
    img = qrcode.make(provisioning_uri)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


def verify_totp(secret: str, code: str, valid_window: int = 1) -> bool:
    """
    Verify a 6-digit TOTP code.
    valid_window=1 allows one 30-second period of clock drift.
    """
    if not secret or not code:
        return False
    totp = pyotp.TOTP(secret)
    return totp.verify(code.strip(), valid_window=valid_window)


def generate_backup_codes(count: int = 8) -> list[str]:
    """Generate one-time backup codes for account recovery."""
    return [secrets.token_hex(5).upper() for _ in range(count)]


def verify_backup_code(user, code: str) -> bool:
    """
    Verify a backup code and consume it (one-time use).
    Returns True if the code was valid and has been removed.
    """
    code = code.strip().upper()
    codes: list = list(user.totp_backup_codes or [])
    if code in codes:
        codes.remove(code)
        user.totp_backup_codes = codes
        user.save(update_fields=["totp_backup_codes"])
        return True
    return False
