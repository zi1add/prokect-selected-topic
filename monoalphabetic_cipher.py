import random
import tkinter as tk
from tkinter import ttk, messagebox

# ---------------------------------------------------------------------------
# Cipher logic
# ---------------------------------------------------------------------------

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Default cipher alphabet (QWERTY order). The GUI lets the user change it.
CIPHER_ALPHABET = "QWERTYUIOPASDFGHJKLZXCVBNM"
key = dict(zip(ALPHABET, CIPHER_ALPHABET))


def substitution_encrypt(text, key):
    result = ""
    for char in text.upper():
        if char in key:
            result += key[char]
        else:
            result += char
    return result


def invert_key(key):
    return {cipher: plain for plain, cipher in key.items()}


def substitution_decrypt(text, key):
    return substitution_encrypt(text, invert_key(key))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def validate_cipher_alphabet(cipher_alphabet):
    """Returns an error message if the key is invalid, otherwise None."""
    if len(cipher_alphabet) != 26:
        return f"The key must have exactly 26 letters (you entered {len(cipher_alphabet)})."
    if not all(c in ALPHABET for c in cipher_alphabet):
        return "The key must contain only English letters (A-Z)."
    if len(set(cipher_alphabet)) != 26:
        return "Each letter must appear only once in the key (no repeated letters)."
    return None


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------

class CipherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Monoalphabetic Cipher")
        self.geometry("640x620")
        self.minsize(560, 560)

        main = ttk.Frame(self, padding=15)
        main.pack(fill="both", expand=True)

        # --- Key section ---
        ttk.Label(main, text="Key (26 unique letters):",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")

        key_row = ttk.Frame(main)
        key_row.pack(fill="x", pady=(4, 2))

        self.key_var = tk.StringVar(value=CIPHER_ALPHABET)
        self.key_var.trace_add("write", self.update_key_info)
        ttk.Entry(key_row, textvariable=self.key_var,
                  font=("Consolas", 12)).pack(side="left", fill="x", expand=True)
        ttk.Button(key_row, text="Random Key",
                   command=self.random_key).pack(side="left", padx=(8, 0))

        self.key_info = ttk.Label(main, text="")
        self.key_info.pack(anchor="w", pady=(0, 4))

        # Mapping preview
        self.mapping_label = ttk.Label(main, font=("Consolas", 9), justify="left")
        self.mapping_label.pack(anchor="w", pady=(0, 10))

        # --- Input ---
        ttk.Label(main, text="Input text:",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.input_text = tk.Text(main, height=7, wrap="word", font=("Consolas", 11))
        self.input_text.pack(fill="both", expand=True, pady=(4, 10))

        # --- Buttons ---
        btn_row = ttk.Frame(main)
        btn_row.pack(fill="x", pady=(0, 10))
        ttk.Button(btn_row, text="Encrypt",
                   command=self.do_encrypt).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ttk.Button(btn_row, text="Decrypt",
                   command=self.do_decrypt).pack(side="left", expand=True, fill="x", padx=4)
        ttk.Button(btn_row, text="Clear",
                   command=self.clear_all).pack(side="left", expand=True, fill="x", padx=(4, 0))

        # --- Output ---
        ttk.Label(main, text="Result:",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.output_text = tk.Text(main, height=7, wrap="word",
                                   font=("Consolas", 11), state="disabled",
                                   background="#f4f4f4")
        self.output_text.pack(fill="both", expand=True, pady=(4, 10))

        out_row = ttk.Frame(main)
        out_row.pack(fill="x")
        ttk.Button(out_row, text="Copy Result",
                   command=self.copy_result).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ttk.Button(out_row, text="Use Result as Input",
                   command=self.result_to_input).pack(side="left", expand=True, fill="x", padx=(4, 0))

        self.update_key_info()

    # ----- key handling -----

    def get_key(self):
        """Reads the key from the entry box. Returns the dict, or None if invalid."""
        cipher_alphabet = self.key_var.get().strip().upper()
        error = validate_cipher_alphabet(cipher_alphabet)
        if error:
            messagebox.showerror("Invalid key", error)
            return None
        return dict(zip(ALPHABET, cipher_alphabet))

    def update_key_info(self, *args):
        cipher_alphabet = self.key_var.get().strip().upper()
        error = validate_cipher_alphabet(cipher_alphabet)
        if error:
            self.key_info.config(text="✗ " + error, foreground="#b00020")
            self.mapping_label.config(text="")
        else:
            self.key_info.config(text="✓ Valid key", foreground="#1b7f3b")
            self.mapping_label.config(
                text="Plain : " + " ".join(ALPHABET) + "\n"
                     "Cipher: " + " ".join(cipher_alphabet)
            )

    def random_key(self):
        letters = list(ALPHABET)
        random.shuffle(letters)
        self.key_var.set("".join(letters))

    # ----- actions -----

    def set_output(self, text):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", text)
        self.output_text.config(state="disabled")

    def get_output(self):
        return self.output_text.get("1.0", "end-1c")

    def do_encrypt(self):
        k = self.get_key()
        if k is None:
            return
        text = self.input_text.get("1.0", "end-1c")
        self.set_output(substitution_encrypt(text, k))

    def do_decrypt(self):
        k = self.get_key()
        if k is None:
            return
        text = self.input_text.get("1.0", "end-1c")
        self.set_output(substitution_decrypt(text, k))

    def clear_all(self):
        self.input_text.delete("1.0", "end")
        self.set_output("")

    def copy_result(self):
        result = self.get_output()
        if result:
            self.clipboard_clear()
            self.clipboard_append(result)

    def result_to_input(self):
        result = self.get_output()
        if result:
            self.input_text.delete("1.0", "end")
            self.input_text.insert("1.0", result)
            self.set_output("")


if __name__ == "__main__":
    CipherApp().mainloop()