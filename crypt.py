from cryptography.fernet import Fernet
from rich.console import Console
import os
import hmac
import hashlib
import base64
import getpass



class engine:
    def __init__(self, key_path: str = "key.dat"):
        self.console = Console()
        self.key_path = key_path
        self.RUN_VARIABLE = False

        if not os.path.exists(self.key_path):
            self.password = self.setup_password()

        else : 
            self.RUN_VARIABLE = True

    def setup_password(self):
        init_pass = getpass.getpass('Setup Password :',echo_char='*')
        final_password = getpass.getpass('retype Password :',echo_char='*')

        if init_pass == final_password:
            return final_password

    def generate_key(self):
        if not os.path.exists(self.key_path):
            key = Fernet.generate_key()
            with open(self.key_path, "wb") as file:
                file.write(key)
            self.console.print("[bold green]Key generated[/bold green]")
            return key
        else:
            print("Key already exists")
            with open(self.key_path,'rb') as file:
                key = file.read()
            self.console.print("[bold red]alert![/bold red] key already exists")
            return key

    
    def manipulate_key(self, key: bytes, password: str):
        manipulated = hmac.new(
            key,
            password.encode(),
            hashlib.sha256
        ).digest()

        return base64.urlsafe_b64encode(manipulated)

    def encrypt_files(self, file_path:str):
        pass


if __name__ == "__main__":
    eng  = engine()
    key = eng.generate_key()
    password = input("password : ")
    print(eng.manipulate_key(password=password,key=key))