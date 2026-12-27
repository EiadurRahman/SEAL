<div style="background-color: black; color: antiquewhite;">
    <h1 style="text-align: center;">SEAL</h1>
    <p style="text-align: center;">
        A Python-based CLI tool for encrypting and decrypting individual files or entire directory trees using a password-derived Fernet key
    </p>
</div>

> # How it works?

1. **Key setup:** Uses a Fernet key (`key.dat` by default, or generated via `Engine.generate_key()`).
2. **Password prompt:** Prompts you for a password at runtime (`getpass`).
3. **Key binding (HMAC-SHA256):** Combines the Fernet key and your password in `keyScrambler.manipulate_key()` to produce the working URL-safe Base64 key used for both encryption and decryption.
4. **Chunked streaming:** Reads files in 1 MB chunks, writes length-prefixed Fernet tokens with a zero-length end marker to a `.tmp` file, atomically replaces the target, and removes the original source file when written to a new path.

> # How to use it?

You can use it as a CLI tool or use the GUI