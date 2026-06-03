import tkinter as tk
from tkinter import font
import math

BG_DARK = "#0a0a0f"
BG_PANEL = "#0f0f1a"
BG_DISPLAY = "#050508"
NEON_CYAN = "#00f5ff"
NEON_PINK = "#ff2d78"
NEON_GREEN = "#39ff14"
NEON_GOLD = "#ffd700"
DIM_CYAN = "#005a60"
DIM_PINK = "#5a0028"
TEXT_WHITE = "#e8f4f8"
TEXT_DIM = "#3a5a60"
GLOW_CLR = "#001af"

BUTTONS = [
    [("C", "clear"), ("⌫", "back"), ("%", "op"), ("÷", "op")],
    [("7", "num"), ("8", "num"), ("9", "num"), ("x", "op")],
    [("4", "num"), ("5", "num"), ("6", "num"), ("-", "op")],
    [("1", "num"), ("2", "num"), ("3", "num"), ("+", "op")],
    [("±", "sign"), ("0", "num"), (".", "dot"), ("=", "eq")],
]

STYLE = {
    "num": {"bg": "#12121e", "fg": TEXT_WHITE, "hover": "#1e1e30", "active": "#2a2a3e"},
    "op": {"bg": "#0a1020", "fg": NEON_CYAN, "hover": "#0d1828", "active": "#001830"},
    "eq": {"bg": "#1a0010", "fg": NEON_PINK, "hover": "#2a0018", "active": "#3a0028"},
    "clear": {"bg": "#0a0a0f", "fg": NEON_GREEN, "hover": "#0f150a", "active": "#1a2214"},
    "back": {"bg": "#0a0a0f", "fg": NEON_GOLD, "hover": "#181208", "active": "#281c10"},
    "sign": {"bg": "#12121e", "fg": TEXT_WHITE, "hover": "#1e1e30", "active": "#2a2a3e"},
    "dot": {"bg": "#12121e", "fg": NEON_CYAN, "hover": "#1e1e30", "active": "#2a2a3e"},
}

MAP = {"x": "*", "÷": "/", "×": "*", "−": "-"}

