import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import hashlib
import secrets
from datetime import datetime, date
import calendar
import math
import random

# ─── RENK PALETİ ───────────────────────────────────────────────────────────────
BG_DARK      = "#0D1117"
BG_CARD      = "#161B22"
BG_CARD2     = "#1C2333"
ACCENT_TEAL  = "#00D4AA"
ACCENT_BLUE  = "#4FC3F7"
ACCENT_GOLD  = "#FFB74D"
ACCENT_RED   = "#FF6B6B"
ACCENT_PURPLE= "#CE93D8"
ACCENT_GREEN = "#69F0AE"
TEXT_PRIMARY = "#E6EDF3"
TEXT_MUTED   = "#8B949E"
TEXT_DIM     = "#484F58"
BORDER       = "#30363D"
HOVER        = "#21262D"

# ─── VERİ DOSYALARI ────────────────────────────────────────────────────────────
USERS_FILE = os.path.join(os.path.expanduser("~"), "finansal_kullanicilar.json")
DATA_FILE  = os.path.join(os.path.expanduser("~"), "finansal_data.json")

# ─── KULLANICI YÖNETİMİ ────────────────────────────────────────────────────────
def hash_sifre(sifre, tuz=None):
    if tuz is None:
        tuz = secrets.token_hex(16)
    ozet = hashlib.sha256((tuz + sifre).encode("utf-8")).hexdigest()
    return ozet, tuz

def kullanici_yukle():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def kullanici_kaydet(kullanicilar):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(kullanicilar, f, ensure_ascii=False, indent=2)

def kullanici_veri_dosyasi(kullanici_adi):
    temiz = "".join(c for c in kullanici_adi if c.isalnum() or c in "_-")
    return os.path.join(os.path.expanduser("~"), f"finansal_data_{temiz}.json")

def load_data(dosya=None):
    if dosya is None:
        dosya = DATA_FILE
    default = {
        "gelirler": [], "giderler": [], "butce": {},
        "tasarruflar": [], "borclar": [], "yatirimlar": [],
        "hedefler": [], "ay_butce": {}
    }
    if os.path.exists(dosya):
        try:
            with open(dosya, "r", encoding="utf-8") as f:
                d = json.load(f)
                for k in default:
                    if k not in d:
                        d[k] = default[k]
                return d
        except:
            return default
    return default

def save_data(data, dosya=None):
    if dosya is None:
        dosya = DATA_FILE
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ─── YARDIMCI FONKSİYONLAR ────────────────────────────────────────────────────
def fmt_para(tutar):
    try:
        return f"₺{float(tutar):,.2f}"
    except:
        return "₺0,00"

def bugun():
    return date.today().strftime("%Y-%m-%d")

def bu_ay():
    return date.today().strftime("%Y-%m")

def ay_filtrele(liste, ay=None):
    if ay is None:
        ay = bu_ay()
    return [x for x in liste if x.get("tarih","").startswith(ay)]

# ─── ÖZEL WİDGET'LAR ──────────────────────────────────────────────────────────
class CardFrame(tk.Frame):
    def __init__(self, parent, title="", accent=ACCENT_TEAL, **kwargs):
        super().__init__(parent, bg=BG_CARD, relief="flat",
                         highlightbackground=BORDER, highlightthickness=1,
                         **kwargs)
        if title:
            hdr = tk.Frame(self, bg=BG_CARD)
            hdr.pack(fill="x", padx=16, pady=(14,4))
            bar = tk.Frame(hdr, bg=accent, width=3, height=16)
            bar.pack(side="left", padx=(0,8))
            bar.pack_propagate(False)
            tk.Label(hdr, text=title, font=("Consolas",10,"bold"),
                     fg=accent, bg=BG_CARD).pack(side="left")

class MiniCard(tk.Frame):
    def __init__(self, parent, label, value, color=ACCENT_TEAL, icon="◆", **kwargs):
        super().__init__(parent, bg=BG_CARD2, relief="flat",
                         highlightbackground=BORDER, highlightthickness=1,
                         **kwargs)
        self.configure(cursor="hand2")
        inner = tk.Frame(self, bg=BG_CARD2)
        inner.pack(fill="both", expand=True, padx=14, pady=12)

        top = tk.Frame(inner, bg=BG_CARD2)
        top.pack(fill="x")
        tk.Label(top, text=icon, font=("Segoe UI",14), fg=color, bg=BG_CARD2).pack(side="left")
        tk.Label(top, text=label, font=("Consolas",8), fg=TEXT_MUTED, bg=BG_CARD2).pack(side="left", padx=6)

        self.val_label = tk.Label(inner, text=value, font=("Consolas",15,"bold"),
                                   fg=color, bg=BG_CARD2)
        self.val_label.pack(anchor="w", pady=(4,0))

        # Hover efekti
        for w in [self, inner, top, self.val_label]:
            w.bind("<Enter>", lambda e: self.config(highlightbackground=color))
            w.bind("<Leave>", lambda e: self.config(highlightbackground=BORDER))

    def update_value(self, value):
        self.val_label.config(text=value)

class StyledButton(tk.Button):
    def __init__(self, parent, text, command=None, color=ACCENT_TEAL, small=False, **kwargs):
        pad = (8,4) if small else (14,8)
        fs  = 8 if small else 9
        super().__init__(parent, text=text, command=command,
                         font=("Consolas",fs,"bold"), fg=BG_DARK, bg=color,
                         relief="flat", cursor="hand2", activebackground=color,
                         activeforeground=BG_DARK, padx=pad[0], pady=pad[1], **kwargs)
        self.color = color
        self.bind("<Enter>", lambda e: self.config(bg=self._darken(color)))
        self.bind("<Leave>", lambda e: self.config(bg=color))

    def _darken(self, hex_color):
        r,g,b = int(hex_color[1:3],16), int(hex_color[3:5],16), int(hex_color[5:7],16)
        r,g,b = max(0,r-30), max(0,g-30), max(0,b-30)
        return f"#{r:02x}{g:02x}{b:02x}"

class StyledEntry(tk.Entry):
    def __init__(self, parent, placeholder="", **kwargs):
        super().__init__(parent, font=("Consolas",10), fg=TEXT_PRIMARY,
                         bg=BG_DARK, relief="flat", insertbackground=ACCENT_TEAL,
                         highlightbackground=BORDER, highlightthickness=1,
                         highlightcolor=ACCENT_TEAL, **kwargs)
        self.placeholder = placeholder
        self.placeholder_active = False
        if placeholder:
            self.insert(0, placeholder)
            self.config(fg=TEXT_DIM)
            self.placeholder_active = True
            self.bind("<FocusIn>",  self._clear_ph)
            self.bind("<FocusOut>", self._restore_ph)

    def _clear_ph(self, e):
        if self.placeholder_active:
            self.delete(0,"end")
            self.config(fg=TEXT_PRIMARY)
            self.placeholder_active = False

    def _restore_ph(self, e):
        if not self.get():
            self.insert(0, self.placeholder)
            self.config(fg=TEXT_DIM)
            self.placeholder_active = True

    def get_value(self):
        if self.placeholder_active:
            return ""
        return self.get()

class ProgressBar(tk.Canvas):
    def __init__(self, parent, value=0, maximum=100, color=ACCENT_TEAL, height=8, **kwargs):
        super().__init__(parent, height=height, bg=BG_DARK, highlightthickness=0, **kwargs)
        self.color   = color
        self.maximum = maximum
        self.bind("<Configure>", lambda e: self.draw(value))
        self.draw(value)

    def draw(self, value):
        self.delete("all")
        w = self.winfo_width() or 200
        h = self.winfo_height()
        # bg
        self.create_rounded_rect(0, 0, w, h, 4, fill=BG_CARD2, outline="")
        # bar
        pct = min(1.0, max(0.0, value / (self.maximum or 1)))
        bw  = max(0, int(w * pct))
        if bw > 6:
            self.create_rounded_rect(0, 0, bw, h, 4, fill=self.color, outline="")
        # glow
        self.create_text(w-4, h//2, text=f"{pct*100:.0f}%",
                         font=("Consolas",7), fill=TEXT_MUTED, anchor="e")

    def create_rounded_rect(self, x1,y1,x2,y2,r,**kw):
        self.create_arc(x1,y1,x1+2*r,y1+2*r, start=90,  extent=90,  style="pieslice",**kw)
        self.create_arc(x2-2*r,y1,x2,y1+2*r, start=0,   extent=90,  style="pieslice",**kw)
        self.create_arc(x1,y2-2*r,x1+2*r,y2, start=180, extent=90,  style="pieslice",**kw)
        self.create_arc(x2-2*r,y2-2*r,x2,y2, start=270, extent=90,  style="pieslice",**kw)
        self.create_rectangle(x1+r,y1,x2-r,y2,**kw)
        self.create_rectangle(x1,y1+r,x2,y2-r,**kw)

# PieChart sınıfı kullanılmadığı için kaldırılmıştır.

# ─── DİYALOG PENCERELERI ──────────────────────────────────────────────────────
class GelirEkleDialog(tk.Toplevel):
    def __init__(self, parent, callback, mevcut=None):
        super().__init__(parent)
        self.callback = callback
        self.title("Gelir Ekle / Düzenle")
        self.configure(bg=BG_DARK)
        self.resizable(False,False)
        self.grab_set()
        self._build(mevcut)
        self.geometry("440x380")
        self._center()

    def _center(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width()-440)//2
        y = self.master.winfo_y() + (self.master.winfo_height()-380)//2
        self.geometry(f"440x380+{x}+{y}")

    def _build(self, mevcut):
        card = CardFrame(self, "💰 Gelir Bilgisi", ACCENT_GREEN)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        fields = tk.Frame(card, bg=BG_CARD)
        fields.pack(fill="x", padx=16, pady=8)

        def row(lbl, widget):
            tk.Label(fields, text=lbl, font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,2))
            widget.pack(fill="x", ipady=6)

        self.aciklama = StyledEntry(fields, "örn: Maaş, Kira Geliri...")
        row("Açıklama", self.aciklama)

        self.tutar = StyledEntry(fields, "0.00")
        row("Tutar (₺)", self.tutar)

        self.tur_var = tk.StringVar(value="Maaş")
        tur_frame = tk.Frame(fields, bg=BG_CARD)
        tk.Label(fields, text="Gelir Türü", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,2))
        turler = ["Maaş", "Ek Gelir", "Pasif Gelir", "Diğer"]
        for t in turler:
            rb = tk.Radiobutton(tur_frame, text=t, variable=self.tur_var, value=t,
                                font=("Consolas",9), fg=TEXT_PRIMARY, bg=BG_CARD,
                                selectcolor=ACCENT_GREEN, activebackground=BG_CARD,
                                activeforeground=ACCENT_GREEN, indicatoron=1,
                                relief="flat", cursor="hand2")
            rb.pack(side="left", padx=6)
        tur_frame.pack(fill="x")

        self.tarih = StyledEntry(fields, bugun())
        row("Tarih (YYYY-AA-GG)", self.tarih)

        if mevcut:
            self.aciklama.delete(0,"end"); self.aciklama.insert(0, mevcut.get("aciklama",""))
            self.aciklama.config(fg=TEXT_PRIMARY); self.aciklama.placeholder_active=False
            self.tutar.delete(0,"end"); self.tutar.insert(0, str(mevcut.get("tutar","")))
            self.tutar.config(fg=TEXT_PRIMARY); self.tutar.placeholder_active=False
            self.tur_var.set(mevcut.get("tur","Maaş"))
            self.tarih.delete(0,"end"); self.tarih.insert(0, mevcut.get("tarih", bugun()))
            self.tarih.config(fg=TEXT_PRIMARY); self.tarih.placeholder_active=False

        btn_f = tk.Frame(card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=16, pady=(12,8))
        StyledButton(btn_f, "✓ Kaydet", self._kaydet, ACCENT_GREEN).pack(side="right", padx=4)
        StyledButton(btn_f, "✕ İptal",  self.destroy, ACCENT_RED).pack(side="right")

    def _kaydet(self):
        aciklama = self.aciklama.get_value()
        try:
            tutar = float(self.tutar.get_value().replace(",","."))
            assert tutar > 0
        except:
            messagebox.showerror("Hata","Geçerli bir tutar girin!", parent=self); return
        if not aciklama:
            messagebox.showerror("Hata","Açıklama gerekli!", parent=self); return
        self.callback({
            "aciklama": aciklama,
            "tutar": tutar,
            "tur": self.tur_var.get(),
            "tarih": self.tarih.get_value() or bugun()
        })
        self.destroy()

