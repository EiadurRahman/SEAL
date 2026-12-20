from cryptography.fernet import Fernet, InvalidToken
from rich.console import Console
import os,sys
import hmac
import hashlib
import base64
import getpass



class engine:
    def __init__(self, key_path: str = "key.dat"):
        self.console = Console()
        self.key_path = key_path
        self.RUN_VARIABLE = False
        self.CHUNK_SIZE = (1024 ** 2) * 10 # 10mb
        self.EXT = 'SEAL'
        self.KEY = None

        self.PASSWORD = getpass.getpass("password : ", echo_char="*")

        if not os.path.exists(self.key_path):
            print('KEY NOT FOUND, GENERATING NEW KEY...')
            self.generate_key()
            print('RERUN THE SCRIPT')
            sys.exit()


        else : 
            with open(self.key_path,'rb') as file:
                # self.KEY = self.manipulate_key(file.read(),self.PASSWORD)
                self.KEY = file.read()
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

    # base64 conversations
    def base64Encode(self,string:str):
        string_byte = string.encode('utf-8')
        base64_string = base64.urlsafe_b64encode(string_byte).decode('utf-8')
        return base64_string

    def base64Decode(self,string:str):
        string_byte = string.encode('utf-8')
        string = base64.urlsafe_b64decode(string_byte).decode('utf-8')
        return string        

    def manipulate_key(self, key: bytes, password: str):
        manipulated = hmac.new(
            key,
            password.encode(),
            hashlib.sha256
        ).digest()

        return base64.urlsafe_b64encode(manipulated)

    def encrypt_files(self, file_path:str):
        if self.KEY:
            destination_filename = os.path.join(os.path.dirname(file_path), 
                                            f'{self.base64Encode(os.path.basename(file_path))}.{self.EXT}')

            with open(file_path,'rb') as content: # read the source file

                with open(destination_filename,'wb') as destination: # write data into a chunk

                    while chunk := content.read(self.CHUNK_SIZE):
                        chunk = Fernet(key=self.KEY).encrypt(chunk)
                        destination.write(chunk)

            print('[ DONE ] ', destination_filename)
            os.remove(file_path) # remove the file

        else :
            print('NO KEY FOUND!')


    def decrypt_files(self, file_path:str):
        try:
            if self.KEY:
                destination_filename = os.path.join(os.path.dirname(file_path),
                                                    f'{self.base64Decode(os.path.basename(file_path.replace(self.EXT,'')
                                                                                        ))}')

                with open(file_path,'rb') as content: # read file
                    with open(destination_filename,'wb') as destination: # write file
                        while chunk:= content.read(self.CHUNK_SIZE):
                            chunk = Fernet(key=self.KEY).decrypt(chunk)
                            destination.write(chunk)

                print('[ DONE ] ', destination_filename)
                os.remove(file_path) # remove the file

            else : 
                print('NO KEY FOUND !')

        except InvalidToken:
            print("[ ERROR ] AUTHENTICATION FAILED !!!")
            os.remove(destination_filename) # remove file if error raises
        

            




if __name__ == "__main__":
    eng  = engine()
    # key = eng.generate_key()
    # password = input("password : ")
    # print(eng.manipulate_key(password=password,key=key))
    # name = "/home/yaad/Desktop/BUS_100_IntroToBus_Lecturesheet_7AB.docx"
    # base = eng.base64Encode(name)
    # print(base)
    # string = eng.base64Decode(base)
    # print(string)
    
    eng.encrypt_files('/home/yaad/Videos/visionQ/vid.mp4')
    eng.decrypt_files('/home/yaad/Videos/visionQ/dmlkLm1wNA==.SEAL')