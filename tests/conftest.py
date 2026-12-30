import pytest
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa


@pytest.fixture(autouse = True)
def jwt_private_key(settings):
    private_key = rsa.generate_private_key(
        public_exponent = 65537,
        key_size = 2048,
        backend = default_backend()
    )
    settings.JWT_PUBLIC_KEY = str(private_key.public_key())
    return private_key