class NeonButton(tk.Canvas):
    def __init__(self, parent, text, kind, command, **kwargs):
        s = STYLE.get(kind, STYLE["num"])
        super().__init__(
            parent,
            width=76,
            height=62,
            bg=BG_PANEL,
            highlightthickness=0,
            cursor="hand2",
            **kwargs
        )
        self.text = text
        self.kind = kind
        self.cmd = command
        self.s = s
        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _draw(self, state="normal"):
        self.delete("all")
        s = self.s
        bg = {"normal": s["bg"], "hover": s["hover"], "active": s["active"]}[state]
        fg = s["fg"]

        glow_color = self._dim(fg, 0.12)
        self.create_rectangle(3, 3, 75, 61, fill=glow_color, outline="", width=0)

        self.create_rectangle(1, 1, 73, 59, fill=bg, outline=self._dim(fg, 0.5), width=1)

        self.create_line(5, 2, 69, 2, fill=self._dim(fg, 0.6), width=1)

        fsize = 20 if len(self.text) == 1 else 16
        self.create_text(
            37, 30,
            text=self.text,
            fill=fg,
            font=("Courier", fsize, "bold")
        )
        c = self._dim(fg, 0.4)
        self.create_line(1, 1, 6, 1, fill=c, width=1)
        self.create_line(1, 1, 1, 6, fill=c, width=1)
        self.create_line(68, 1, 73, 1, fill=c, width=1)
        self.create_line(73, 1, 73, 6, fill=c, width=1)
        self.create_line(1, 54, 1, 59, fill=c, width=1)
        self.create_line(1, 59, 6, 59, fill=c, width=1)
        self.create_line(68, 59, 73, 59, fill=c, width=1)
        self.create_line(73, 54, 73, 59, fill=c, width=1)

    @staticmethod
    def _dim(hex_color, alpha):
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        r2 = int(r * alpha)
        g2 = int(g * alpha)
        b2 = int(b * alpha)
        return f"#{r2:02x}{g2:02x}{b2:02x}"

    def _on_enter(self, _):
        self._draw("hover")

    def _on_leave(self, _):
        self._draw("normal")

    def _on_press(self, _):
        self._draw("active")
        self.cmd()

    def _on_release(self, _):
        self._draw("hover")

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CALC_v2.0")
        self.resizable(False, False)
        self.configure(bg=BG_PANEL)

        self._expr = ""
        self._result = ""
        self._just_eq = False
        self.cursor_visible = True

        self._build_ui()
        self._update_display("0", "")
        self._blink_cursor()

    def _build_ui(self):
        hdr = tk.Frame(self, bg=BG_PANEL, pady=4)
        hdr.pack(fill="x", padx=2)
        tk.Label(
            hdr, text="◆ NEON CALC ◆", bg=BG_PANEL, fg=NEON_CYAN,
            font=("Courier", 11, "bold")
        ).pack()
        tk.Label(
            hdr, text="_" * 36, bg=BG_PANEL, fg=DIM_CYAN,
            font=("Courier", 7)
        ).pack()

        disp_frame = tk.Frame(
            self, bg=BG_DISPLAY, highlightbackground=NEON_CYAN,
            highlightthickness=1, padx=12, pady=8
        )
        disp_frame.pack(fill="x", padx=10, pady=(0, 8))

        self.lbl_expr = tk.Label(
            disp_frame, text="", bg=BG_DISPLAY, fg=DIM_CYAN,
            font=("Courier", 11), anchor="e"
        )
        self.lbl_expr.pack(fill="x")

        self.lbl_main = tk.Label(
            disp_frame, text="0", bg=BG_DISPLAY, fg=NEON_CYAN,
            font=("Courier", 36, "bold"), anchor="e"
        )
        self.lbl_main.pack(fill="x")
        btn_frame = tk.Frame(self, bg=BG_PANEL)
        btn_frame.pack(padx=10, pady=(0, 10))
        for row_i, row in enumerate(BUTTONS):
            for col_i, (label, kind) in enumerate(row):
                cmd = self._make_cmd(label, kind)
                btn = NeonButton(btn_frame, label, kind, cmd)
                btn.grid(row=row_i, column=col_i, padx=3, pady=3)

        self.bind("<Key>", self._on_key)

    def _blink_cursor(self):
        cur = "_" if self.cursor_visible else ""
        txt = self.lbl_main.cget("text").rstrip("_")
        self.lbl_main.config(text=txt + cur)
        self.cursor_visible = not self.cursor_visible
        self.after(500, self._blink_cursor)

    def _update_display(self, main_text, expr_text=""):
        self.lbl_main.config(text=main_text)
        self.lbl_expr.config(text=expr_text)

    def _make_cmd(self, label, kind):
        if kind == "num":
            return lambda: self._handle(label, "num")
        elif kind == "op":
            return lambda: self._handle(label, "op")
        elif kind == "eq":
            return lambda: self._handle("=", "eq")
        elif kind == "clear":
            return lambda: self._handle("C", "clear")
        elif kind == "back":
            return lambda: self._handle("⌫", "back")
        elif kind == "sign":
            return lambda: self._handle("±", "sign")
        elif kind == "dot":
            return lambda: self._handle(".", "dot")
        return lambda: None

    def _handle(self, key, kind):
        if kind == "num":
            if self._just_eq:
                self._expr = ""
                self._just_eq = False
            self._expr += key
            self._update_display(key, self._format_expr())
        elif kind == "dot":
            if self._just_eq:
                self._expr = ""
                self._just_eq = False
            current = self._get_current_number()
            if "." not in current:
                if not current:
                    self._expr += "0."
                else:
                    self._expr += "."
                self._update_display(".", self._format_expr())
        elif kind == "op":
            if self._just_eq:
                self._expr = self._result
                self._just_eq = False
            if self._expr and self._expr[-1] in "+-x/÷%":
                self._expr = self._expr[:-1]
            self._expr += key
            self._update_display(key, self._format_expr())
        elif kind == "sign":
            current = self._get_current_number()
            if current:
                if current.startswith("-"):
                    new_num = current[1:]
                else:
                    new_num = "-" + current
                prefix = self._expr[:-len(current)] if current else ""
                self._expr = prefix + new_num
                self._update_display(new_num, self._format_expr())
        elif kind == "eq":
            try:
                expr_to_eval = self._expr.replace("x", "*").replace("÷", "/")
                result = eval(expr_to_eval)
                self._result = str(result)
                self._update_display(self._result, self._format_expr() + "=")
                self._just_eq = True
            except Exception:
                self._update_display("Error", self._format_expr())
                self._expr = ""
                self._just_eq = False
        elif kind == "clear":
            self._expr = ""
            self._result = ""
            self._just_eq = False
            self._update_display("0", "")
        elif kind == "back":
            if self._just_eq:
                self._expr = ""
                self._just_eq = False
            self._expr = self._expr[:-1]
            if not self._expr:
                self._update_display("0", "")
            else:
                self._update_display(self._get_current_number(), self._format_expr())

    def _get_current_number(self):
        import re
        parts = re.split(r"([+\-x/÷])", self._expr)
        return parts[-1] if parts else ""

    def _format_expr(self):
        rev = {"x": "×", "/": "÷", "-": "-", "+": "+"}
        res = self._expr
        for k, v in rev.items():
            res = res.replace(k, v)
        return res

    def _on_key(self, event):
        k = event.keysym
        c = event.char
        if c in "0123456789":
            self._handle(c, "num")
        elif c == ".":
            self._handle(".", "dot")
        elif c == "+":
            self._handle("+", "op")
        elif c in "-_":
            self._handle("-", "op")
        elif c == "*":
            self._handle("x", "op")
        elif c == "/":
            self._handle("÷", "op")
        elif c == "%":
            self._handle("%", "op")
        elif k in ("Return", "KP_Enter"):
            self._handle("=", "eq")
        elif k == "BackSpace":
            self._handle("⌫", "back")
        elif k == "Escape":
            self._handle("C", "clear")

if __name__ == "__main__":
    app = Calculator()
    app.mainloop()