from core import crypt

if __name__ == "__main__":
    eng = crypt.engine()

    # eng.encrypt_file("/home/yaad/Desktop/seal/assets/vid.mp4")
    eng.decrypt_file("/home/yaad/Desktop/seal/assets/vid.mp4")