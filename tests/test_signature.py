import hashlib

from gp_bp_collector.gp_api_client import GPApiClient
from gp_bp_collector.signature import verify_bearer_token, verify_hmac_sha256


def test_gp_secret_sha512():
    client = GPApiClient("app", "secret-key", "MER_x", "https://apis.globalpay.com")
    secret = client._make_secret("12345")
    expected = hashlib.sha512(b"12345secret-key").hexdigest()
    assert secret == expected


def test_bearer_token():
    assert verify_bearer_token("abc", "Bearer abc")
    assert not verify_bearer_token("abc", "Bearer wrong")


def test_hmac_signature():
    body = b'{"event":"payment.captured"}'
    import hmac

    sig = hmac.new(b"secret", body, hashlib.sha256).hexdigest()
    assert verify_hmac_sha256("secret", body, sig)
