<div align="center">
  <h1>SEAL</h1>
  <p align="center">
  <img src="assets/seal.jpeg" alt="SEAL" height=500>
</p>

  <p>A Python-based CLI/GUI tool for encrypting and decrypting individual files or entire directory trees using a password-derived Fernet key</p>
</div>

> ## How it works?

1. **Key setup:** Uses a Fernet key (`key.dat` by default, or generated via `Engine.generate_key()`).
2. **Password prompt:** Prompts you for a password at runtime (`getpass`).
3. **Key binding (HMAC-SHA256):** Combines the Fernet key and your password in `keyScrambler.manipulate_key()` to produce the working URL-safe Base64 key used for both encryption and decryption.
4. **Chunked streaming:** Reads files in 1 MB chunks, writes length-prefixed Fernet tokens with a zero-length end marker to a `.tmp` file, atomically replaces the target, and removes the original source file when written to a new path.

> ## How to use it?

You can use it as a CLI tool or use the GUI 

> ### CLI
```bash
positional arguments:
  PATH                 file path

options:
  -h, --help           show this help message and exit
  -e, --encrypt        encrypt files
  -d, --decrypt        decrypt files
  -gi, --gitignore     pass .gitignore file to ignore files
  -i, --ignore IGNORE  pass ignore file to ignore files separated by command(,)
```
Example :
```bash
python3 main.py path_to_file -e 
python3 main.py path_to_file -e --gitignore
python3 main.py path_to_file -e --ignore file1,file2,file3
```
> ### GUI
Run the following
> python3 main.py --gui

It will open a web UI on your default web browser, or just copy the localhost URL from the terminal and open it in your browser

<p align="center">
  <img src="assets/image.png" alt="SEAL">
</p>