class GiderEkleDialog(tk.Toplevel):
    def __init__(self, parent, callback, mevcut=None):
        super().__init__(parent)
        self.callback = callback
        self.title("Gider Ekle / Düzenle")
        self.configure(bg=BG_DARK)
        self.resizable(False,False)
        self.grab_set()
        self._build(mevcut)
        self.geometry("440x420")
        self._center()

    def _center(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width()-440)//2
        y = self.master.winfo_y() + (self.master.winfo_height()-420)//2
        self.geometry(f"440x420+{x}+{y}")

    def _build(self, mevcut):
        card = CardFrame(self, "💸 Gider Bilgisi", ACCENT_RED)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        fields = tk.Frame(card, bg=BG_CARD)
        fields.pack(fill="x", padx=16, pady=8)

        def row(lbl, widget):
            tk.Label(fields, text=lbl, font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,2))
            widget.pack(fill="x", ipady=6)

        self.aciklama = StyledEntry(fields, "örn: Kira, Market, Fatura...")
        row("Açıklama", self.aciklama)

        self.tutar = StyledEntry(fields, "0.00")
        row("Tutar (₺)", self.tutar)

        self.kategori_var = tk.StringVar(value="Sabit Gider")
        tk.Label(fields, text="Kategori", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,2))
        kategoriler = ["Sabit Gider","Değişken Gider","Temel İhtiyaç","Sosyal/Kişisel","Diğer"]
        cat_cb = ttk.Combobox(fields, textvariable=self.kategori_var,
                              values=kategoriler, state="readonly",
                              font=("Consolas",9), height=8)
        cat_cb.pack(fill="x", ipady=6)

        self.periyot_var = tk.StringVar(value="Tekrarsız")
        tk.Label(fields, text="Periyot", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,2))
        pf = tk.Frame(fields, bg=BG_CARD)
        for p in ["Tekrarsız","Aylık","Yıllık"]:
            tk.Radiobutton(pf, text=p, variable=self.periyot_var, value=p,
                           font=("Consolas",9), fg=TEXT_PRIMARY, bg=BG_CARD,
                           selectcolor=ACCENT_RED, activebackground=BG_CARD,
                           indicatoron=1, relief="flat", cursor="hand2").pack(side="left", padx=6)
        pf.pack(fill="x")

        self.tarih = StyledEntry(fields, bugun())
        row("Tarih (YYYY-AA-GG)", self.tarih)

        if mevcut:
            for entry, key in [(self.aciklama,"aciklama"),(self.tutar,"tutar"),(self.tarih,"tarih")]:
                entry.delete(0,"end"); entry.insert(0, str(mevcut.get(key,"")))
                entry.config(fg=TEXT_PRIMARY); entry.placeholder_active=False
            self.kategori_var.set(mevcut.get("kategori","Sabit Gider"))
            self.periyot_var.set(mevcut.get("periyot","Tekrarsız"))

        btn_f = tk.Frame(card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=16, pady=(12,8))
        StyledButton(btn_f, "✓ Kaydet", self._kaydet, ACCENT_RED).pack(side="right", padx=4)
        StyledButton(btn_f, "✕ İptal",  self.destroy, ACCENT_PURPLE).pack(side="right")

    def _kaydet(self):
        aciklama = self.aciklama.get_value()
        try:
            tutar = float(self.tutar.get_value().replace(",","."))
            assert tutar > 0
        except:
            messagebox.showerror("Hata","Geçerli bir tutar girin!", parent=self); return
        if not aciklama:
            messagebox.showerror("Hata","Açıklama gerekli!", parent=self); return
        self.callback({
            "aciklama": aciklama,
            "tutar": tutar,
            "kategori": self.kategori_var.get(),
            "periyot": self.periyot_var.get(),
            "tarih": self.tarih.get_value() or bugun()
        })
        self.destroy()

