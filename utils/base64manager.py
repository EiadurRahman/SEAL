import base64

class B64Manager:
    def __init__(self):
        pass

    def base64Encode(self, data: str | bytes) -> str:
        raw_bytes = data.encode("utf-8") if isinstance(data, str) else data
        return base64.urlsafe_b64encode(raw_bytes).decode("utf-8")

    def base64Decode(self, data: str | bytes) -> str:
        raw_bytes = data.encode("utf-8") if isinstance(data, str) else data
        return base64.urlsafe_b64decode(raw_bytes).decode("utf-8")
    
    def urlsaveStringEncode(self,string:str):
        return base64.urlsafe_b64encode

    def urlsaveStringDecode(self,string:str):
        return base64.urlsafe_b64decode


