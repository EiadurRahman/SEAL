import hmac
import hashlib
import base64

class keyScrambler:

    def __init__(self):
        pass

    def manipulate_key(self, key: bytes, password: str):
        manipulated = hmac.new(
            key,
            password.encode(),
            hashlib.sha256
        ).digest()

        return base64.urlsafe_b64encode(manipulated)