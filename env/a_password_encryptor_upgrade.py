import os
import re
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
from cryptography.fernet import Fernet, InvalidToken

# Resolve paths relative to this script's folder (env/)
ENV_DIR = Path(__file__).resolve().parent
KEY_FILE = ENV_DIR / "a_secret.key"

# Only show fields matching these keywords or containing '<...>' placeholders
USER_FIELD_KEYWORDS = ("PASSWORD", "USER", "EMAIL")


def load_or_generate_key() -> bytes:
    ENV_DIR.mkdir(parents=True, exist_ok=True)
    if not KEY_FILE.exists():
        KEY_FILE.write_bytes(Fernet.generate_key())
    return KEY_FILE.read_bytes()


def is_password_key(key: str) -> bool:
    return "PASSWORD" in key.upper()


def is_editable_field(key: str, value: str) -> bool:
    upper_key = key.upper()
    if any(word in upper_key for word in USER_FIELD_KEYWORDS):
        return True
    if "<" in value and ">" in value:
        return True
    return False


def strip_inline_comment(raw_val: str) -> tuple[str, str]:
    """Separates value from trailing inline comments like '  # <--- comment'."""
    match = re.match(r"^(.*?)(\s+#.*)$", raw_val)
    if match:
        return match.group(1).strip(), match.group(2)
    return raw_val.strip(), ""


class EnvCredentialManager:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Playwright .env Credential Manager")
        self.root.geometry("760x640")

        self.fernet = Fernet(load_or_generate_key())
        self.entries: dict[str, ttk.Entry] = {}
        self.current_file: Path | None = None

        self._build_header()
        self._build_scrollable_form()
        self._build_footer()
        self._load_env_file_list()

    def _build_header(self):
        top_frame = ttk.Frame(self.root, padding="12 12 12 6")
        top_frame.pack(fill=tk.X)

        ttk.Label(top_frame, text="Select Environment File:", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        self.env_var = tk.StringVar()
        self.env_dropdown = ttk.Combobox(top_frame, textvariable=self.env_var, state="readonly", width=30)
        self.env_dropdown.pack(side=tk.LEFT, padx=(10, 10))
        self.env_dropdown.bind("<<ComboboxSelected>>", lambda _: self.load_selected_env())

        self.show_pw_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            top_frame,
            text="Show Passwords",
            variable=self.show_pw_var,
            command=self._toggle_password_visibility,
        ).pack(side=tk.RIGHT)

    def _build_scrollable_form(self):
        container = ttk.Frame(self.root, padding="12 4 12 4")
        container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.form_frame = ttk.Frame(self.canvas)

        self.form_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.form_frame, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Enable mousewheel scrolling
        self.canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )

    def _build_footer(self):
        bottom_frame = ttk.Frame(self.root, padding="12 8 12 12")
        bottom_frame.pack(fill=tk.X)

        ttk.Label(
            bottom_frame,
            text="Note: Password fields are encrypted automatically when saved.",
            foreground="#555555",
        ).pack(side=tk.LEFT)

        ttk.Button(bottom_frame, text="Save & Encrypt to .env", command=self.save_changes).pack(side=tk.RIGHT)

    def _load_env_file_list(self):
        env_files = sorted(f.name for f in ENV_DIR.glob("*.env"))
        if not env_files:
            messagebox.showwarning("No Files Found", f"No *.env files found in {ENV_DIR}")
            return
        self.env_dropdown["values"] = env_files
        self.env_dropdown.current(0)
        self.load_selected_env()

    def _toggle_password_visibility(self):
        mask = "" if self.show_pw_var.get() else "*"
        for key, entry in self.entries.items():
            if is_password_key(key):
                entry.config(show=mask)

    def load_selected_env(self):
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        self.entries.clear()

        filename = self.env_var.get()
        if not filename:
            return
        self.current_file = ENV_DIR / filename

        current_section = "General"
        row_idx = 0

        lines = self.current_file.read_text(encoding="utf-8").splitlines()
        for line in lines:
            stripped = line.strip()

            # Track major section headers like "# 2. Passport (PPT)..." or "# X. Global Case..."
            if re.match(r"^#\s*([0-9]+|X)\.\s+", stripped):
                current_section = stripped.lstrip("# ").split(" - ")[0].split(" : ")[0]
                continue

            if not stripped or stripped.startswith("#") or "=" not in line:
                continue

            key, raw_val = line.split("=", 1)
            key = key.strip()
            val, _ = strip_inline_comment(raw_val)

            if not is_editable_field(key, val):
                continue

            # Render section header once if it has editable fields
            if current_section:
                sec_lbl = ttk.Label(
                    self.form_frame,
                    text=current_section,
                    font=("Segoe UI", 10, "bold"),
                    foreground="#005a9e",
                )
                sec_lbl.grid(row=row_idx, column=0, columnspan=2, sticky="w", pady=(12, 4))
                row_idx += 1
                current_section = ""

            ttk.Label(self.form_frame, text=key, width=38).grid(row=row_idx, column=0, sticky="w", pady=3, padx=(0, 8))

            is_pw = is_password_key(key)
            entry = ttk.Entry(self.form_frame, show="*" if is_pw else "")
            entry.grid(row=row_idx, column=1, sticky="ew", pady=3)
            self.form_frame.columnconfigure(1, weight=1)

            # Decrypt existing Fernet values so testers see/edit actual values cleanly
            display_val = val
            if is_pw and val.startswith("gAAAAAB"):
                try:
                    display_val = self.fernet.decrypt(val.encode()).decode()
                except InvalidToken:
                    display_val = ""  # Encrypted with a different key; prompt for fresh entry

            entry.insert(0, display_val)
            self.entries[key] = entry
            row_idx += 1

    def save_changes(self):
        if not self.current_file or not self.current_file.exists():
            return

        original_lines = self.current_file.read_text(encoding="utf-8").splitlines()
        updated_lines = []

        for line in original_lines:
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in line:
                updated_lines.append(line)
                continue

            key, raw_val = line.split("=", 1)
            key_clean = key.strip()

            if key_clean not in self.entries:
                updated_lines.append(line)
                continue

            old_val, inline_comment = strip_inline_comment(raw_val)
            new_val = self.entries[key_clean].get().strip()

            # Encrypt password fields if they are not empty and not a <placeholder>
            if is_password_key(key_clean) and new_val and not (new_val.startswith("<") and new_val.endswith(">")):
                # Avoid re-encrypting if someone pasted a raw Fernet token directly
                if not new_val.startswith("gAAAAAB"):
                    new_val = self.fernet.encrypt(new_val.encode()).decode()

            updated_lines.append(f"{key_clean}={new_val}{inline_comment}")

        self.current_file.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")
        messagebox.showinfo("Saved", f"Updated {self.current_file.name} successfully!")


if __name__ == "__main__":
    root = tk.Tk()
    app = EnvCredentialManager(root)
    root.mainloop()