class BorcEkleDialog(tk.Toplevel):
    def __init__(self, parent, callback, mevcut=None):
        super().__init__(parent)
        self.callback = callback
        self.title("Borç Ekle / Düzenle")
        self.configure(bg=BG_DARK)
        self.resizable(False, True)
        self.grab_set()
        self._build(mevcut)
        self.update_idletasks()
        h = min(self.winfo_reqheight() + 20, self.winfo_screenheight() - 100)
        x = self.master.winfo_x() + (self.master.winfo_width() - 440) // 2
        y = self.master.winfo_y() + (self.master.winfo_height() - h) // 2
        self.geometry(f"440x{h}+{x}+{y}")

    def _build(self, mevcut):
        # Kaydırılabilir yapı
        outer = tk.Frame(self, bg=BG_DARK)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=BG_DARK, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        inner = tk.Frame(canvas, bg=BG_DARK)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        card = CardFrame(inner, "🏦 Borç Bilgisi", ACCENT_GOLD)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        fields = tk.Frame(card, bg=BG_CARD)
        fields.pack(fill="x", padx=16, pady=8)

        def row(lbl, widget):
            tk.Label(fields, text=lbl, font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
            widget.pack(fill="x", ipady=5)

        self.aciklama = StyledEntry(fields, "örn: Konut Kredisi, Taşıt Kredisi...")
        row("Borç Adı", self.aciklama)

        self.toplam = StyledEntry(fields, "0.00")
        row("Toplam Borç (₺)", self.toplam)

        self.kalan = StyledEntry(fields, "0.00")
        row("Kalan Borç (₺)", self.kalan)

        self.aylik = StyledEntry(fields, "0.00")
        row("Aylık Ödeme (₺)", self.aylik)

        self.faiz = StyledEntry(fields, "0.0")
        row("Faiz Oranı (%)", self.faiz)

        self.tur_var = tk.StringVar(value="Kredi")
        tf = tk.Frame(fields, bg=BG_CARD)
        tk.Label(fields, text="Borç Türü", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
        for t in ["Kredi","Kredi Kartı","Kişisel","Diğer"]:
            tk.Radiobutton(tf, text=t, variable=self.tur_var, value=t,
                           font=("Consolas",9), fg=TEXT_PRIMARY, bg=BG_CARD,
                           selectcolor=ACCENT_GOLD, activebackground=BG_CARD,
                           indicatoron=1, relief="flat", cursor="hand2").pack(side="left", padx=4)
        tf.pack(fill="x")

        if mevcut:
            for entry, key in [(self.aciklama,"aciklama"),(self.toplam,"toplam"),
                                (self.kalan,"kalan"),(self.aylik,"aylik"),(self.faiz,"faiz")]:
                entry.delete(0,"end"); entry.insert(0, str(mevcut.get(key,"")))
                entry.config(fg=TEXT_PRIMARY); entry.placeholder_active=False
            self.tur_var.set(mevcut.get("tur","Kredi"))

        btn_f = tk.Frame(card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=16, pady=(10,12))
        StyledButton(btn_f, "✓ Kaydet", self._kaydet, ACCENT_GOLD).pack(side="right", padx=4)
        StyledButton(btn_f, "✕ İptal",  self.destroy, ACCENT_RED).pack(side="right")

    def _kaydet(self):
        try:
            toplam = float(self.toplam.get_value().replace(",","."))
            kalan  = float(self.kalan.get_value().replace(",","."))
            aylik  = float(self.aylik.get_value().replace(",","."))
            faiz   = float(self.faiz.get_value().replace(",","."))
        except:
            messagebox.showerror("Hata","Geçersiz sayısal değer!", parent=self); return
        aciklama = self.aciklama.get_value()
        if not aciklama:
            messagebox.showerror("Hata","Borç adı gerekli!", parent=self); return
        self.callback({
            "aciklama": aciklama, "toplam": toplam, "kalan": kalan,
            "aylik": aylik, "faiz": faiz, "tur": self.tur_var.get(),
            "tarih": bugun()
        })
        self.destroy()

class YatirimEkleDialog(tk.Toplevel):
    def __init__(self, parent, callback, mevcut=None):
        super().__init__(parent)
        self.callback = callback
        self.title("Yatırım Ekle / Düzenle")
        self.configure(bg=BG_DARK)
        self.resizable(False, True)
        self.grab_set()
        self._build(mevcut)
        self.update_idletasks()
        h = min(self.winfo_reqheight() + 20, self.winfo_screenheight() - 100)
        x = self.master.winfo_x() + (self.master.winfo_width() - 440) // 2
        y = self.master.winfo_y() + (self.master.winfo_height() - h) // 2
        self.geometry(f"440x{h}+{x}+{y}")

    def _build(self, mevcut):
        outer = tk.Frame(self, bg=BG_DARK)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=BG_DARK, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        inner = tk.Frame(canvas, bg=BG_DARK)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        card = CardFrame(inner, "📈 Yatırım Bilgisi", ACCENT_BLUE)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        fields = tk.Frame(card, bg=BG_CARD)
        fields.pack(fill="x", padx=16, pady=8)

        def row(lbl, widget):
            tk.Label(fields, text=lbl, font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
            widget.pack(fill="x", ipady=5)

        self.aciklama = StyledEntry(fields, "örn: Borsa, Altın, Döviz...")
        row("Yatırım Adı", self.aciklama)

        self.maliyet = StyledEntry(fields, "0.00")
        row("Alış Maliyeti (₺)", self.maliyet)

        self.guncel = StyledEntry(fields, "0.00")
        row("Güncel Değer (₺)", self.guncel)

        self.tur_var = tk.StringVar(value="Hisse Senedi")
        tk.Label(fields, text="Yatırım Türü", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
        turler = ["Hisse Senedi","Tahvil/Bono","Altın","Döviz","Fon","Kripto","Diğer"]
        tur_cb = ttk.Combobox(fields, textvariable=self.tur_var, values=turler,
                              state="readonly", font=("Consolas",9), height=10)
        tur_cb.pack(fill="x", ipady=6)

        self.risk_var = tk.StringVar(value="Orta")
        tk.Label(fields, text="Risk Düzeyi", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
        rf = tk.Frame(fields, bg=BG_CARD)
        for r,c in [("Düşük",ACCENT_GREEN),("Orta",ACCENT_GOLD),("Yüksek",ACCENT_RED)]:
            tk.Radiobutton(rf, text=r, variable=self.risk_var, value=r,
                           font=("Consolas",9), fg=c, bg=BG_CARD,
                           selectcolor=c, activebackground=BG_CARD,
                           indicatoron=1, relief="flat", cursor="hand2").pack(side="left", padx=8)
        rf.pack(fill="x")

        if mevcut:
            for entry,key in [(self.aciklama,"aciklama"),(self.maliyet,"maliyet"),(self.guncel,"guncel")]:
                entry.delete(0,"end"); entry.insert(0, str(mevcut.get(key,"")))
                entry.config(fg=TEXT_PRIMARY); entry.placeholder_active=False
            self.tur_var.set(mevcut.get("tur","Hisse Senedi"))
            self.risk_var.set(mevcut.get("risk","Orta"))

        btn_f = tk.Frame(card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=16, pady=(10,12))
        StyledButton(btn_f, "✓ Kaydet", self._kaydet, ACCENT_BLUE).pack(side="right", padx=4)
        StyledButton(btn_f, "✕ İptal",  self.destroy, ACCENT_RED).pack(side="right")

    def _kaydet(self):
        try:
            maliyet = float(self.maliyet.get_value().replace(",","."))
            guncel  = float(self.guncel.get_value().replace(",","."))
        except:
            messagebox.showerror("Hata","Geçersiz sayısal değer!", parent=self); return
        aciklama = self.aciklama.get_value()
        if not aciklama:
            messagebox.showerror("Hata","Yatırım adı gerekli!", parent=self); return
        self.callback({
            "aciklama": aciklama, "maliyet": maliyet, "guncel": guncel,
            "tur": self.tur_var.get(), "risk": self.risk_var.get(),
            "tarih": bugun()
        })
        self.destroy()

class HedefEkleDialog(tk.Toplevel):
    def __init__(self, parent, callback, mevcut=None):
        super().__init__(parent)
        self.callback = callback
        self.title("Hedef Ekle / Düzenle")
        self.configure(bg=BG_DARK)
        self.resizable(False, True)
        self.grab_set()
        self._build(mevcut)
        self.update_idletasks()
        h = min(self.winfo_reqheight() + 20, self.winfo_screenheight() - 100)
        x = self.master.winfo_x() + (self.master.winfo_width() - 440) // 2
        y = self.master.winfo_y() + (self.master.winfo_height() - h) // 2
        self.geometry(f"440x{h}+{x}+{y}")

    def _build(self, mevcut):
        outer = tk.Frame(self, bg=BG_DARK)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=BG_DARK, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        inner = tk.Frame(canvas, bg=BG_DARK)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        card = CardFrame(inner, "🎯 Finansal Hedef", ACCENT_PURPLE)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        fields = tk.Frame(card, bg=BG_CARD)
        fields.pack(fill="x", padx=16, pady=8)

        def row(lbl, widget):
            tk.Label(fields, text=lbl, font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
            widget.pack(fill="x", ipady=5)

        self.aciklama = StyledEntry(fields, "örn: Araba Almak, Tatil Fonu...")
        row("Hedef Açıklaması", self.aciklama)

        self.hedef_tutar = StyledEntry(fields, "0.00")
        row("Hedef Tutar (₺)", self.hedef_tutar)

        self.mevcut_tutar = StyledEntry(fields, "0.00")
        row("Mevcut Birikim (₺)", self.mevcut_tutar)

        self.bitis = StyledEntry(fields, "2025-12-31")
        row("Hedef Tarihi (YYYY-AA-GG)", self.bitis)

        self.vade_var = tk.StringVar(value="Kısa Vadeli")
        tk.Label(fields, text="Vade", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(6,2))
        vf = tk.Frame(fields, bg=BG_CARD)
        for v in ["Kısa Vadeli","Orta Vadeli","Uzun Vadeli"]:
            tk.Radiobutton(vf, text=v, variable=self.vade_var, value=v,
                           font=("Consolas",9), fg=TEXT_PRIMARY, bg=BG_CARD,
                           selectcolor=ACCENT_PURPLE, activebackground=BG_CARD,
                           indicatoron=1, relief="flat", cursor="hand2").pack(side="left", padx=4)
        vf.pack(fill="x")

        if mevcut:
            for entry,key in [(self.aciklama,"aciklama"),(self.hedef_tutar,"hedef_tutar"),
                               (self.mevcut_tutar,"mevcut_tutar"),(self.bitis,"bitis")]:
                entry.delete(0,"end"); entry.insert(0, str(mevcut.get(key,"")))
                entry.config(fg=TEXT_PRIMARY); entry.placeholder_active=False
            self.vade_var.set(mevcut.get("vade","Kısa Vadeli"))

        btn_f = tk.Frame(card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=16, pady=(10,12))
        StyledButton(btn_f, "✓ Kaydet", self._kaydet, ACCENT_PURPLE).pack(side="right", padx=4)
        StyledButton(btn_f, "✕ İptal",  self.destroy, ACCENT_RED).pack(side="right")

    def _kaydet(self):
        try:
            hedef   = float(self.hedef_tutar.get_value().replace(",","."))
            mevcut  = float(self.mevcut_tutar.get_value().replace(",","."))
        except:
            messagebox.showerror("Hata","Geçersiz tutar!", parent=self); return
        aciklama = self.aciklama.get_value()
        if not aciklama:
            messagebox.showerror("Hata","Açıklama gerekli!", parent=self); return
        self.callback({
            "aciklama": aciklama, "hedef_tutar": hedef,
            "mevcut_tutar": mevcut, "bitis": self.bitis.get_value(),
            "vade": self.vade_var.get(), "tarih": bugun()
        })
        self.destroy()

# ─── ANA UYGULAMA ──────────────────────────────────────────────────────────────
class FinansalApp(tk.Tk):
    def __init__(self, kullanici_adi="misafir", adsoyad="Kullanıcı",
                 veri_dosyasi=None, login_pencere=None):
        super().__init__()
        self.kullanici_adi  = kullanici_adi
        self.adsoyad        = adsoyad
        self.veri_dosyasi   = veri_dosyasi or DATA_FILE
        self.login_pencere  = login_pencere

        self.title(f"💎 Finansal Yönetici — {adsoyad}")
        self.configure(bg=BG_DARK)
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.protocol("WM_DELETE_WINDOW", self._cikis)

        # ttk stili
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=BG_DARK, background=BG_DARK,
                         foreground=TEXT_PRIMARY, selectbackground=BG_CARD2,
                         bordercolor=BORDER, arrowcolor=ACCENT_TEAL)
        style.configure("Treeview", background=BG_CARD, fieldbackground=BG_CARD,
                         foreground=TEXT_PRIMARY, bordercolor=BORDER, font=("Consolas",9))
        style.configure("Treeview.Heading", background=BG_CARD2, foreground=ACCENT_TEAL,
                         font=("Consolas",9,"bold"), relief="flat")
        style.map("Treeview", background=[("selected", BG_CARD2)],
                  foreground=[("selected", ACCENT_TEAL)])
        style.configure("Vertical.TScrollbar", background=BG_CARD2,
                         troughcolor=BG_DARK, bordercolor=BORDER, arrowcolor=TEXT_MUTED)

        self.data = load_data(self.veri_dosyasi)
        self.active_tab = tk.StringVar(value="panel")
        self._build_ui()
        self.show_tab("panel")

    def _cikis(self):
        save_data(self.data, self.veri_dosyasi)
        if self.login_pencere:
            self.login_pencere.destroy()
        self.destroy()

    def _build_ui(self):
        # Başlık çubuğu
        header = tk.Frame(self, bg=BG_CARD, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        hf = tk.Frame(header, bg=BG_CARD)
        hf.pack(fill="both", expand=True, padx=20, pady=10)

        # Logo
        logo_f = tk.Frame(hf, bg=BG_CARD)
        logo_f.pack(side="left")
        tk.Label(logo_f, text="◈", font=("Consolas",22), fg=ACCENT_TEAL, bg=BG_CARD).pack(side="left")
        title_f = tk.Frame(logo_f, bg=BG_CARD)
        title_f.pack(side="left", padx=8)
        tk.Label(title_f, text="FİNANSAL YÖNETİCİ", font=("Consolas",13,"bold"),
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
        tk.Label(title_f, text="Kişisel Finans Takip Sistemi",
                 font=("Consolas",8), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

        # Çıkış butonu
        cikis_btn = tk.Button(hf, text="⏻  Çıkış",
                              font=("Consolas",8,"bold"), fg=ACCENT_RED, bg=BG_CARD,
                              relief="flat", cursor="hand2",
                              activebackground=HOVER, activeforeground=ACCENT_RED,
                              command=self._oturumu_kapat)
        cikis_btn.pack(side="right", padx=(8,0))

        # Kullanıcı bilgisi
        kullanici_f = tk.Frame(hf, bg=BG_CARD,
                               highlightbackground=BORDER, highlightthickness=1)
        kullanici_f.pack(side="right", padx=8)
        tk.Label(kullanici_f, text="👤", font=("Consolas",11),
                 fg=ACCENT_TEAL, bg=BG_CARD).pack(side="left", padx=(8,4))
        uf = tk.Frame(kullanici_f, bg=BG_CARD)
        uf.pack(side="left", pady=4, padx=(0,8))
        tk.Label(uf, text=self.adsoyad, font=("Consolas",9,"bold"),
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
        tk.Label(uf, text=f"@{self.kullanici_adi}", font=("Consolas",7),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

        # Tarih
        self.tarih_lbl = tk.Label(hf, font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD)
        self.tarih_lbl.pack(side="right", padx=8)
        self._update_clock()

        # Ayırıcı
        tk.Frame(self, bg=ACCENT_TEAL, height=2).pack(fill="x")

        # Ana layout
        main = tk.Frame(self, bg=BG_DARK)
        main.pack(fill="both", expand=True)

        # Sol kenar çubuğu
        sidebar = tk.Frame(main, bg=BG_CARD, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x")

        nav_items = [
            ("panel",    "⬡", "Genel Panel"),
            ("gelir",    "▲", "Gelir Yönetimi"),
            ("gider",    "▼", "Gider Yönetimi"),
            ("butce",    "◉", "Bütçe Planlama"),
            ("tasarruf", "◈", "Tasarruf Takibi"),
            ("borc",     "⬠", "Borç Yönetimi"),
            ("yatirim",  "◆", "Yatırım Takibi"),
            ("hedef",    "◎", "Finansal Hedefler"),
            ("analiz",   "≋", "Analiz & Rapor"),
            ("oneri",    "✦", "Finansal Öneriler"),
        ]

        colors = {
            "panel": ACCENT_TEAL, "gelir": ACCENT_GREEN, "gider": ACCENT_RED,
            "butce": ACCENT_BLUE, "tasarruf": ACCENT_GOLD, "borc": ACCENT_GOLD,
            "yatirim": ACCENT_BLUE, "hedef": ACCENT_PURPLE, "analiz": ACCENT_TEAL,
            "oneri": ACCENT_PURPLE
        }

        self.nav_buttons = {}
        for key, icon, label in nav_items:
            c = colors[key]
            btn = tk.Button(sidebar, text=f"  {icon}  {label}",
                            font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD,
                            relief="flat", anchor="w", cursor="hand2",
                            activebackground=HOVER, activeforeground=c,
                            command=lambda k=key: self.show_tab(k))
            btn.pack(fill="x", pady=1)
            self.nav_buttons[key] = (btn, c)

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", pady=8)

        # Kaydet butonu
        save_btn = tk.Button(sidebar, text="  💾  Kaydet",
                             font=("Consolas",9,"bold"), fg=ACCENT_GREEN, bg=BG_CARD,
                             relief="flat", anchor="w", cursor="hand2",
                             activebackground=HOVER, activeforeground=ACCENT_GREEN,
                             command=self._kaydet_bildirim)
        save_btn.pack(fill="x", pady=1)

        # İçerik alanı
        self.content = tk.Frame(main, bg=BG_DARK)
        self.content.pack(side="left", fill="both", expand=True)

        # Tab frame'leri
        self.tabs = {}
        for key, _, _ in nav_items:
            f = tk.Frame(self.content, bg=BG_DARK)
            self.tabs[key] = f

        self._build_panel_tab()
        self._build_gelir_tab()
        self._build_gider_tab()
        self._build_butce_tab()
        self._build_tasarruf_tab()
        self._build_borc_tab()
        self._build_yatirim_tab()
        self._build_hedef_tab()
        self._build_analiz_tab()
        self._build_oneri_tab()

    def _update_clock(self):
        now = datetime.now()
        self.tarih_lbl.config(text=f"📅 {now.strftime('%d.%m.%Y  %H:%M:%S')}")
        self.after(1000, self._update_clock)

    def _kaydet_bildirim(self):
        save_data(self.data, self.veri_dosyasi)
        messagebox.showinfo("Kaydedildi", "✓ Veriler başarıyla kaydedildi!", parent=self)

    def _oturumu_kapat(self):
        if messagebox.askyesno("Çıkış",
                "Oturumu kapatmak istiyor musunuz?\nVeriler otomatik kaydedilecek.",
                parent=self):
            save_data(self.data, self.veri_dosyasi)
            self.destroy()
            if self.login_pencere:
                # Login penceresini temizleyip tekrar göster
                self.login_pencere.kullanici_entry.delete(0, "end")
                self.login_pencere.sifre_entry.delete(0, "end")
                self.login_pencere.hata_lbl.config(text="")
                self.login_pencere.deiconify()
                self.login_pencere._mod_degistir("giris")

    def show_tab(self, key):
        for k, f in self.tabs.items():
            f.pack_forget()
        self.tabs[key].pack(fill="both", expand=True)

        for k, (btn, c) in self.nav_buttons.items():
            if k == key:
                btn.config(bg=HOVER, fg=c)
            else:
                btn.config(bg=BG_CARD, fg=TEXT_MUTED)

        # Refresh
        refresh_map = {
            "panel": self._refresh_panel,
            "gelir": self._refresh_gelir,
            "gider": self._refresh_gider,
            "butce": self._refresh_butce,
            "tasarruf": self._refresh_tasarruf,
            "borc": self._refresh_borc,
            "yatirim": self._refresh_yatirim,
            "hedef": self._refresh_hedef,
            "analiz": self._refresh_analiz,
            "oneri": self._refresh_oneri,
        }
        if key in refresh_map:
            refresh_map[key]()

    # ── PANEL ─────────────────────────────────────────────────────────────────
    def _build_panel_tab(self):
        f = self.tabs["panel"]

        # Başlık
        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="⬡  GENEL FİNANSAL DURUM PANELİ",
                 font=("Consolas",14,"bold"), fg=ACCENT_TEAL, bg=BG_DARK).pack(side="left")
        tk.Label(hdr, text=bu_ay(), font=("Consolas",9), fg=TEXT_MUTED, bg=BG_DARK).pack(side="right")

        # Mini kartlar (2 satır x 3)
        grid = tk.Frame(f, bg=BG_DARK)
        grid.pack(fill="x", padx=20, pady=4)

        self.panel_cards = {}
        card_defs = [
            ("toplam_gelir",   "Toplam Gelir",        "▲", ACCENT_GREEN),
            ("toplam_gider",   "Toplam Gider",        "▼", ACCENT_RED),
            ("net_nakit",      "Net Nakit Akışı",     "⇄", ACCENT_TEAL),
            ("toplam_varlik",  "Toplam Varlıklar",    "◆", ACCENT_BLUE),
            ("toplam_borc",    "Toplam Borçlar",      "⬠", ACCENT_GOLD),
            ("net_finansal",   "Net Finansal Durum",  "◈", ACCENT_PURPLE),
        ]
        for i, (key, label, icon, color) in enumerate(card_defs):
            col = i % 3
            row = i // 3
            card = MiniCard(grid, label, "₺0,00", color, icon)
            card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            grid.columnconfigure(col, weight=1)
            self.panel_cards[key] = card

        # Alt kısım: Son işlemler (grafik kaldırıldı)
        bottom = tk.Frame(f, bg=BG_DARK)
        bottom.pack(fill="both", expand=True, padx=20, pady=8)

        # Son işlemler tüm alanı kaplasın
        son_card = CardFrame(bottom, "📋 Son İşlemler", ACCENT_TEAL)
        son_card.pack(fill="both", expand=True)

        cols = ("Tarih","Tür","Açıklama","Tutar")
        self.son_tree = ttk.Treeview(son_card, columns=cols, show="headings", height=14)
        for c,w in zip(cols,[90,80,200,100]):
            self.son_tree.heading(c, text=c)
            self.son_tree.column(c, width=w, anchor="w")
        self.son_tree.pack(fill="both", expand=True, padx=12, pady=8)

    def _refresh_panel(self):
        ay = bu_ay()
        gelirler = ay_filtrele(self.data["gelirler"], ay)
        giderler = ay_filtrele(self.data["giderler"], ay)

        top_gelir = sum(x["tutar"] for x in gelirler)
        top_gider = sum(x["tutar"] for x in giderler)
        net_nakit = top_gelir - top_gider

        # Varlıklar = Yatırımların güncel değeri + tasarruflar
        yatirim_deger = sum(y.get("guncel",0) for y in self.data["yatirimlar"])
        tasarruf_top  = sum(t.get("tutar",0) for t in self.data["tasarruflar"])
        top_varlik    = yatirim_deger + tasarruf_top

        top_borc   = sum(b.get("kalan",0) for b in self.data["borclar"])
        net_fin    = top_varlik - top_borc

        self.panel_cards["toplam_gelir"].update_value(fmt_para(top_gelir))
        self.panel_cards["toplam_gider"].update_value(fmt_para(top_gider))

        nc_color = ACCENT_GREEN if net_nakit >= 0 else ACCENT_RED
        self.panel_cards["net_nakit"].val_label.config(text=fmt_para(net_nakit), fg=nc_color)

        self.panel_cards["toplam_varlik"].update_value(fmt_para(top_varlik))
        self.panel_cards["toplam_borc"].update_value(fmt_para(top_borc))

        nf_color = ACCENT_GREEN if net_fin >= 0 else ACCENT_RED
        self.panel_cards["net_finansal"].val_label.config(text=fmt_para(net_fin), fg=nf_color)

        # Son işlemler
        for row in self.son_tree.get_children():
            self.son_tree.delete(row)

        tum_islemler = (
            [(x["tarih"], "GELİR", x["aciklama"], x["tutar"]) for x in self.data["gelirler"]] +
            [(x["tarih"], "GİDER", x["aciklama"], -x["tutar"]) for x in self.data["giderler"]]
        )
        tum_islemler.sort(key=lambda x: x[0], reverse=True)
        for tarih, tur, aciklama, tutar in tum_islemler[:15]:
            renk = "gelir" if tur == "GELİR" else "gider"
            isaretli = fmt_para(abs(tutar)) if tutar > 0 else f"-{fmt_para(abs(tutar))}"
            self.son_tree.insert("", "end", values=(tarih, tur, aciklama, isaretli),
                                  tags=(renk,))
        self.son_tree.tag_configure("gelir", foreground=ACCENT_GREEN)
        self.son_tree.tag_configure("gider", foreground=ACCENT_RED)

        # Pasta grafik kaldırıldı

    # ── GELİR ─────────────────────────────────────────────────────────────────
    def _build_gelir_tab(self):
        f = self.tabs["gelir"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="▲  GELİR YÖNETİMİ",
                 font=("Consolas",14,"bold"), fg=ACCENT_GREEN, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "+ Gelir Ekle", self._gelir_ekle_dialog, ACCENT_GREEN).pack(side="right")

        # Özet kartlar
        ozet = tk.Frame(f, bg=BG_DARK)
        ozet.pack(fill="x", padx=20, pady=4)
        self.gelir_cards = {}
        for i,(key,label,icon) in enumerate([
            ("maas","Maaş Gelirleri","💼"),
            ("ek","Ek Gelirler","⚡"),
            ("pasif","Pasif Gelirler","💤"),
            ("toplam","Toplam Gelir","✦"),
        ]):
            c = [ACCENT_GREEN,ACCENT_TEAL,ACCENT_BLUE,ACCENT_GOLD][i]
            card = MiniCard(ozet, label, "₺0,00", c, icon)
            card.pack(side="left", fill="x", expand=True, padx=4)
            self.gelir_cards[key] = card

        # Tablo
        table_card = CardFrame(f, "📋 Gelir Listesi", ACCENT_GREEN)
        table_card.pack(fill="both", expand=True, padx=20, pady=8)

        tf = tk.Frame(table_card, bg=BG_CARD)
        tf.pack(fill="both", expand=True, padx=12, pady=8)

        cols = ("Tarih","Tür","Açıklama","Tutar")
        self.gelir_tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        for c,w in zip(cols,[100,100,260,120]):
            self.gelir_tree.heading(c, text=c)
            self.gelir_tree.column(c, width=w)

        sb = ttk.Scrollbar(tf, orient="vertical", command=self.gelir_tree.yview)
        self.gelir_tree.configure(yscrollcommand=sb.set)
        self.gelir_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        btn_f = tk.Frame(table_card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=12, pady=(0,8))
        StyledButton(btn_f, "✏ Düzenle", self._gelir_duzenle, ACCENT_BLUE, small=True).pack(side="left", padx=4)
        StyledButton(btn_f, "🗑 Sil", self._gelir_sil, ACCENT_RED, small=True).pack(side="left")

    def _gelir_ekle_dialog(self):
        GelirEkleDialog(self, self._gelir_kaydet)

    def _gelir_kaydet(self, kayit):
        self.data["gelirler"].append(kayit)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_gelir()

    def _gelir_duzenle(self):
        sel = self.gelir_tree.selection()
        if not sel: return
        idx = self.gelir_tree.index(sel[0])
        mevcut = self.data["gelirler"][idx]
        def cb(yeni):
            self.data["gelirler"][idx] = yeni
            save_data(self.data, self.veri_dosyasi)
            self._refresh_gelir()
        GelirEkleDialog(self, cb, mevcut)

    def _gelir_sil(self):
        sel = self.gelir_tree.selection()
        if not sel: return
        if not messagebox.askyesno("Onay","Bu geliri silmek istediğinize emin misiniz?", parent=self): return
        idx = self.gelir_tree.index(sel[0])
        self.data["gelirler"].pop(idx)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_gelir()

    def _refresh_gelir(self):
        for row in self.gelir_tree.get_children():
            self.gelir_tree.delete(row)

        maas = ek = pasif = 0.0
        for g in sorted(self.data["gelirler"], key=lambda x: x["tarih"], reverse=True):
            self.gelir_tree.insert("", "end", values=(
                g["tarih"], g["tur"], g["aciklama"], fmt_para(g["tutar"])))
            t = g["tur"]
            if t == "Maaş": maas += g["tutar"]
            elif t == "Ek Gelir": ek += g["tutar"]
            elif t == "Pasif Gelir": pasif += g["tutar"]

        self.gelir_cards["maas"].update_value(fmt_para(maas))
        self.gelir_cards["ek"].update_value(fmt_para(ek))
        self.gelir_cards["pasif"].update_value(fmt_para(pasif))
        self.gelir_cards["toplam"].update_value(fmt_para(maas+ek+pasif))


    # ── GİDER ─────────────────────────────────────────────────────────────────
    def _build_gider_tab(self):
        f = self.tabs["gider"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="▼  GİDER YÖNETİMİ",
                 font=("Consolas",14,"bold"), fg=ACCENT_RED, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "+ Gider Ekle", self._gider_ekle_dialog, ACCENT_RED).pack(side="right")

        ozet = tk.Frame(f, bg=BG_DARK)
        ozet.pack(fill="x", padx=20, pady=4)
        self.gider_cards = {}
        for i,(key,label,icon) in enumerate([
            ("sabit","Sabit Giderler","🔒"),
            ("degisken","Değişken Giderler","🔄"),
            ("temel","Temel İhtiyaç","🏠"),
            ("sosyal","Sosyal/Kişisel","🎭"),
        ]):
            c = [ACCENT_RED,ACCENT_GOLD,ACCENT_BLUE,ACCENT_PURPLE][i]
            card = MiniCard(ozet, label, "₺0,00", c, icon)
            card.pack(side="left", fill="x", expand=True, padx=4)
            self.gider_cards[key] = card

        # Pasta grafik kaldırıldı, sadece tablo
        main_f = tk.Frame(f, bg=BG_DARK)
        main_f.pack(fill="both", expand=True, padx=20, pady=4)

        table_card = CardFrame(main_f, "📋 Gider Listesi", ACCENT_RED)
        table_card.pack(fill="both", expand=True)

        tf = tk.Frame(table_card, bg=BG_CARD)
        tf.pack(fill="both", expand=True, padx=12, pady=8)

        cols = ("Tarih","Kategori","Periyot","Açıklama","Tutar")
        self.gider_tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        for c,w in zip(cols,[90,110,80,200,100]):
            self.gider_tree.heading(c, text=c)
            self.gider_tree.column(c, width=w)

        sb = ttk.Scrollbar(tf, orient="vertical", command=self.gider_tree.yview)
        self.gider_tree.configure(yscrollcommand=sb.set)
        self.gider_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        btn_f = tk.Frame(table_card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=12, pady=(0,8))
        StyledButton(btn_f, "✏ Düzenle", self._gider_duzenle, ACCENT_BLUE, small=True).pack(side="left", padx=4)
        StyledButton(btn_f, "🗑 Sil", self._gider_sil, ACCENT_RED, small=True).pack(side="left")

    def _gider_ekle_dialog(self):
        GiderEkleDialog(self, self._gider_kaydet)

    def _gider_kaydet(self, kayit):
        self.data["giderler"].append(kayit)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_gider()

    def _gider_duzenle(self):
        sel = self.gider_tree.selection()
        if not sel: return
        idx = self.gider_tree.index(sel[0])
        mevcut = self.data["giderler"][idx]
        def cb(yeni):
            self.data["giderler"][idx] = yeni
            save_data(self.data, self.veri_dosyasi)
            self._refresh_gider()
        GiderEkleDialog(self, cb, mevcut)

    def _gider_sil(self):
        sel = self.gider_tree.selection()
        if not sel: return
        if not messagebox.askyesno("Onay","Bu gideri silmek istediğinize emin misiniz?", parent=self): return
        idx = self.gider_tree.index(sel[0])
        self.data["giderler"].pop(idx)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_gider()

    def _refresh_gider(self):
        for row in self.gider_tree.get_children():
            self.gider_tree.delete(row)

        kat_map = {"Sabit Gider":"sabit","Değişken Gider":"degisken",
                   "Temel İhtiyaç":"temel","Sosyal/Kişisel":"sosyal"}
        totals = {k:0.0 for k in ["sabit","degisken","temel","sosyal"]}

        for g in sorted(self.data["giderler"], key=lambda x: x["tarih"], reverse=True):
            self.gider_tree.insert("", "end", values=(
                g["tarih"], g.get("kategori",""), g.get("periyot",""),
                g["aciklama"], fmt_para(g["tutar"])))
            k = kat_map.get(g.get("kategori",""), None)
            if k: totals[k] += g["tutar"]

        for key, val in totals.items():
            self.gider_cards[key].update_value(fmt_para(val))

        # Pasta grafik çizimi kaldırıldı


    # ── BÜTÇE ─────────────────────────────────────────────────────────────────
    def _build_butce_tab(self):
        f = self.tabs["butce"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="◉  BÜTÇE PLANLAMA",
                 font=("Consolas",14,"bold"), fg=ACCENT_BLUE, bg=BG_DARK).pack(side="left")

        # Bütçe kategorileri
        left = tk.Frame(f, bg=BG_DARK)
        left.pack(fill="both", expand=True, padx=20, pady=4)

        # Bütçe limitleri ayarlama
        limit_card = CardFrame(left, "🎛 Aylık Bütçe Limitleri", ACCENT_BLUE)
        limit_card.pack(fill="x", pady=(0,8))

        kategoriler = ["Sabit Gider","Değişken Gider","Temel İhtiyaç","Sosyal/Kişisel","Diğer"]
        self.butce_entries = {}
        self.butce_progress = {}

        grid = tk.Frame(limit_card, bg=BG_CARD)
        grid.pack(fill="x", padx=16, pady=8)

        for i, kat in enumerate(kategoriler):
            row_f = tk.Frame(grid, bg=BG_CARD)
            row_f.pack(fill="x", pady=4)

            tk.Label(row_f, text=kat, font=("Consolas",9), fg=TEXT_PRIMARY,
                     bg=BG_CARD, width=18, anchor="w").pack(side="left")

            mevcut_limit = self.data["ay_butce"].get(kat, 0)
            entry = StyledEntry(row_f, f"{mevcut_limit:.2f}")
            entry.delete(0,"end"); entry.insert(0, f"{mevcut_limit:.2f}")
            entry.config(fg=TEXT_PRIMARY); entry.placeholder_active = False
            entry.pack(side="left", padx=8, ipadx=6, ipady=4)
            self.butce_entries[kat] = entry

        StyledButton(limit_card, "💾 Limitleri Kaydet", self._butce_kaydet, ACCENT_BLUE).pack(
            padx=16, pady=(0,12), anchor="w")

        # Gerçekleşme analizi
        analiz_card = CardFrame(left, "📊 Bütçe Gerçekleşme Analizi (Bu Ay)", ACCENT_TEAL)
        analiz_card.pack(fill="both", expand=True)

        self.butce_analiz_frame = tk.Frame(analiz_card, bg=BG_CARD)
        self.butce_analiz_frame.pack(fill="both", expand=True, padx=16, pady=8)

    def _butce_kaydet(self):
        for kat, entry in self.butce_entries.items():
            try:
                val = float(entry.get().replace(",","."))
                self.data["ay_butce"][kat] = val
            except: pass
        save_data(self.data, self.veri_dosyasi)
        self._refresh_butce()
        messagebox.showinfo("Kaydedildi","Bütçe limitleri kaydedildi!", parent=self)

    def _refresh_butce(self):
        # Limitleri güncelle
        for kat, entry in self.butce_entries.items():
            entry.delete(0,"end")
            entry.insert(0, f"{self.data['ay_butce'].get(kat, 0):.2f}")

        # Analiz frameni temizle
        for w in self.butce_analiz_frame.winfo_children():
            w.destroy()

        kategoriler = ["Sabit Gider","Değişken Gider","Temel İhtiyaç","Sosyal/Kişisel","Diğer"]
        ay_giderler = ay_filtrele(self.data["giderler"])
        kat_gercek = {}
        for g in ay_giderler:
            k = g.get("kategori","Diğer")
            kat_gercek[k] = kat_gercek.get(k,0) + g["tutar"]

        for kat in kategoriler:
            limit   = self.data["ay_butce"].get(kat, 0)
            gercek  = kat_gercek.get(kat, 0)
            pct     = (gercek/limit*100) if limit > 0 else 0
            asim    = gercek > limit and limit > 0

            row = tk.Frame(self.butce_analiz_frame, bg=BG_CARD)
            row.pack(fill="x", pady=6)

            top = tk.Frame(row, bg=BG_CARD)
            top.pack(fill="x")
            color = ACCENT_RED if asim else ACCENT_GREEN
            tk.Label(top, text=kat, font=("Consolas",9,"bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(side="left")
            durum = f"⚠ Aşım! {fmt_para(gercek-limit)}" if asim else f"✓ Kalan: {fmt_para(limit-gercek)}"
            tk.Label(top, text=durum, font=("Consolas",8), fg=color, bg=BG_CARD).pack(side="right")

            tk.Label(row, text=f"  {fmt_para(gercek)} / {fmt_para(limit)}  ({pct:.1f}%)",
                     font=("Consolas",8), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

            pb = ProgressBar(row, gercek, max(limit,1), color=color, height=10)
            pb.pack(fill="x", pady=(4,0))
            pb.draw(gercek)

    # ── TASARRUF ──────────────────────────────────────────────────────────────
    def _build_tasarruf_tab(self):
        f = self.tabs["tasarruf"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="◈  TASARRUF TAKİBİ",
                 font=("Consolas",14,"bold"), fg=ACCENT_GOLD, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "+ Tasarruf Ekle", self._tasarruf_ekle, ACCENT_GOLD).pack(side="right")

        # Özet
        ozet = tk.Frame(f, bg=BG_DARK)
        ozet.pack(fill="x", padx=20, pady=4)
        self.tasarruf_cards = {}
        for i,(key,label,icon) in enumerate([
            ("toplam","Toplam Tasarruf","💰"),
            ("bu_ay","Bu Ay Tasarruf","📅"),
            ("oran","Tasarruf Oranı","📊"),
        ]):
            c = [ACCENT_GOLD,ACCENT_GREEN,ACCENT_BLUE][i]
            card = MiniCard(ozet, label, "₺0,00" if i<2 else "% 0", c, icon)
            card.pack(side="left", fill="x", expand=True, padx=4)
            self.tasarruf_cards[key] = card

        table_card = CardFrame(f, "📋 Tasarruf Kayıtları", ACCENT_GOLD)
        table_card.pack(fill="both", expand=True, padx=20, pady=8)

        tf = tk.Frame(table_card, bg=BG_CARD)
        tf.pack(fill="both", expand=True, padx=12, pady=8)

        cols = ("Tarih","Açıklama","Tutar")
        self.tasarruf_tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        for c,w in zip(cols,[120,300,150]):
            self.tasarruf_tree.heading(c, text=c)
            self.tasarruf_tree.column(c, width=w)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tasarruf_tree.yview)
        self.tasarruf_tree.configure(yscrollcommand=sb.set)
        self.tasarruf_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        btn_f = tk.Frame(table_card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=12, pady=(0,8))
        StyledButton(btn_f, "🗑 Sil", self._tasarruf_sil, ACCENT_RED, small=True).pack(side="left")

    def _tasarruf_ekle(self):
        top = tk.Toplevel(self)
        top.title("Tasarruf Ekle")
        top.configure(bg=BG_DARK)
        top.resizable(False,False)
        top.grab_set()
        top.geometry("400x260")

        card = CardFrame(top, "💰 Tasarruf Kaydı", ACCENT_GOLD)
        card.pack(fill="both", expand=True, padx=16, pady=16)
        f = tk.Frame(card, bg=BG_CARD)
        f.pack(fill="x", padx=16, pady=8)

        tk.Label(f, text="Açıklama", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
        aciklama = StyledEntry(f, "örn: Maaş artışından tasarruf...")
        aciklama.pack(fill="x", ipady=6, pady=(2,8))

        tk.Label(f, text="Tutar (₺)", font=("Consolas",9), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
        tutar = StyledEntry(f, "0.00")
        tutar.pack(fill="x", ipady=6, pady=(2,8))

        def kaydet():
            try:
                t = float(tutar.get_value().replace(",","."))
                assert t > 0
            except:
                messagebox.showerror("Hata","Geçerli tutar girin!", parent=top); return
            a = aciklama.get_value()
            if not a:
                messagebox.showerror("Hata","Açıklama gerekli!", parent=top); return
            self.data["tasarruflar"].append({"aciklama":a,"tutar":t,"tarih":bugun()})
            save_data(self.data, self.veri_dosyasi)
            self._refresh_tasarruf()
            top.destroy()

        bf = tk.Frame(card, bg=BG_CARD)
        bf.pack(fill="x", padx=16, pady=8)
        StyledButton(bf, "✓ Kaydet", kaydet, ACCENT_GOLD).pack(side="right", padx=4)
        StyledButton(bf, "✕ İptal", top.destroy, ACCENT_RED).pack(side="right")

    def _tasarruf_sil(self):
        sel = self.tasarruf_tree.selection()
        if not sel: return
        if not messagebox.askyesno("Onay","Bu kaydı silmek istiyor musunuz?", parent=self): return
        idx = self.tasarruf_tree.index(sel[0])
        self.data["tasarruflar"].pop(idx)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_tasarruf()

    def _refresh_tasarruf(self):
        for row in self.tasarruf_tree.get_children():
            self.tasarruf_tree.delete(row)

        toplam = 0.0
        bu_ay_top = 0.0
        for t in sorted(self.data["tasarruflar"], key=lambda x: x["tarih"], reverse=True):
            self.tasarruf_tree.insert("", "end", values=(t["tarih"], t["aciklama"], fmt_para(t["tutar"])))
            toplam += t["tutar"]
            if t["tarih"].startswith(bu_ay()):
                bu_ay_top += t["tutar"]

        self.tasarruf_cards["toplam"].update_value(fmt_para(toplam))
        self.tasarruf_cards["bu_ay"].update_value(fmt_para(bu_ay_top))

        # Oran hesabı
        ay_gelir = sum(g["tutar"] for g in ay_filtrele(self.data["gelirler"]))
        oran = (bu_ay_top / ay_gelir * 100) if ay_gelir > 0 else 0
        self.tasarruf_cards["oran"].update_value(f"% {oran:.1f}")


    # ── BORÇ ──────────────────────────────────────────────────────────────────
    def _build_borc_tab(self):
        f = self.tabs["borc"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="⬠  BORÇ YÖNETİMİ",
                 font=("Consolas",14,"bold"), fg=ACCENT_GOLD, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "+ Borç Ekle", self._borc_ekle_dialog, ACCENT_GOLD).pack(side="right")

        ozet = tk.Frame(f, bg=BG_DARK)
        ozet.pack(fill="x", padx=20, pady=4)
        self.borc_cards = {}
        for i,(key,label,icon) in enumerate([
            ("toplam_borc","Toplam Borç","⬠"),
            ("aylik_odeme","Aylık Ödemeler","📅"),
            ("borc_gelir","Borç/Gelir Oranı","📊"),
        ]):
            c = [ACCENT_GOLD,ACCENT_RED,ACCENT_PURPLE][i]
            card = MiniCard(ozet, label, "₺0,00" if i<2 else "% 0", c, icon)
            card.pack(side="left", fill="x", expand=True, padx=4)
            self.borc_cards[key] = card

        table_card = CardFrame(f, "📋 Borç Listesi", ACCENT_GOLD)
        table_card.pack(fill="both", expand=True, padx=20, pady=8)

        tf = tk.Frame(table_card, bg=BG_CARD)
        tf.pack(fill="both", expand=True, padx=12, pady=8)

        cols = ("Tür","Açıklama","Toplam","Kalan","Aylık Ödeme","Faiz %","İlerleme")
        self.borc_tree = ttk.Treeview(tf, columns=cols, show="headings", height=12)
        for c,w in zip(cols,[80,180,100,100,110,70,80]):
            self.borc_tree.heading(c, text=c)
            self.borc_tree.column(c, width=w)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.borc_tree.yview)
        self.borc_tree.configure(yscrollcommand=sb.set)
        self.borc_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        btn_f = tk.Frame(table_card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=12, pady=(0,8))
        StyledButton(btn_f, "✏ Düzenle", self._borc_duzenle, ACCENT_BLUE, small=True).pack(side="left", padx=4)
        StyledButton(btn_f, "🗑 Sil", self._borc_sil, ACCENT_RED, small=True).pack(side="left")

    def _borc_ekle_dialog(self):
        BorcEkleDialog(self, self._borc_kaydet)

    def _borc_kaydet(self, kayit):
        self.data["borclar"].append(kayit)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_borc()

    def _borc_duzenle(self):
        sel = self.borc_tree.selection()
        if not sel: return
        idx = self.borc_tree.index(sel[0])
        mevcut = self.data["borclar"][idx]
        def cb(yeni):
            self.data["borclar"][idx] = yeni
            save_data(self.data, self.veri_dosyasi)
            self._refresh_borc()
        BorcEkleDialog(self, cb, mevcut)

    def _borc_sil(self):
        sel = self.borc_tree.selection()
        if not sel: return
        if not messagebox.askyesno("Onay","Bu borcu silmek istiyor musunuz?", parent=self): return
        idx = self.borc_tree.index(sel[0])
        self.data["borclar"].pop(idx)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_borc()

    def _refresh_borc(self):
        for row in self.borc_tree.get_children():
            self.borc_tree.delete(row)

        top_borc = 0.0
        top_aylik = 0.0
        for b in self.data["borclar"]:
            toplam = b.get("toplam",0)
            kalan  = b.get("kalan",0)
            aylik  = b.get("aylik",0)
            pct    = int((1 - kalan/toplam)*100) if toplam > 0 else 0
            top_borc  += kalan
            top_aylik += aylik
            self.borc_tree.insert("", "end", values=(
                b.get("tur",""), b["aciklama"],
                fmt_para(toplam), fmt_para(kalan), fmt_para(aylik),
                f"%{b.get('faiz',0):.1f}", f"%{pct}"))

        self.borc_cards["toplam_borc"].update_value(fmt_para(top_borc))
        self.borc_cards["aylik_odeme"].update_value(fmt_para(top_aylik))

        ay_gelir = sum(g["tutar"] for g in self.data["gelirler"] if g["tarih"].startswith(bu_ay()))
        oran = (top_aylik / ay_gelir * 100) if ay_gelir > 0 else 0
        self.borc_cards["borc_gelir"].update_value(f"% {oran:.1f}")


    # ── YATIRIM ───────────────────────────────────────────────────────────────
    def _build_yatirim_tab(self):
        f = self.tabs["yatirim"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="◆  YATIRIM TAKİBİ",
                 font=("Consolas",14,"bold"), fg=ACCENT_BLUE, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "+ Yatırım Ekle", self._yatirim_ekle_dialog, ACCENT_BLUE).pack(side="right")

        ozet = tk.Frame(f, bg=BG_DARK)
        ozet.pack(fill="x", padx=20, pady=4)
        self.yatirim_cards = {}
        for i,(key,label,icon) in enumerate([
            ("maliyet","Toplam Maliyet","💵"),
            ("guncel","Güncel Değer","📈"),
            ("kar","Kâr / Zarar","💹"),
            ("getiri","Getiri Oranı","🎯"),
        ]):
            c = [ACCENT_BLUE,ACCENT_GREEN,ACCENT_TEAL,ACCENT_GOLD][i]
            card = MiniCard(ozet, label, "₺0,00", c, icon)
            card.pack(side="left", fill="x", expand=True, padx=4)
            self.yatirim_cards[key] = card

        # Pasta grafik kaldırıldı, sadece tablo
        main_f = tk.Frame(f, bg=BG_DARK)
        main_f.pack(fill="both", expand=True, padx=20, pady=4)

        table_card = CardFrame(main_f, "📋 Yatırım Listesi", ACCENT_BLUE)
        table_card.pack(fill="both", expand=True)

        tf = tk.Frame(table_card, bg=BG_CARD)
        tf.pack(fill="both", expand=True, padx=12, pady=8)

        cols = ("Tür","Açıklama","Maliyet","Güncel","Kâr/Zarar","Getiri %","Risk")
        self.yatirim_tree = ttk.Treeview(tf, columns=cols, show="headings", height=14)
        for c,w in zip(cols,[90,160,100,100,100,80,70]):
            self.yatirim_tree.heading(c, text=c)
            self.yatirim_tree.column(c, width=w)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.yatirim_tree.yview)
        self.yatirim_tree.configure(yscrollcommand=sb.set)
        self.yatirim_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        btn_f = tk.Frame(table_card, bg=BG_CARD)
        btn_f.pack(fill="x", padx=12, pady=(0,8))
        StyledButton(btn_f, "✏ Düzenle", self._yatirim_duzenle, ACCENT_BLUE, small=True).pack(side="left", padx=4)
        StyledButton(btn_f, "🗑 Sil", self._yatirim_sil, ACCENT_RED, small=True).pack(side="left")

    def _yatirim_ekle_dialog(self):
        YatirimEkleDialog(self, self._yatirim_kaydet)

    def _yatirim_kaydet(self, kayit):
        self.data["yatirimlar"].append(kayit)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_yatirim()

    def _yatirim_duzenle(self):
        sel = self.yatirim_tree.selection()
        if not sel: return
        idx = self.yatirim_tree.index(sel[0])
        mevcut = self.data["yatirimlar"][idx]
        def cb(yeni):
            self.data["yatirimlar"][idx] = yeni
            save_data(self.data, self.veri_dosyasi)
            self._refresh_yatirim()
        YatirimEkleDialog(self, cb, mevcut)

    def _yatirim_sil(self):
        sel = self.yatirim_tree.selection()
        if not sel: return
        if not messagebox.askyesno("Onay","Bu yatırımı silmek istiyor musunuz?", parent=self): return
        idx = self.yatirim_tree.index(sel[0])
        self.data["yatirimlar"].pop(idx)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_yatirim()

    def _refresh_yatirim(self):
        for row in self.yatirim_tree.get_children():
            self.yatirim_tree.delete(row)

        top_maliyet = top_guncel = 0.0
        for y in self.data["yatirimlar"]:
            m = y.get("maliyet",0)
            g = y.get("guncel",0)
            kar = g - m
            getiri = ((g-m)/m*100) if m > 0 else 0
            top_maliyet += m
            top_guncel  += g
            kar_str = fmt_para(kar)
            tag = "kar" if kar >= 0 else "zarar"
            self.yatirim_tree.insert("", "end", values=(
                y.get("tur",""), y["aciklama"],
                fmt_para(m), fmt_para(g), kar_str,
                f"%{getiri:.1f}", y.get("risk","—")), tags=(tag,))

        self.yatirim_tree.tag_configure("kar", foreground=ACCENT_GREEN)
        self.yatirim_tree.tag_configure("zarar", foreground=ACCENT_RED)

        self.yatirim_cards["maliyet"].update_value(fmt_para(top_maliyet))
        self.yatirim_cards["guncel"].update_value(fmt_para(top_guncel))

        kar = top_guncel - top_maliyet
        self.yatirim_cards["kar"].val_label.config(
            text=fmt_para(kar), fg=ACCENT_GREEN if kar >= 0 else ACCENT_RED)

        getiri = ((top_guncel-top_maliyet)/top_maliyet*100) if top_maliyet > 0 else 0
        self.yatirim_cards["getiri"].update_value(f"% {getiri:.1f}")

        # Pasta grafik çizimi kaldırıldı

    # ── HEDEF ─────────────────────────────────────────────────────────────────
    def _build_hedef_tab(self):
        f = self.tabs["hedef"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="◎  FİNANSAL HEDEFLER",
                 font=("Consolas",14,"bold"), fg=ACCENT_PURPLE, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "+ Hedef Ekle", self._hedef_ekle_dialog, ACCENT_PURPLE).pack(side="right")

        self.hedef_scroll_frame = tk.Frame(f, bg=BG_DARK)
        self.hedef_scroll_frame.pack(fill="both", expand=True, padx=20, pady=8)

        canvas = tk.Canvas(self.hedef_scroll_frame, bg=BG_DARK, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.hedef_scroll_frame, orient="vertical", command=canvas.yview)
        self.hedef_inner = tk.Frame(canvas, bg=BG_DARK)

        self.hedef_inner.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        canvas.create_window((0,0), window=self.hedef_inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _hedef_ekle_dialog(self):
        HedefEkleDialog(self, self._hedef_kaydet)

    def _hedef_kaydet(self, kayit):
        self.data["hedefler"].append(kayit)
        save_data(self.data, self.veri_dosyasi)
        self._refresh_hedef()

    def _refresh_hedef(self):
        for w in self.hedef_inner.winfo_children():
            w.destroy()

        if not self.data["hedefler"]:
            tk.Label(self.hedef_inner, text="Henüz hedef eklenmemiş. + Hedef Ekle butonunu kullanın.",
                     font=("Consolas",10), fg=TEXT_MUTED, bg=BG_DARK).pack(pady=40)
            return

        vade_colors = {"Kısa Vadeli":ACCENT_GREEN,"Orta Vadeli":ACCENT_GOLD,"Uzun Vadeli":ACCENT_PURPLE}

        for i, h in enumerate(self.data["hedefler"]):
            hedef   = h.get("hedef_tutar",0)
            mevcut  = h.get("mevcut_tutar",0)
            pct     = min(100, (mevcut/hedef*100)) if hedef > 0 else 0
            vade    = h.get("vade","Kısa Vadeli")
            color   = vade_colors.get(vade, ACCENT_TEAL)

            card = CardFrame(self.hedef_inner, "", color)
            card.pack(fill="x", pady=6)

            inner = tk.Frame(card, bg=BG_CARD)
            inner.pack(fill="x", padx=16, pady=10)

            top = tk.Frame(inner, bg=BG_CARD)
            top.pack(fill="x")
            tk.Label(top, text=f"🎯 {h['aciklama']}", font=("Consolas",11,"bold"),
                     fg=TEXT_PRIMARY, bg=BG_CARD).pack(side="left")
            tk.Label(top, text=vade, font=("Consolas",8), fg=color, bg=BG_CARD,
                     relief="flat", padx=6).pack(side="right")

            mid = tk.Frame(inner, bg=BG_CARD)
            mid.pack(fill="x", pady=(6,4))
            tk.Label(mid, text=f"Hedef: {fmt_para(hedef)}", font=("Consolas",9),
                     fg=TEXT_MUTED, bg=BG_CARD).pack(side="left")
            tk.Label(mid, text=f"Birikim: {fmt_para(mevcut)}", font=("Consolas",9),
                     fg=color, bg=BG_CARD).pack(side="left", padx=20)
            tk.Label(mid, text=f"Kalan: {fmt_para(hedef-mevcut)}", font=("Consolas",9),
                     fg=TEXT_MUTED, bg=BG_CARD).pack(side="left")
            if h.get("bitis"):
                tk.Label(mid, text=f"📅 {h['bitis']}", font=("Consolas",9),
                         fg=TEXT_DIM, bg=BG_CARD).pack(side="right")

            pb = ProgressBar(inner, mevcut, max(hedef,1), color=color, height=12)
            pb.pack(fill="x")
            pb.draw(mevcut)

            btn_row = tk.Frame(inner, bg=BG_CARD)
            btn_row.pack(fill="x", pady=(6,0))
            def guncelle(idx=i):
                yeni = simpledialog.askfloat("Birikim Güncelle",
                    f"'{self.data['hedefler'][idx]['aciklama']}' için\nGüncel birikim tutarı (₺):",
                    parent=self, minvalue=0)
                if yeni is not None:
                    self.data["hedefler"][idx]["mevcut_tutar"] = yeni
                    save_data(self.data, self.veri_dosyasi)
                    self._refresh_hedef()
            def sil(idx=i):
                if messagebox.askyesno("Onay","Bu hedefi silmek istiyor musunuz?", parent=self):
                    self.data["hedefler"].pop(idx)
                    save_data(self.data, self.veri_dosyasi)
                    self._refresh_hedef()

            StyledButton(btn_row, "↺ Güncelle", guncelle, color, small=True).pack(side="left", padx=(0,4))
            StyledButton(btn_row, "🗑 Sil", sil, ACCENT_RED, small=True).pack(side="left")

    # ── ANALİZ ────────────────────────────────────────────────────────────────
    def _build_analiz_tab(self):
        f = self.tabs["analiz"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="≋  FİNANSAL ANALİZ & RAPORLAMA",
                 font=("Consolas",14,"bold"), fg=ACCENT_TEAL, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "🔄 Yenile", self._refresh_analiz, ACCENT_TEAL).pack(side="right")

        self.analiz_canvas = tk.Canvas(f, bg=BG_DARK, highlightthickness=0)
        analiz_sb = ttk.Scrollbar(f, orient="vertical", command=self.analiz_canvas.yview)
        self.analiz_inner = tk.Frame(self.analiz_canvas, bg=BG_DARK)
        self.analiz_inner.bind("<Configure>",
            lambda e: self.analiz_canvas.configure(scrollregion=self.analiz_canvas.bbox("all")))
        self.analiz_canvas.create_window((0,0), window=self.analiz_inner, anchor="nw")
        self.analiz_canvas.configure(yscrollcommand=analiz_sb.set)
        self.analiz_canvas.pack(side="left", fill="both", expand=True, padx=(20,0), pady=4)
        analiz_sb.pack(side="right", fill="y", pady=4, padx=(0,4))

    def _refresh_analiz(self):
        for w in self.analiz_inner.winfo_children():
            w.destroy()

        # aylık özet
        ay = bu_ay()
        ay_gelir  = sum(g["tutar"] for g in ay_filtrele(self.data["gelirler"], ay))
        ay_gider  = sum(g["tutar"] for g in ay_filtrele(self.data["giderler"], ay))
        ay_tas    = sum(t["tutar"] for t in ay_filtrele(self.data["tasarruflar"], ay))
        top_borc  = sum(b.get("kalan",0) for b in self.data["borclar"])
        top_yat   = sum(y.get("guncel",0) for y in self.data["yatirimlar"])
        top_maly  = sum(y.get("maliyet",0) for y in self.data["yatirimlar"])
        yat_kar   = top_yat - top_maly
        net_nakit = ay_gelir - ay_gider
        tasarruf_orani = (ay_tas / ay_gelir * 100) if ay_gelir > 0 else 0
        borc_orani = (sum(b.get("aylik",0) for b in self.data["borclar"]) / ay_gelir * 100) if ay_gelir > 0 else 0

        # KPI özet
        kpi_card = CardFrame(self.analiz_inner, "📊 Bu Ayın Finansal Göstergeleri", ACCENT_TEAL)
        kpi_card.pack(fill="x", padx=0, pady=(0,8))
        kpi_grid = tk.Frame(kpi_card, bg=BG_CARD)
        kpi_grid.pack(fill="x", padx=16, pady=8)

        kpis = [
            ("Aylık Gelir", fmt_para(ay_gelir), ACCENT_GREEN),
            ("Aylık Gider", fmt_para(ay_gider), ACCENT_RED),
            ("Net Nakit", fmt_para(net_nakit), ACCENT_GREEN if net_nakit>=0 else ACCENT_RED),
            ("Tasarruf Oranı", f"%{tasarruf_orani:.1f}", ACCENT_GOLD),
            ("Borç/Gelir Oranı", f"%{borc_orani:.1f}", ACCENT_GOLD if borc_orani<40 else ACCENT_RED),
            ("Yatırım Kâr/Zarar", fmt_para(yat_kar), ACCENT_GREEN if yat_kar>=0 else ACCENT_RED),
            ("Toplam Borç", fmt_para(top_borc), ACCENT_GOLD),
            ("Portföy Değeri", fmt_para(top_yat), ACCENT_BLUE),
        ]
        for i,(label,val,c) in enumerate(kpis):
            col = i % 4
            row = i // 4
            cell = tk.Frame(kpi_grid, bg=BG_CARD2, relief="flat",
                            highlightbackground=BORDER, highlightthickness=1)
            cell.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")
            kpi_grid.columnconfigure(col, weight=1)
            tk.Label(cell, text=label, font=("Consolas",8), fg=TEXT_MUTED, bg=BG_CARD2).pack(pady=(8,2))
            tk.Label(cell, text=val, font=("Consolas",12,"bold"), fg=c, bg=BG_CARD2).pack(pady=(0,8))

        # Gelir-gider rapor metni
        rapor_card = CardFrame(self.analiz_inner, "📝 Aylık Finansal Rapor Özeti", ACCENT_PURPLE)
        rapor_card.pack(fill="x", padx=0, pady=(0,8))
        txt = tk.Text(rapor_card, bg=BG_DARK, fg=TEXT_PRIMARY, font=("Consolas",9),
                      relief="flat", height=12, padx=12, pady=12, wrap="word",
                      state="normal", cursor="arrow")
        txt.pack(fill="x", padx=16, pady=8)

        lines = [
            f"{'─'*60}",
            f"  FİNANSAL DURUM RAPORU — {datetime.now().strftime('%B %Y').upper()}",
            f"{'─'*60}",
            f"",
            f"  GELİR & GİDER",
            f"  ▸ Toplam Gelir (Bu Ay)  : {fmt_para(ay_gelir)}",
            f"  ▸ Toplam Gider (Bu Ay)  : {fmt_para(ay_gider)}",
            f"  ▸ Net Nakit Akışı       : {fmt_para(net_nakit)}",
            f"",
            f"  TASARRUF",
            f"  ▸ Bu Ay Tasarruf        : {fmt_para(ay_tas)}",
            f"  ▸ Tasarruf Oranı        : %{tasarruf_orani:.1f}",
            f"",
            f"  BORÇ",
            f"  ▸ Toplam Kalan Borç     : {fmt_para(top_borc)}",
            f"  ▸ Borç/Gelir Oranı      : %{borc_orani:.1f}",
            f"",
            f"  YATIRIM",
            f"  ▸ Portföy Değeri        : {fmt_para(top_yat)}",
            f"  ▸ Toplam Kâr/Zarar      : {fmt_para(yat_kar)}",
            f"{'─'*60}",
        ]
        for line in lines:
            color = ACCENT_GREEN if "Gelir" in line else (
                    ACCENT_RED if "Gider" in line else (
                    ACCENT_TEAL if "─" in line or "RAPOR" in line else TEXT_PRIMARY))
            txt.insert(" end" , line + "\n", ())
        txt.config(state="disabled")

    # ── ÖNERİ ─────────────────────────────────────────────────────────────────
    def _build_oneri_tab(self):
        f = self.tabs["oneri"]

        hdr = tk.Frame(f, bg=BG_DARK)
        hdr.pack(fill="x", padx=20, pady=(16,8))
        tk.Label(hdr, text="✦  FİNANSAL ÖNERİLER",
                 font=("Consolas",14,"bold"), fg=ACCENT_PURPLE, bg=BG_DARK).pack(side="left")
        StyledButton(hdr, "🔄 Analiz Et", self._refresh_oneri, ACCENT_PURPLE).pack(side="right")

        self.oneri_canvas = tk.Canvas(f, bg=BG_DARK, highlightthickness=0)
        oneri_sb = ttk.Scrollbar(f, orient="vertical", command=self.oneri_canvas.yview)
        self.oneri_inner = tk.Frame(self.oneri_canvas, bg=BG_DARK)
        self.oneri_inner.bind("<Configure>",
            lambda e: self.oneri_canvas.configure(scrollregion=self.oneri_canvas.bbox("all")))
        self.oneri_canvas.create_window((0,0), window=self.oneri_inner, anchor="nw")
        self.oneri_canvas.configure(yscrollcommand=oneri_sb.set)
        self.oneri_canvas.pack(side="left", fill="both", expand=True, padx=(20,0), pady=4)
        oneri_sb.pack(side="right", fill="y", pady=4, padx=(0,4))

    def _refresh_oneri(self):
        for w in self.oneri_inner.winfo_children():
            w.destroy()

        ay = bu_ay()
        ay_gelir  = sum(g["tutar"] for g in ay_filtrele(self.data["gelirler"], ay))
        ay_gider  = sum(g["tutar"] for g in ay_filtrele(self.data["giderler"], ay))
        ay_tas    = sum(t["tutar"] for t in ay_filtrele(self.data["tasarruflar"], ay))
        top_borc  = sum(b.get("kalan",0) for b in self.data["borclar"])
        borc_aylik= sum(b.get("aylik",0) for b in self.data["borclar"])
        net_nakit = ay_gelir - ay_gider
        tasarruf_orani = (ay_tas / ay_gelir * 100) if ay_gelir > 0 else 0
        borc_gelir_oran= (borc_aylik / ay_gelir * 100) if ay_gelir > 0 else 0

        # Kategorik gider top
        kat_gider = {}
        for g in ay_filtrele(self.data["giderler"], ay):
            k = g.get("kategori","Diğer")
            kat_gider[k] = kat_gider.get(k,0) + g["tutar"]

        oneriler = []

        # Harcama kontrol
        harcama = []
        if ay_gider > ay_gelir * 0.9:
            harcama.append("⚠ Giderleriniz gelirinizin %90'ından fazla! Harcamalarınızı gözden geçirin.")
        if kat_gider.get("Sosyal/Kişisel",0) > ay_gelir * 0.2:
            harcama.append("💡 Sosyal/kişisel harcamalarınız yüksek. Bu kalemi %10-15 ile sınırlandırmayı deneyin.")
        if kat_gider.get("Değişken Gider",0) > ay_gelir * 0.3:
            harcama.append("📋 Değişken giderleriniz fazla. Haftalık bütçe takibi uygulamanızı öneririz.")
        if not harcama:
            harcama.append("✓ Harcama kalipleriniz makul görünüyor. Bütçe limitlerini düzenli kontrol edin.")

        # Tasarruf
        tasarruf = []
        if tasarruf_orani < 10:
            tasarruf.append(f"⚠ Tasarruf oranınız %{tasarruf_orani:.1f} — Hedef en az %10-20 olmalıdır.")
        if tasarruf_orani < 20:
            tasarruf.append("💡 Önce kendinize ödeyin: Maaş geldiğinde otomatik olarak %15-20 tasarrufa ayırın.")
        if net_nakit > 0 and tasarruf_orani < 15:
            tasarruf.append(f"💰 Aylık {fmt_para(net_nakit * 0.5)} tutarında acil durum fonu oluşturabilirsiniz.")
        tasarruf.append("🏦 6 aylık giderinizi kapsayan bir acil durum fonu hedefleyin.")
        if tasarruf_orani >= 20:
            tasarruf.append(f"✓ Harika! %{tasarruf_orani:.1f} tasarruf oranı çok iyi. Yatırıma yönlendirebilirsiniz.")

        # Borç yönetimi
        borc = []
        if borc_gelir_oran > 40:
            borc.append(f"🚨 Borç/Gelir oranınız %{borc_gelir_oran:.1f} — Risk sınırının üstünde! Yeni borçtan kaçının.")
        if borc_gelir_oran > 20:
            borc.append("💡 Çığ kar topu (avalanche) yöntemi: Faizi en yüksek borcu önce ödeyin.")
        if self.data["borclar"]:
            borc.append("📅 Borç ödemelerinizi otomatik talimatla yönetin, gecikme faizinden kaçının.")
        if not self.data["borclar"]:
            borc.append("✓ Tescilli bir borç bulunmuyor. Mali esnekliğinizi artırmak için tasarruf edin.")

        # Finansal planlama
        planlama = []
        if not self.data["hedefler"]:
            planlama.append("🎯 Finansal hedef eklemediniz. Hedefler motivasyonunuzu artırır.")
        if not self.data["yatirimlar"]:
            planlama.append("📈 Yatırım portföyünüz yok. Düşük riskli araçlarla (tahvil, altın) başlayabilirsiniz.")
        planlama.append("🔄 50/30/20 kuralı: Gelirin %50 ihtiyaç, %30 istek, %20 tasarruf/yatırım.")
        planlama.append("📊 3 ayda bir bu raporu inceleyin ve bütçenizi güncelleyin.")
        if ay_gelir > 0:
            planlama.append(f"💼 Emeklilik için aylık {fmt_para(ay_gelir * 0.05)} BES katkısı değerlendirin.")

        self._oneri_grup("🛒 Harcama Kontrol Önerileri", harcama, ACCENT_RED)
        self._oneri_grup("💰 Tasarruf Artırma Önerileri", tasarruf, ACCENT_GOLD)
        self._oneri_grup("🏦 Borç Yönetimi Önerileri", borc, ACCENT_BLUE)
        self._oneri_grup("📋 Finansal Planlama Önerileri", planlama, ACCENT_PURPLE)

    def _oneri_grup(self, baslik, maddeler, renk):
        card = CardFrame(self.oneri_inner, baslik, renk)
        card.pack(fill="x", padx=0, pady=(0,8))
        for m in maddeler:
            row = tk.Frame(card, bg=BG_CARD)
            row.pack(fill="x", padx=16, pady=3)
            tk.Frame(row, bg=renk, width=3, height=18).pack(side="left")
            tk.Label(row, text=m, font=("Consolas",9), fg=TEXT_PRIMARY,
                     bg=BG_CARD, wraplength=800, justify="left").pack(side="left", padx=8)

# ─── GİRİŞ EKRANI ─────────────────────────────────────────────────────────────
class LoginApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💎 Finansal Yönetici — Giriş")
        self.configure(bg=BG_DARK)
        self.geometry("520x560")
        self.resizable(False, True)
        self.minsize(520, 480)
        self.maxsize(520, 900)
        self._center()
        self.kullanicilar = kullanici_yukle()
        self.aktif_mod = tk.StringVar(value="giris")  # "giris" veya "kayit"
        self._build()

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 520) // 2
        y  = (sh - 620) // 2
        self.geometry(f"520x560+{x}+{y}")

    def _build(self):
        # Üst dekoratif alan
        top = tk.Canvas(self, bg=BG_DARK, height=120, highlightthickness=0)
        top.pack(fill="x")
        self._draw_deco(top)

        # Logo & başlık
        logo_f = tk.Frame(self, bg=BG_DARK)
        logo_f.pack(pady=(0, 2))
        tk.Label(logo_f, text="◈", font=("Consolas", 24), fg=ACCENT_TEAL,
                 bg=BG_DARK).pack()
        tk.Label(logo_f, text="FİNANSAL YÖNETİCİ",
                 font=("Consolas", 13, "bold"), fg=TEXT_PRIMARY, bg=BG_DARK).pack()
        tk.Label(logo_f, text="Kişisel Finans Takip Sistemi",
                 font=("Consolas", 8), fg=TEXT_MUTED, bg=BG_DARK).pack(pady=(1,0))

        # Tab seçici (Giriş / Kayıt Ol)
        tab_f = tk.Frame(self, bg=BG_CARD2,
                         highlightbackground=BORDER, highlightthickness=1)
        tab_f.pack(padx=60, pady=6, fill="x")
        self.giris_btn = tk.Button(
            tab_f, text="Giriş Yap",
            font=("Consolas", 10, "bold"), relief="flat", cursor="hand2",
            command=lambda: self._mod_degistir("giris"))
        self.kayit_btn = tk.Button(
            tab_f, text="Kayıt Ol",
            font=("Consolas", 10, "bold"), relief="flat", cursor="hand2",
            command=lambda: self._mod_degistir("kayit"))
        self.giris_btn.pack(side="left", fill="x", expand=True, ipady=8)
        self.kayit_btn.pack(side="left", fill="x", expand=True, ipady=8)

        # ── Giriş formu ──────────────────────────────────────────────────
        self.giris_kart = CardFrame(self, "", ACCENT_TEAL)
        self.giris_kart.pack(padx=60, fill="x")
        gi = tk.Frame(self.giris_kart, bg=BG_CARD)
        gi.pack(fill="x", padx=24, pady=16)

        tk.Label(gi, text="Kullanıcı Adı", font=("Consolas",9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
        self.g_kullanici = StyledEntry(gi, "kullanici_adi")
        self.g_kullanici.pack(fill="x", ipady=7, pady=(3,0))

        tk.Label(gi, text="Şifre", font=("Consolas",9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(10,0))
        sifre_f = tk.Frame(gi, bg=BG_CARD)
        sifre_f.pack(fill="x", pady=(3,0))
        self.g_sifre = tk.Entry(sifre_f, font=("Consolas",10), fg=TEXT_PRIMARY,
                                 bg=BG_DARK, relief="flat", show="●",
                                 insertbackground=ACCENT_TEAL,
                                 highlightbackground=BORDER, highlightthickness=1,
                                 highlightcolor=ACCENT_TEAL)
        self.g_sifre.pack(side="left", fill="x", expand=True, ipady=7)
        self.g_goster_var = tk.BooleanVar(value=False)
        tk.Checkbutton(sifre_f, text="👁", variable=self.g_goster_var,
                       font=("Consolas",11), fg=TEXT_MUTED, bg=BG_CARD,
                       selectcolor=BG_DARK, activebackground=BG_CARD,
                       relief="flat", cursor="hand2",
                       command=lambda: self.g_sifre.config(
                           show="" if self.g_goster_var.get() else "●")
                       ).pack(side="left", padx=(6,0))

        self.g_hata = tk.Label(gi, text="", font=("Consolas",8),
                                fg=ACCENT_RED, bg=BG_CARD)
        self.g_hata.pack(pady=(6,0))
        StyledButton(gi, "→  Giriş Yap", self._giris_islem, ACCENT_TEAL).pack(
            fill="x", ipady=6, pady=(4,0))
        tk.Button(gi, text="Şifremi unuttum", font=("Consolas",8),
                  fg=TEXT_DIM, bg=BG_CARD, relief="flat", cursor="hand2",
                  activebackground=BG_CARD, activeforeground=ACCENT_TEAL,
                  command=self._sifre_sifirla).pack(pady=(6,0))

        # ── Kayıt formu ──────────────────────────────────────────────────
        self.kayit_kart = CardFrame(self, "", ACCENT_GREEN)
        # kayit_kart başta gizli
        ki = tk.Frame(self.kayit_kart, bg=BG_CARD)
        ki.pack(fill="x", padx=24, pady=16)

        tk.Label(ki, text="Ad Soyad", font=("Consolas",9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
        self.k_adsoyad = StyledEntry(ki, "Adınız ve soyadınız")
        self.k_adsoyad.pack(fill="x", ipady=7, pady=(3,0))

        tk.Label(ki, text="Kullanıcı Adı", font=("Consolas",9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,0))
        self.k_kullanici = StyledEntry(ki, "en az 3 karakter, sadece harf/rakam/_/-")
        self.k_kullanici.pack(fill="x", ipady=7, pady=(3,0))

        tk.Label(ki, text="Şifre", font=("Consolas",9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,0))
        self.k_sifre = tk.Entry(ki, font=("Consolas",10), fg=TEXT_PRIMARY,
                                 bg=BG_DARK, relief="flat", show="●",
                                 insertbackground=ACCENT_TEAL,
                                 highlightbackground=BORDER, highlightthickness=1,
                                 highlightcolor=ACCENT_TEAL)
        self.k_sifre.pack(fill="x", ipady=7, pady=(3,0))

        tk.Label(ki, text="Şifre Tekrar", font=("Consolas",9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(8,0))
        self.k_sifre2 = tk.Entry(ki, font=("Consolas",10), fg=TEXT_PRIMARY,
                                  bg=BG_DARK, relief="flat", show="●",
                                  insertbackground=ACCENT_TEAL,
                                  highlightbackground=BORDER, highlightthickness=1,
                                  highlightcolor=ACCENT_TEAL)
        self.k_sifre2.pack(fill="x", ipady=7, pady=(3,0))

        self.k_hata = tk.Label(ki, text="", font=("Consolas",8),
                                fg=ACCENT_RED, bg=BG_CARD)
        self.k_hata.pack(pady=(6,0))
        StyledButton(ki, "→  Kayıt Ol", self._kayit_islem, ACCENT_GREEN).pack(
            fill="x", ipady=6, pady=(4,0))

        # Alt bilgi
        alt = tk.Frame(self, bg=BG_DARK)
        alt.pack(pady=8)
        tk.Label(alt, text="Verileriniz yerel bilgisayarınızda şifreli olarak saklanır.",
                 font=("Consolas", 7), fg=TEXT_DIM, bg=BG_DARK).pack()

        self._mod_degistir("giris")
        self.bind("<Return>", lambda e: self._islem_yap())

    def _draw_deco(self, canvas):
        """Üst dekoratif geometrik arka plan."""
        canvas.update_idletasks()
        w, h = 520, 200

        # Gradient benzeri katmanlar
        for i in range(0, h, 4):
            alpha = int(255 * (1 - i/h) * 0.15)
            r  = int(0x0D + (0x16 - 0x0D) * i / h)
            g  = int(0x11 + (0x1B - 0x11) * i / h)
            b  = int(0x17 + (0x22 - 0x17) * i / h)
            clr = f"#{r:02x}{g:02x}{b:02x}"
            canvas.create_rectangle(0, i, w, i+4, fill=clr, outline="")

        # Dekoratif daireler
        for cx, cy, r, clr, opa in [
            (60,  40,  80, ACCENT_TEAL,   0.07),
            (440, 80,  60, ACCENT_BLUE,   0.06),
            (260, 160, 40, ACCENT_PURPLE, 0.08),
            (100, 150, 30, ACCENT_GOLD,   0.06),
            (400, 30,  45, ACCENT_GREEN,  0.05),
        ]:
            for dr in range(r, 0, -3):
                frac = dr / r
                rv = int(int(clr[1:3], 16) * opa * frac)
                gv = int(int(clr[3:5], 16) * opa * frac)
                bv = int(int(clr[5:7], 16) * opa * frac)
                # sadece outline çiz, dolu değil (canvas alfa yok)
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                               outline=clr, width=1,
                               dash=(4, 8))

        # İnce yatay çizgi
        canvas.create_line(0, h-1, w, h-1, fill=BORDER, width=1)

    def _mod_degistir(self, mod):
        self.aktif_mod.set(mod)
        if mod == "giris":
            self.giris_btn.config(bg=ACCENT_TEAL, fg=BG_DARK)
            self.kayit_btn.config(bg=BG_CARD2, fg=TEXT_MUTED)
            self.kayit_kart.pack_forget()
            self.giris_kart.pack(padx=60, fill="x")
            self.g_kullanici.focus_set()
            # Giriş modunda pencereyi küçük tut
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            x  = (sw - 520) // 2
            y  = (sh - 560) // 2
            self.geometry(f"520x560+{x}+{y}")
        else:
            self.kayit_btn.config(bg=ACCENT_GREEN, fg=BG_DARK)
            self.giris_btn.config(bg=BG_CARD2, fg=TEXT_MUTED)
            self.giris_kart.pack_forget()
            self.kayit_kart.pack(padx=60, fill="x")
            self.k_adsoyad.focus_set()
            # Kayıt modunda pencereyi büyüt
            sw = self.winfo_screenwidth()
            sh = self.winfo_screenheight()
            x  = (sw - 520) // 2
            y  = (sh - 760) // 2
            self.geometry(f"520x760+{x}+{y}")

    def _islem_yap(self):
        if self.aktif_mod.get() == "giris":
            self._giris_islem()
        else:
            self._kayit_islem()

    def _giris_islem(self):
        kullanici = self.g_kullanici.get_value().strip()
        sifre     = self.g_sifre.get()
        if not kullanici or not sifre:
            self._hata_goster(self.g_hata, "Kullanıcı adı ve şifre boş bırakılamaz.")
            return
        if kullanici not in self.kullanicilar:
            self._hata_goster(self.g_hata, "Kullanıcı bulunamadı.")
            return
        kayit = self.kullanicilar[kullanici]
        ozet, _ = hash_sifre(sifre, tuz=kayit["tuz"])
        if ozet != kayit["sifre_hash"]:
            self._hata_goster(self.g_hata, "Şifre hatalı!")
            return
        self._uygulamayi_ac(kullanici, kayit.get("adsoyad", kullanici))

    def _kayit_islem(self):
        adsoyad   = self.k_adsoyad.get_value().strip()
        kullanici = self.k_kullanici.get_value().strip()
        sifre     = self.k_sifre.get()
        sifre2    = self.k_sifre2.get()
        if not adsoyad:
            self._hata_goster(self.k_hata, "Ad Soyad boş bırakılamaz."); return
        if len(kullanici) < 3:
            self._hata_goster(self.k_hata, "Kullanıcı adı en az 3 karakter olmalı."); return
        if not all(c.isalnum() or c in "_-" for c in kullanici):
            self._hata_goster(self.k_hata, "Sadece harf, rakam, _ veya - kullanılabilir."); return
        if kullanici in self.kullanicilar:
            self._hata_goster(self.k_hata, "Bu kullanıcı adı zaten alınmış!"); return
        if len(sifre) < 6:
            self._hata_goster(self.k_hata, "Şifre en az 6 karakter olmalıdır."); return
        if sifre != sifre2:
            self._hata_goster(self.k_hata, "Şifreler eşleşmiyor!"); return
        ozet, tuz = hash_sifre(sifre)
        self.kullanicilar[kullanici] = {
            "adsoyad": adsoyad, "sifre_hash": ozet,
            "tuz": tuz, "kayit_tarihi": bugun()
        }
        kullanici_kaydet(self.kullanicilar)
        messagebox.showinfo("Kayıt Başarılı",
            f"Hesabınız oluşturuldu!\nHoş geldiniz, {adsoyad}.", parent=self)
        self._uygulamayi_ac(kullanici, adsoyad)

    def _sifre_sifirla(self):
        kullanici = self.g_kullanici.get_value().strip()
        if not kullanici:
            self._hata_goster(self.g_hata, "Önce kullanıcı adınızı girin."); return
        if kullanici not in self.kullanicilar:
            self._hata_goster(self.g_hata, "Böyle bir kullanıcı bulunamadı."); return
        yeni = simpledialog.askstring(
            "Şifre Sıfırla",
            f'"{kullanici}" için yeni şifrenizi girin (en az 6 karakter):',
            show="*", parent=self)
        if yeni is None:
            return
        if len(yeni) < 6:
            self._hata_goster(self.g_hata, "Şifre en az 6 karakter olmalıdır."); return
        ozet, tuz = hash_sifre(yeni)
        self.kullanicilar[kullanici]["sifre_hash"] = ozet
        self.kullanicilar[kullanici]["tuz"]        = tuz
        kullanici_kaydet(self.kullanicilar)
        messagebox.showinfo("Başarılı", "Şifreniz güncellendi.", parent=self)

    def _hata_goster(self, lbl, mesaj):
        lbl.config(text=f"⚠  {mesaj}")
        self.after(4000, lambda: lbl.config(text=""))

    def _uygulamayi_ac(self, kullanici_adi, adsoyad):
        self.withdraw()   # Login penceresini gizle
        veri_dosyasi = kullanici_veri_dosyasi(kullanici_adi)
        app = FinansalApp(kullanici_adi=kullanici_adi,
                          adsoyad=adsoyad,
                          veri_dosyasi=veri_dosyasi,
                          login_pencere=self)
        app.mainloop()


# ─── BAŞLAT ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    login = LoginApp()
    login.mainloop()
