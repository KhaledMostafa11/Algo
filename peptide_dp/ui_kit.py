"""Modern look for Tkinter without extra dependencies.

Tk draws square, hard-edged widgets by default.  This module renders small
anti-aliased sprites (rounded corners, soft shadows, switches, chips) in pure
Python and uses them as ttk image elements and canvas pieces.  Nothing here
touches the DP code; it only changes how the window looks.
"""
import math
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk


# ----------------------------------------------------------------- colour maths
def _rgb(color):
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def _hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in rgb)


def _blend(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def mix(color_a, color_b, t):
    """Blend two #rrggbb colours; t=0 gives color_a, t=1 gives color_b."""
    return _hex(_blend(_rgb(color_a), _rgb(color_b), t))


# ------------------------------------------------------------ signed distances
def _sd_round(x, y, x0, y0, x1, y1, r):
    hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = abs(x - (x0 + x1) / 2) - hx, abs(y - (y0 + y1) / 2) - hy
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def _cov(sd):
    """Anti-aliasing coverage from a signed distance (negative = inside)."""
    return 0.0 if sd >= 0.5 else 1.0 if sd <= -0.5 else 0.5 - sd


def _shade(x, y, rect, r, fill, border, bw, bg, shadow):
    px = _rgb(bg)
    if shadow:
        dy, blur, scol, alpha = shadow
        sd = _sd_round(x, y, rect[0], rect[1] + dy, rect[2], rect[3] + dy, r)
        if sd < blur:
            px = _blend(px, _rgb(scol), alpha * (1.0 if sd <= 0 else (1 - sd / blur) ** 2))
    cov = _cov(_sd_round(x, y, *rect, r))
    if cov > 0:
        inside = _rgb(fill)
        if border:
            inside = _blend(_rgb(border), inside, _cov(_sd_round(x, y, *rect, r) + bw))
        px = _blend(px, inside, cov)
    return px


class Kit:
    """Holds scale, palette, fonts and a sprite cache for one Tk root."""

    def __init__(self, root, palette):
        self.root = root
        self.c = palette
        try:
            self.scale = max(1.0, root.winfo_fpixels("1i") / 96.0)
        except tk.TclError:
            self.scale = 1.0
        self._fonts, self._images = {}, {}
        families = set(tkfont.families(root))
        pick = lambda names: next((n for n in names if n in families), "TkDefaultFont")
        self.family = pick(("Inter", "Segoe UI Variable Text", "Segoe UI", "SF Pro Text",
                            "Helvetica Neue", "Noto Sans", "DejaVu Sans"))
        self.mono = pick(("Cascadia Mono", "Consolas", "SF Mono", "Menlo", "DejaVu Sans Mono"))

    def S(self, value):
        return max(1, round(value * self.scale))

    def font(self, size=10, weight="normal", mono=False, px=False):
        key = (size, weight, mono, px)
        if key not in self._fonts:
            self._fonts[key] = tkfont.Font(root=self.root, family=self.mono if mono else self.family,
                                           size=-int(size) if px else size, weight=weight)
        return self._fonts[key]

    # ----------------------------------------------------------------- sprites
    def sprite(self, key, w, h, fn):
        if key not in self._images:
            img = tk.PhotoImage(master=self.root, width=w, height=h)
            rows = ["{" + " ".join(_hex(fn(i + .5, j + .5)) for i in range(w)) + "}" for j in range(h)]
            img.put(" ".join(rows))
            self._images[key] = img
        return self._images[key]

    def rounded(self, w, h, r, fill, bg, border=None, bw=1.0):
        rect = (0, 0, w, h)
        return self.sprite(("rr", w, h, r, fill, bg, border, bw), w, h,
                           lambda x, y: _shade(x, y, rect, r, fill, border, bw, bg, None))

    def stretchy(self, r, fill, bg, border=None, bw=1.0):
        """Small nine-patch source: corners are r pixels, the middle can stretch."""
        return self.rounded(2 * r + 2, 2 * r + 2, r, fill, bg, border, bw)

    def circle(self, d, fill, bg):
        return self.rounded(d, d, d / 2, fill, bg)

    def box_sprites(self, m, r, fill, border, bg, shadow):
        key = ("box", m, r, fill, border, bg, shadow)
        if key in self._images:
            return self._images[key]
        d = m + 2                      # depth of the edge bands
        v = 2 * (m + r) + 4            # virtual card used to sample the sprites
        rect = (m, m, v - m, v - m)
        sh = lambda x, y: _shade(x, y, rect, r, fill, border, 1.0, bg, shadow)
        n = m + r
        parts = {}
        for name, (ox, oy) in {"tl": (0, 0), "tr": (v - n, 0), "bl": (0, v - n), "br": (v - n, v - n)}.items():
            parts[name] = self.sprite(key + (name,), n, n, lambda x, y, ox=ox, oy=oy: sh(x + ox, y + oy))
        parts["top"] = [_hex(sh(v / 2, i + .5)) for i in range(d)]
        parts["bottom"] = [_hex(sh(v / 2, v - d + i + .5)) for i in range(d)]
        parts["left"] = [_hex(sh(i + .5, v / 2)) for i in range(d)]
        parts["right"] = [_hex(sh(v - d + i + .5, v / 2)) for i in range(d)]
        self._images[key] = parts
        return parts

    def paint_box(self, cv, w, h, m, r, fill, border, bg, shadow=None, tag="box"):
        """Paint an anti-aliased rounded box (optionally with a soft shadow) on a canvas."""
        cv.delete(tag)
        n, d = m + r, m + 2
        if w < 2 * n or h < 2 * n:
            return
        p = self.box_sprites(m, r, fill, border, bg, shadow)
        cv.create_rectangle(n, d, w - n, h - d, fill=fill, outline="", tags=tag)
        cv.create_rectangle(d, n, w - d, h - n, fill=fill, outline="", tags=tag)
        for i in range(d):
            cv.create_line(n, i, w - n, i, fill=p["top"][i], tags=tag)
            cv.create_line(n, h - d + i, w - n, h - d + i, fill=p["bottom"][i], tags=tag)
            cv.create_line(i, n, i, h - n, fill=p["left"][i], tags=tag)
            cv.create_line(w - d + i, n, w - d + i, h - n, fill=p["right"][i], tags=tag)
        cv.create_image(0, 0, image=p["tl"], anchor="nw", tags=tag)
        cv.create_image(w, 0, image=p["tr"], anchor="ne", tags=tag)
        cv.create_image(0, h, image=p["bl"], anchor="sw", tags=tag)
        cv.create_image(w, h, image=p["br"], anchor="se", tags=tag)
        cv.tag_lower(tag)

    def switch(self, on, bg):
        c = self.c
        w, h = self.S(40), self.S(22)
        track = c["coral"] if on else "#C9D3E6"
        kr = h / 2 - self.S(3)
        kx = w - h / 2 if on else h / 2

        def px(x, y):
            base = _shade(x, y, (0, 0, w, h), h / 2, track, None, 0, bg, None)
            shadow = _cov(math.hypot(x - kx, y - h / 2 - 1) - kr - 1) * .18
            base = _blend(base, _rgb("#0F172A"), shadow)
            return _blend(base, _rgb("#FFFFFF"), _cov(math.hypot(x - kx, y - h / 2) - kr))

        return self.sprite(("switch", on, bg, w, h, track), w, h, px)

    def chip(self, size, fill, edge, bg):
        r = max(4, int(size * .28))
        return self.rounded(size, size, r, fill, bg, edge, 1.0)


class Card(tk.Canvas):
    """White rounded panel with a soft shadow; widgets go into ``card.body``."""

    def __init__(self, master, kit, fit=True, pad=14, radius=16, fill=None, bg=None):
        c = kit.c
        self.kit, self.fit = kit, fit
        self.fill, self.page = fill or c["white"], bg or c["background"]
        self.margin, self.radius = kit.S(10), kit.S(radius)
        self.offset = self.margin + kit.S(pad)
        self.shadow = (kit.S(3), kit.S(9), c["shadow"], .13)
        super().__init__(master, background=self.page, highlightthickness=0, bd=0, width=10, height=10)
        self.body = ttk.Frame(self, style="Card.TFrame")
        self._window = self.create_window(self.offset, self.offset, window=self.body, anchor="nw")
        self.bind("<Configure>", self._resize)
        if fit:
            self.body.bind("<Configure>", lambda _e: self._fit())
            self.after_idle(self._fit)

    def _fit(self):
        need = self.body.winfo_reqheight() + 2 * self.offset
        if abs(int(self.cget("height")) - need) > 1:
            self.configure(height=need)

    def refit(self):
        """Re-measure after the content's requested height changed."""
        self.after_idle(lambda: (self.update_idletasks(), self._fit()))

    def _resize(self, event):
        self.kit.paint_box(self, event.width, event.height, self.margin, self.radius, self.fill,
                           self.kit.c["border"], self.page, self.shadow)
        self.itemconfigure(self._window, width=max(1, event.width - 2 * self.offset),
                           height=max(1, event.height - 2 * self.offset))


class Tile(tk.Canvas):
    """Small rounded stat tile: a muted label and a bold value."""

    def __init__(self, master, kit, label, value="-"):
        self.kit, self.label, self.value, self.tone = kit, label, value, None
        super().__init__(master, background=kit.c["white"], highlightthickness=0, bd=0, height=kit.S(54))
        self.bind("<Configure>", lambda _e: self.draw())

    def set(self, value, tone=None, label=None):
        self.value, self.tone = value, tone
        if label:
            self.label = label
        self.draw()

    def draw(self):
        kit, c = self.kit, self.kit.c
        w, h = self.winfo_width(), self.winfo_height()
        kit.paint_box(self, w, h, 0, kit.S(12), c["field"], None, c["white"])
        self.delete("txt")
        pad = kit.S(14)
        self.create_text(pad, h * .3, anchor="w", text=self.label, font=kit.font(9), fill=c["muted"], tags="txt")
        self.create_text(pad, h * .68, anchor="w", text=self.value, font=kit.font(14, "bold"),
                         fill=self.tone or c["navy"], tags="txt")


# ---------------------------------------------------------------------- theme
def apply_theme(kit):
    c, S, F = kit.c, kit.S, kit.font
    root = kit.root
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure(".", font=F(10), foreground=c["text"], background=c["background"],
                 bordercolor=c["border"], focuscolor=c["background"])
    st.configure("TFrame", background=c["background"])
    st.configure("Card.TFrame", background=c["white"])
    st.configure("TLabel", background=c["background"], foreground=c["text"])
    st.configure("Card.TLabel", background=c["white"], foreground=c["text"])
    st.configure("Field.TLabel", background=c["white"], foreground=c["muted"], font=F(9, "bold"))
    st.configure("Hint.TLabel", background=c["white"], foreground=c["muted"], font=F(9))
    st.configure("CardTitle.TLabel", background=c["white"], foreground=c["navy"], font=F(12, "bold"))
    st.configure("Sub.TLabel", background=c["white"], foreground=c["muted"], font=F(9))
    st.configure("Status.TLabel", background=c["white"], foreground=c["muted"], font=F(9), padding=(S(20), S(7)))

    # buttons (rounded pills built from nine-patch sprites)
    r = S(16)

    def button(name, fill, hover, press, fg, bg, disabled=("#E3E9F4", "#9AA7BC"), bold=True, border=None):
        n = lambda color, ring=None: str(kit.stretchy(r, color, bg, ring or border, 2.0 if ring else 1.0))
        st.element_create(name + ".button", "image", n(fill), ("disabled", n(disabled[0])),
                          ("pressed", n(press)), ("active", n(hover)), ("focus", n(fill, c["blue"])),
                          border=(r, r, r, r), padding=(S(16), S(7), S(16), S(7)), sticky="nswe")
        st.layout(name + ".TButton", [(name + ".button", {"sticky": "nswe", "children": [
            ("Button.label", {"sticky": "nswe"})]})])
        st.configure(name + ".TButton", foreground=fg, font=F(10, "bold" if bold else "normal"), anchor="center")
        st.map(name + ".TButton", foreground=[("disabled", disabled[1])])

    button("Primary", c["button"], c["button_hover"], c["button_press"], "#FFFFFF", c["white"])
    button("Secondary", c["soft_blue"], "#DCE7FB", "#CBDAF6", c["blue_ink"], c["white"])
    st.layout("TButton", st.layout("Secondary.TButton"))
    st.configure("TButton", foreground=c["blue_ink"], font=F(10, "bold"), anchor="center")

    # segmented tabs
    tr = S(14)
    ts = lambda color: str(kit.stretchy(tr, color, c["white"]))
    st.element_create("Seg.tab", "image", ts(c["white"]), ("selected", ts(c["coral_soft"])),
                      ("active", ts(c["field"])), border=(tr, tr, tr, tr),
                      padding=(S(14), S(5), S(14), S(5)), sticky="nswe")
    st.layout("Seg.TRadiobutton", [("Seg.tab", {"sticky": "nswe", "children": [
        ("Radiobutton.label", {"sticky": "nswe"})]})])
    st.configure("Seg.TRadiobutton", background=c["white"], foreground=c["muted"], font=F(10, "bold"), anchor="center")
    st.map("Seg.TRadiobutton", foreground=[("selected", c["coral_ink"])], background=[("active", c["white"])])

    # text fields and drop-downs
    fr = S(10)
    fs = lambda fill, ring=None: str(kit.stretchy(fr, fill, c["white"], ring or c["border"], 2.0 if ring else 1.0))
    st.element_create("Field.field", "image", fs(c["field"]), ("focus", fs(c["field"], c["blue"])),
                      ("readonly", fs(c["field"])), border=(fr, fr, fr, fr),
                      padding=(S(10), S(7), S(10), S(7)), sticky="nswe")
    st.layout("Field.TEntry", [("Field.field", {"sticky": "nswe", "children": [
        ("Entry.padding", {"sticky": "nswe", "children": [("Entry.textarea", {"sticky": "nswe"})]})]})])
    st.configure("Field.TEntry", fieldbackground=c["field"], foreground=c["text"], insertcolor=c["navy"],
                 selectbackground=c["coral_soft"], selectforeground=c["navy"])
    st.map("Field.TEntry", fieldbackground=[("focus", c["white"])])
    st.layout("Field.TCombobox", [("Field.field", {"sticky": "nswe", "children": [
        ("Combobox.downarrow", {"side": "right", "sticky": "ns"}),
        ("Combobox.padding", {"expand": "1", "sticky": "nswe", "children": [
            ("Combobox.textarea", {"sticky": "nswe"})]})]})])
    flat = c["field"]
    st.configure("Field.TCombobox", fieldbackground=flat, background=flat, foreground=c["text"],
                 arrowcolor=c["muted"], bordercolor=flat, lightcolor=flat, darkcolor=flat, arrowsize=S(14),
                 selectbackground=flat, selectforeground=c["text"], insertcolor=c["navy"])
    st.map("Field.TCombobox", fieldbackground=[("readonly", flat), ("focus", flat)],
           background=[("readonly", flat), ("active", flat), ("focus", flat)],
           foreground=[("disabled", c["muted"]), ("readonly", c["text"]), ("focus", c["text"])],
           selectbackground=[("readonly", flat), ("focus", flat)],
           selectforeground=[("readonly", c["text"]), ("focus", c["text"])],
           lightcolor=[("focus", c["blue"])], darkcolor=[("focus", c["blue"])],
           bordercolor=[("focus", c["blue"])], arrowcolor=[("focus", c["blue"])])
    root.option_add("*TCombobox*Listbox.background", c["white"])
    root.option_add("*TCombobox*Listbox.foreground", c["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", c["coral_soft"])
    root.option_add("*TCombobox*Listbox.selectForeground", c["navy"])
    root.option_add("*TCombobox*Listbox.font", F(10))
    root.option_add("*TCombobox*Listbox.relief", "flat")

    # on/off switch
    st.element_create("Switch.indicator", "image", str(kit.switch(False, c["white"])),
                      ("selected", str(kit.switch(True, c["white"]))), sticky="")
    st.layout("Switch.TCheckbutton", [("Checkbutton.padding", {"sticky": "nswe", "children": [
        ("Switch.indicator", {"side": "left", "sticky": ""}),
        ("Checkbutton.label", {"side": "left", "sticky": "nswe"})]})])
    st.configure("Switch.TCheckbutton", background=c["white"], foreground=c["muted"], font=F(9), padding=(0, 0))
    st.map("Switch.TCheckbutton", background=[("active", c["white"])])

    # slim scrollbars
    for orient in ("Vertical", "Horizontal"):
        name = f"Slim.{orient}.TScrollbar"
        st.layout(name, [(f"{orient}.Scrollbar.trough", {"sticky": "nswe", "children": [
            (f"{orient}.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
        st.configure(name, troughcolor=c["white"], background="#CBD5E8", bordercolor=c["white"],
                     lightcolor="#CBD5E8", darkcolor="#CBD5E8", gripcount=0, arrowsize=S(8), relief="flat")
        st.map(name, background=[("active", "#A9B8D4"), ("pressed", "#8EA0C2")],
               lightcolor=[("active", "#A9B8D4")], darkcolor=[("active", "#A9B8D4")])
    st.configure("Page.Vertical.TScrollbar", troughcolor=c["background"], background="#C3CFE6",
                 bordercolor=c["background"], lightcolor="#C3CFE6", darkcolor="#C3CFE6", arrowsize=S(8))
    st.layout("Page.Vertical.TScrollbar", st.layout("Slim.Vertical.TScrollbar"))
    return st
