from cryptography.fernet import Fernet, InvalidToken
from rich.console import Console
import os,sys
from utils.base64manager import B64Manager
from utils.keyScrambler import keyScrambler
import getpass
import struct 


class engine:
    def __init__(self, key_path: str = "key.dat", onProgress=None):
        self.console = Console()
        self.key_path = key_path
        self.RUN_VARIABLE = False
        self.CHUNK_SIZE = (1024 ** 2) * 1 # 1mb
        self.EXT = 'SEAL'
        self.KEY = None
        self.base64manager = B64Manager()
        self.PASSWORD = getpass.getpass("password : ", echo_char="*")

        self.LEN = struct.Struct('>I')  # 4-byte length prefix
        self.MAX_TOKEN = 4 * (((self.CHUNK_SIZE // 16 + 1) * 16 + 57 + 2) // 3)  # largest possible token
        self.KEY_SCRAMBLER = keyScrambler()

        self.onProgress = onProgress

        if not os.path.exists(self.key_path):
            print('KEY NOT FOUND, GENERATING NEW KEY...')
            self.generate_key()
            print('RERUN THE SCRIPT')
            sys.exit()

        else:
            with open(self.key_path,'rb') as file:
                self.KEY = self.KEY_SCRAMBLER.manipulate_key(file.read(),self.PASSWORD)
            self.RUN_VARIABLE = True

    # genereting key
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

    def encrypt_file(self, file_path: str, outputFilePath: str = None):
        REMOVE_FILE = False
        if not self.KEY:
            print('NO KEY FOUND!')
            return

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
            return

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

