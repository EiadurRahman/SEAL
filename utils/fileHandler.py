import os
import base64

class FileHandler:
    def __init__(self,EXT='test'):
        self.EXT = EXT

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




if __name__ == "__main__":
    FileHandler = FileHandler()
    # FileHandler.DeepListDir(InputPath='/home/yaad/Desktop/seal',func=print_fileName)
    # print(FileHandler.fileNameEncode('fuckyou'*10))
    print(FileHandler.fileNameDecode('hello_err.test'))