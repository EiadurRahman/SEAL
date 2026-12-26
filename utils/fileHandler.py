import os
import base64
from core.crypt import Engine

class FileHandler:
    def __init__(self,
                 Passaword: str,
                 EXT='SEAL',
                 Progress_func=None,
                 Exclude:list = None
                 ):
        self.EXT = EXT
        self.EXCLUDE = Exclude
        self.CORE_ENGINE = Engine(password=Passaword,onProgress=Progress_func)

    def fileNameEncode(self, fileName: str):
        try:
            file_encoded = base64.urlsafe_b64encode(
                fileName.encode()
            ).decode()

            return f'{file_encoded}.{self.EXT}'

        except Exception as error:
            print(f'ERROR: {error}')
            return f'{fileName}_err.{self.EXT}'


    def fileNameDecode(self, fileName: str):
        """
        Decode an encoded filename.

        - If filename contains _err, remove _err and extension.
        - Otherwise, remove extension and decode Base64.
        """
        try:
            # Remove extension
            name = fileName.removesuffix(f'.{self.EXT}')

            # Handle encoding failure filenames
            if name.endswith('_err'):
                return name.removesuffix('_err')

            # Decode filename
            decoded = base64.urlsafe_b64decode(name.encode()).decode()

            return decoded

        except Exception as error:
            print(f'ERROR: {error}')
            return fileName


    def DeepListDir(self,InputPath:str,func=None):
        for root, dir, files in os.walk(InputPath):
            for file in files:
                file_path = os.path.join(root,file)
                func(file_path)

    def encrypt(self, filePath):
        if os.path.isfile(filePath):
            file_name = os.path.basename(filePath)

            if self.EXCLUDE and file_name in self.EXCLUDE:
                return
            file_dir = os.path.dirname(filePath)
            destination_path = os.path.join(
                file_dir,
                self.fileNameEncode(file_name)
            )
            self.CORE_ENGINE.encrypt_file(filePath, destination_path)

        elif os.path.isdir(filePath):
            for root, dirs, files in os.walk(filePath):
                # Skip excluded directories
                if self.EXCLUDE:
                    dirs[:] = [d for d in dirs if d not in self.EXCLUDE]
                for file in files:
                    if self.EXCLUDE and file in self.EXCLUDE:
                        continue
                    destination_path = os.path.join(
                        root,
                        self.fileNameEncode(file)
                    )
                    self.CORE_ENGINE.encrypt_file(
                        os.path.join(root, file),
                        destination_path
                    )


    def decrypt(self, filePath):
        if os.path.isfile(filePath):
            file_name = os.path.basename(filePath)
            if self.EXCLUDE and file_name in self.EXCLUDE:
                return

            file_dir = os.path.dirname(filePath)
            destination_path = os.path.join(
                file_dir,
                self.fileNameDecode(file_name)
            )
            self.CORE_ENGINE.decrypt_file(filePath, destination_path)
        elif os.path.isdir(filePath):
            for root, dirs, files in os.walk(filePath):
                # Skip excluded directories
                if self.EXCLUDE:
                    dirs[:] = [d for d in dirs if d not in self.EXCLUDE]

                for file in files:

                    if self.EXCLUDE and file in self.EXCLUDE:
                        continue

                    destination_path = os.path.join(
                        root,
                        self.fileNameDecode(file)
                    )

                    self.CORE_ENGINE.decrypt_file(
                        os.path.join(root, file),
                        destination_path
                    )

if __name__ == "__main__":
    exclude = [
        '.venv'
    ]
    FileHandler = FileHandler(Passaword='1234')
    # FileHandler.DeepListDir(InputPath='/home/yaad/Desktop/seal',func=print_fileName)
    # print(FileHandler.fileNameEncode('fuckyou'*10))
    # print(FileHandler.fileNameDecode('hello_err.test'))
    # FileHandler.encrypt('/home/yaad/Desktop/video-to-ascii/assetsTEST')
    FileHandler.decrypt('/home/yaad/Desktop/video-to-ascii/assetsTEST')