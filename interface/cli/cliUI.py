import argparse
import getpass
from utils.fileHandler import FileHandler
from utils.progressHandler import ProgressReporter
from pathlib import Path


class Main:
    def __init__(self, argv=None):
        # setup arguments
        parser = argparse.ArgumentParser(
            prog="SEAL",
            description='A python based tool to encrypt and decrypt file(s) with your password',
        )

        parser.add_argument('PATH',type=str, help="file path")
        parser.add_argument('--gui',action='store_true',help='launch the web interface (default when run with no arguments)')
        parser.add_argument('-e','--encrypt',action='store_true',help='encrypt files')
        parser.add_argument('-d','--decrypt',action='store_true',help='decrypt files')
        parser.add_argument('-gi','--gitignore',action='store_true',help='pass .gitignore file to ignore files')
        parser.add_argument('-i','--ignore',type=str,help='pass ignore file to ignore files separated by command(,)')
        self.args = parser.parse_args(argv)

        ignore_files = []

        if self.args.gitignore:
            target = Path(self.args.PATH)
            folder = target if target.is_dir() else target.parent
            ignore_files.extend(
                item.rstrip("/") for item in self.readGitIgnore(folder / ".gitignore")
            )

        # --ignore
        if self.args.ignore:
            ignore_files.extend(
                item.strip().rstrip("/")
                for item in self.args.ignore.split(",")
                if item.strip()
            )


        progess = ProgressReporter()

        self.fileHandler = FileHandler(self.getPass(),Progress_func=progess.ascii_ProgressBar,Exclude=ignore_files)

    def readGitIgnore(self, path: str | Path = ".gitignore") -> list[str]:
        gitignore_path = Path(path)
        if not gitignore_path.is_file():
            return []

        with gitignore_path.open("r", encoding="utf-8") as file:
            return [
                line.strip()
                for line in file
                if line.strip() and not line.strip().startswith("#")
            ]

    def getPass(self):
        password = getpass.getpass('Password : ', echo_char="*")
        return password

    def run(self):
        if self.args.encrypt:
            self.fileHandler.encrypt(self.args.PATH)
        if self.args.decrypt:
            self.fileHandler.decrypt(self.args.PATH)

if __name__ == "__main__":
    main = Main()
    main.run()
    # print(main.readGitIgnore())