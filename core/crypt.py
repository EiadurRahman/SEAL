from cryptography.fernet import Fernet, InvalidToken
from rich.console import Console
import os,sys
from utils.base64manager import B64Manager
from utils.keyScrambler import keyScrambler
import struct 


class Engine:

    def __init__(
        self,
        password:str,
        KEY_PATH="key.dat",
        onProgress=None
    ):

        self.console = Console()

        # Configuration
        self.KEY_PATH = KEY_PATH
        self.CHUNK_SIZE = 1024 ** 2  # 1 MB
        self.EXT = "SEAL"

        # Runtime variables
        self.RUN_VARIABLE = False
        self.KEY = None
        self.PASSWORD = password

        # Utilities
        self.base64manager = B64Manager()
        self.KEY_SCRAMBLER = keyScrambler()

        # File structure
        self.LEN = struct.Struct(">I")
        self.MAX_TOKEN = 4 * (
            ((self.CHUNK_SIZE // 16 + 1) * 16 + 57 + 2) // 3
        )

        # Progress callback
        self.onProgress = onProgress

        # Initialize engine
        self.initialize()


    def initialize(self):

        # Validate password
        if not self.PASSWORD:
            raise ValueError("Password is required")

        # Validate key existence
        if not os.path.isfile(self.KEY_PATH):
            print('No key found generating one now')
            self.generate_key()

        # Read key
        with open(self.KEY_PATH, "rb") as file:
            raw_key = file.read()

        if not raw_key:
            raise ValueError("Encryption key is empty")

        # Manipulate key using password
        self.KEY = self.KEY_SCRAMBLER.manipulate_key(
            raw_key,
            self.PASSWORD
        )

        # Validate generated Fernet key

        try:
            Fernet(self.KEY)
        except Exception as error:
            self.KEY = None
            raise ValueError("Invalid encryption key") from error

        self.RUN_VARIABLE = True

        return True

    # genereting key
    def generate_key(self):
        if not os.path.exists(self.KEY_PATH):
            key = Fernet.generate_key()
            with open(self.KEY_PATH, "wb") as file:
                file.write(key)
            self.console.print("[bold green]Key generated[/bold green]")
            with open(self.KEY_PATH,'wb') as file:
                file.write(key)
            return True
        else:
            print("Key already exists")
            with open(self.KEY_PATH,'rb') as file:
                key = file.read()
            self.console.print("[bold red]alert![/bold red] key already exists")
            return False

    def encrypt_file(self, file_path: str, outputFilePath: str = None):
        REMOVE_FILE = False
        if not self.KEY:
            print('NO KEY FOUND!')
            return

        if file_path.endswith(self.EXT):
            return False
        fernet = Fernet(self.KEY)
        if not outputFilePath:
            destination_filename = file_path
        else:
            destination_filename = outputFilePath
            REMOVE_FILE = os.path.abspath(outputFilePath) != os.path.abspath(file_path)
        tmp = destination_filename + '.tmp'

        total = os.path.getsize(file_path)

        with open(file_path, 'rb') as content, open(tmp, 'wb') as destination:
            while chunk := content.read(self.CHUNK_SIZE):
                token = fernet.encrypt(chunk)
                destination.write(self.LEN.pack(len(token)))
                destination.write(token)
                if self.onProgress:
                    self.onProgress(content.tell(), total)
            destination.write(self.LEN.pack(0))  # end marker

        os.replace(tmp, destination_filename)
        print('[ DONE ] ', destination_filename)

        if REMOVE_FILE:
            os.remove(file_path)

    def decrypt_file(self, file_path: str, outputFilePath: str = None):
        REMOVE_FILE = False
        if not self.KEY:
            print('NO KEY FOUND !')
            return None

        # check for ext
        if not file_path.endswith(self.EXT):
            return False

        fernet = Fernet(self.KEY)
        if not outputFilePath:
            destination_filename = file_path
        else:
            destination_filename = outputFilePath
            REMOVE_FILE = os.path.abspath(outputFilePath) != os.path.abspath(file_path)
        tmp = destination_filename + '.tmp'

        total = os.path.getsize(file_path)

        try:
            with open(file_path, 'rb') as content, open(tmp, 'wb') as destination:
                while True:
                    head = content.read(self.LEN.size)
                    if len(head) != self.LEN.size:
                        raise ValueError('file truncated')
                    (n,) = self.LEN.unpack(head)
                    if n == 0:
                        if self.onProgress:
                            self.onProgress(content.tell(), total)
                        break
                    if n > self.MAX_TOKEN:
                        raise ValueError('corrupt length field')
                    token = content.read(n)
                    if len(token) != n:
                        raise ValueError('file truncated')
                    destination.write(fernet.decrypt(token))
                    if self.onProgress:
                        self.onProgress(content.tell(), total)
                if content.read(1):
                    raise ValueError('unexpected data after end marker')

            os.replace(tmp, destination_filename)
            print('[ DONE ] ', destination_filename)

            if REMOVE_FILE:
                os.remove(file_path)

        except InvalidToken:
            print('[ ERROR ] AUTHENTICATION FAILED !!!')
            os.remove(tmp)
        except ValueError as e:
            print(f'[ ERROR ] {e}')
            os.remove(tmp)

if __name__ == "__main__":
    eng = Engine(password='1234')