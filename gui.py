'''The GUI module for the 'crypto_utils' module. '''
from crypto_utils import Crypto, CryptoError
from tkinter import filedialog, messagebox
import tkinter as tk
import os


# GUI class
class CryptoGUI(tk.Tk):
    ''' The GUI class of 'crypto_utils' module. Created with Tkinter'''
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("File Encryption & Decryption Tool")
        self.geometry("600x420")
        self.resizable(False, False)

        self.encrypt_file_path = tk.StringVar()
        self.decrypt_file_path = tk.StringVar()
        self.key_path = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 10, "pady": 5}

        # Encryption UI
        enc_frame = tk.LabelFrame(self, text="Encrypt", padx=10, pady=10)
        enc_frame.pack(fill="x", **pad)

        ## File encryption fields
        tk.Label(enc_frame, text="File to encrypt:").grid(row=0, column=0, sticky="w")
        tk.Entry(enc_frame, textvariable=self.encrypt_file_path, width=45).grid(
            row=0, column=1, padx=5
        )
        tk.Button(enc_frame, text="Browse", command=self.browse_encrypt_file).grid(
            row=0, column=2
        )

        ## Key entry fields
        tk.Label(enc_frame, text="Key file:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        tk.Entry(enc_frame, textvariable=self.key_path, width=45).grid(
            row=1, column=1, padx=5, pady=(8, 0)
        )
        tk.Button(enc_frame, text="Load", command=self.browse_key).grid(
            row=1, column=2, pady=(8, 0)
        )

        ## CTA btns
        key_btns = tk.Frame(enc_frame)
        key_btns.grid(row=2, column=0, columnspan=3, pady=(10, 0), sticky="w")
        tk.Button(key_btns, text="Generate & Save Key", command=self.generate_and_save_key).pack(
            side="left", padx=(0, 8)
        )
        tk.Button(key_btns, text="Encrypt File", command=self.encrypt_and_save_file).pack(side="left")

        # Decryption UI
        dec_frame = tk.LabelFrame(self, text="Decrypt", padx=10, pady=10)
        dec_frame.pack(fill="x", **pad)

        tk.Label(dec_frame, text="Encrypted file:").grid(row=0, column=0, sticky="w")
        tk.Entry(dec_frame, textvariable=self.decrypt_file_path, width=45).grid(
            row=0, column=1, padx=5
        )
        tk.Button(dec_frame, text="Browse", command=self.browse_decrypt_file).grid(
            row=0, column=2
        )

        tk.Label(dec_frame, text="Key file:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        tk.Entry(dec_frame, textvariable=self.key_path, width=45).grid(
            row=1, column=1, padx=5, pady=(8, 0)
        )
        tk.Button(dec_frame, text="Load", command=self.browse_key).grid(
            row=1, column=2, pady=(8, 0)
        )

        tk.Button(dec_frame, text="Decrypt File", command=self.decrypt_and_save_file).grid(
            row=2, column=0, columnspan=3, pady=(10, 0), sticky="w"
        )

        # ---- Status bar ----
        self.status = tk.StringVar(value="Ready.")
        tk.Label(self, textvariable=self.status, anchor="w", relief="sunken", bd=1).pack(
            fill="x", side="bottom"
        )

    def _set_status(self, msg):
        self.status.set(msg)

    def _load_key(self):
        """Return key bytes or None if invalid."""
        path = self.key_path.get().strip()
        if not path:
            messagebox.showerror("Missing key", "Please load or select a key file.")
            return None
        try:
            return Crypto.load_key(path)
        except CryptoError as e:
            messagebox.showerror("Key error", str(e))
            return None

    def browse_encrypt_file(self):
        ''' Asks for a to-be-encrypted filepath via browsing and adds it to the entry field. '''
        path = filedialog.askopenfilename(title="Select file to encrypt")
        if path:
            self.encrypt_file_path.set(path)

    def browse_key(self):
        ''' Asks for a key filepath via browsing and adds to the entry field. '''
        path = filedialog.askopenfilename(
            title="Select key file", filetypes=[("Key files", "*.key"), ("All files", "*.*")]
        )
        if path:
            self.key_path.set(path)

    def generate_and_save_key(self):
        ''' Generates a key with Crypto and saves it to a folder that will be asked via browsing. '''
        save_path = filedialog.asksaveasfilename(
            title="Save key as",
            defaultextension=".key",
            filetypes=[("Key files", "*.key")],
        )
        if not save_path:
            return

        folder = os.path.dirname(save_path) or "."
        filename = os.path.splitext(os.path.basename(save_path))[0]

        try:
            key = Crypto.generate_key()
            Crypto.save_key(key, folder, filename, allow_override=True)
        except CryptoError as e:
            messagebox.showerror("Save key failed", str(e))
            return

        self.key_path.set(save_path)
        self._set_status(f"Key saved to {save_path}")
        messagebox.showinfo("Key saved", f"New key saved to:\n{save_path}")

    def encrypt_and_save_file(self):
        ''' Encrypts and save a file with the entered key. '''
        # Get filepath
        in_path = self.encrypt_file_path.get().strip()
        if not in_path:
            messagebox.showerror("Missing file", "Please choose a file to encrypt.")
            return

        # Get key
        key = self._load_key()
        if key is None:
            return

        # Get save path
        default_name = os.path.basename(in_path) + ".encrypted"
        out_path = filedialog.asksaveasfilename(
            title="Save encrypted file as",
            initialfile=default_name,
            defaultextension=".encrypted",
            filetypes=[("Encrypted files", "*.encrypted"), ("All files", "*.*")],
        )
        if not out_path:
            return

        # Encrypt file
        try:
            Crypto.encrypt_file(in_path, out_path, key)
        except CryptoError as e:
            messagebox.showerror("Encryption failed", str(e))
            self._set_status("Encryption failed.")
            return

        # Show success
        self._set_status(f"Encrypted -> {out_path}")
        messagebox.showinfo("Encryption complete", f"Saved encrypted file:\n{out_path}")

    def browse_decrypt_file(self):
        ''' Asks for a file to decrypt and adds it to the entry field. '''
        path = filedialog.askopenfilename(
            title="Select encrypted file",
            filetypes=[("Encrypted files", "*.encrypted"), ("All files", "*.*")],
        )
        if path:
            self.decrypt_file_path.set(path)

    def decrypt_and_save_file(self):
        ''' Decrypts and saves the file to the requested directory. '''
        in_path = self.decrypt_file_path.get().strip()
        if not in_path:
            messagebox.showerror("Missing file", "Please choose an encrypted file.")
            return

        key = self._load_key()
        if key is None:
            return

        base = os.path.basename(in_path)
        if base.endswith(".encrypted"):
            base = base[: -len(".encrypted")]
        default_name = "decrypted-" + base

        out_path = filedialog.asksaveasfilename(
            title="Save decrypted file as",
            initialfile=default_name,
            filetypes=[("All files", "*.*")],
        )
        if not out_path:
            return

        try:
            Crypto.decrypt_file(in_path, out_path, key)
        except CryptoError as e:
            messagebox.showerror("Decryption failed", str(e))
            self._set_status("Decryption failed.")
            return

        self._set_status(f"Decrypted -> {out_path}")
        messagebox.showinfo("Decryption complete", f"Saved decrypted file:\n{out_path}")

# Test for GUI
if __name__ == '__main__':
    CryptoGUI().mainloop(0)