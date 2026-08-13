"""
One-time credential setup. Run this once via setup_credentials.bat.
Stores your FUZE username and password in Windows Credential Manager (encrypted).
"""

import sys
import tkinter as tk
from tkinter import messagebox
import keyring

KEYRING_SERVICE = "fuze_verizon_todo"


def run():
    root = tk.Tk()
    root.title("FUZE Credentials Setup")
    root.resizable(False, False)
    root.geometry("380x220")
    root.eval("tk::PlaceWindow . center")
    root.lift()
    root.focus_force()

    # Check if credentials already exist
    existing_user = keyring.get_password(KEYRING_SERVICE, "username")
    status_msg = (
        f"Updating credentials (currently saved as: {existing_user})"
        if existing_user
        else "Enter your FUZE login credentials.\nStored encrypted in Windows Credential Manager — never saved to a file."
    )

    tk.Label(root, text=status_msg, wraplength=340, justify="center", pady=4).pack(pady=(14, 8))

    frame = tk.Frame(root)
    frame.pack()

    tk.Label(frame, text="Username:", anchor="e", width=10).grid(row=0, column=0, padx=6, pady=6)
    user_var = tk.StringVar(value=existing_user or "")
    user_entry = tk.Entry(frame, width=28, textvariable=user_var)
    user_entry.grid(row=0, column=1)

    tk.Label(frame, text="Password:", anchor="e", width=10).grid(row=1, column=0, padx=6, pady=6)
    pass_entry = tk.Entry(frame, width=28, show="•")
    pass_entry.grid(row=1, column=1)

    def save():
        u = user_var.get().strip()
        p = pass_entry.get()
        if not u or not p:
            messagebox.showwarning("Missing", "Please enter both username and password.", parent=root)
            return
        keyring.set_password(KEYRING_SERVICE, "username", u)
        keyring.set_password(KEYRING_SERVICE, "password", p)
        messagebox.showinfo("Saved", "Credentials saved to Windows Credential Manager.\n\nYou can now run run_todo.bat.", parent=root)
        root.destroy()

    tk.Button(root, text="Save & Close", command=save, width=18).pack(pady=12)
    root.bind("<Return>", lambda e: save())
    user_entry.focus_set()
    user_entry.icursor(tk.END)

    root.mainloop()


if __name__ == "__main__":
    run()
