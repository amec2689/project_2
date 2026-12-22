import tkinter as tk
from tkinter import ttk, font as tkfont, filedialog, messagebox, simpledialog
from datetime import datetime, date, timedelta
import calendar
import json
import math
import re
import ctypes
import threading

try:
    import speech_recognition as sr
except Exception:
    sr = None


def enable_high_dpi():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


THEMES = {
    "CYBER": {
        "label": "THEME: CYBER",
        "bg_main": "#040711",
        "bg_panel": "#091124",
        "bg_card": "#0c1730",
        "bg_elev": "#102040",
        "btn_num": "#101e3d",
        "btn_num_h": "#192d59",
        "btn_sci": "#0d1936",
        "btn_sci_h": "#172b59",
        "btn_op": "#112642",
        "btn_op_h": "#1a3963",
        "btn_eq": "#00f5d4",
        "btn_eq_h": "#66ffeb",
        "btn_eq_fg": "#03060f",
        "btn_clr": "#2b1024",
        "btn_clr_h": "#421737",
        "cyan": "#00f5d4",
        "cyan_dim": "#1d8a99",
        "violet": "#9b5de5",
        "amber": "#ffd166",
        "emerald": "#2ec4b6",
        "crimson": "#ff4d6d",
        "text": "#eef8ff",
        "dim": "#6d89ad",
        "border": "#1b335c",
        "active_bg": "#152b52",
        "plot_bg": "#03060f",
        "plot_grid": "#0d1e3b",
        "plot_axis": "#245c8a",
        "plot_glow": "#0b5d66",
    },
    "SOLAR": {
        "label": "THEME: SOLAR",
        "bg_main": "#0c0703",
        "bg_panel": "#170e07",
        "bg_card": "#21140a",
        "bg_elev": "#2c1b0e",
        "btn_num": "#26170b",
        "btn_num_h": "#3a2311",
        "btn_sci": "#1f130a",
        "btn_sci_h": "#331f10",
        "btn_op": "#2b1809",
        "btn_op_h": "#42250e",
        "btn_eq": "#ffb703",
        "btn_eq_h": "#ffd166",
        "btn_eq_fg": "#120902",
        "btn_clr": "#331014",
        "btn_clr_h": "#4d171d",
        "cyan": "#ffb703",
        "cyan_dim": "#b57c00",
        "violet": "#fb5607",
        "amber": "#ffe66d",
        "emerald": "#2ec4b6",
        "crimson": "#ff4d6d",
        "text": "#fff8ee",
        "dim": "#b39474",
        "border": "#472c16",
        "active_bg": "#382211",
        "plot_bg": "#090502",
        "plot_grid": "#241509",
        "plot_axis": "#6e4314",
        "plot_glow": "#5e3604",
    },
    "EMERALD": {
        "label": "THEME: EMERALD",
        "bg_main": "#030c09",
        "bg_panel": "#081a14",
        "bg_card": "#0c261d",
        "bg_elev": "#12362a",
        "btn_num": "#0e2b21",
        "btn_num_h": "#174233",
        "btn_sci": "#0b241b",
        "btn_sci_h": "#143b2e",
        "btn_op": "#0d3024",
        "btn_op_h": "#164a38",
        "btn_eq": "#00e676",
        "btn_eq_h": "#69f0ae",
        "btn_eq_fg": "#02100a",
        "btn_clr": "#2e1018",
        "btn_clr_h": "#471724",
        "cyan": "#00e676",
        "cyan_dim": "#148f57",
        "violet": "#b388ff",
        "amber": "#ffd166",
        "emerald": "#64ffda",
        "crimson": "#ff5252",
        "text": "#ecfff7",
        "dim": "#6fa390",
        "border": "#194736",
        "active_bg": "#154031",
        "plot_bg": "#020906",
        "plot_grid": "#0b291e",
        "plot_axis": "#1c6e4d",
        "plot_glow": "#09573b",
    },
}

THEME_ORDER = ["CYBER", "SOLAR", "EMERALD"]

TELEMETRY_FILTER_TABS = [
    "ALL",
    "SCIENTIFIC",
    "PROGRAMMER",
    "MATRIX",
    "EQUATION",
    "GRAPH",
    "EMI",
    "GST",
    "SIP",
    "CI",
    "INFLATION",
    "CC_PAYOFF",
    "CC_MIN",
    "STU_LOAN",
    "BUDGET",
    "DEBT_PAYOFF",
    "OVERTIME",
    "MARGIN",
    "CURRENCY",
    "UNIT",
    "MILEAGE",
    "PRESSURE",
    "BMI",
    "AGE",
    "TIMEDIFF",
    "DATEDIFF",
]


class OmniHudCalculator:
    def __init__(self, root):
        self.root = root
        self.theme_name = "CYBER"
        self.c = dict(THEMES[self.theme_name])
        self.root.title("OMNI HUD CALCULATOR // MULTI-THEME HD")
        self._apply_hd_scaling()
        self.root.geometry("1280x700")
        self.root.minsize(1100, 620)
        self.root.configure(bg=self.c["bg_main"])

        self.f_title = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.f_tab = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self.f_expr = tkfont.Font(family="Consolas", size=12)
        self.f_res = tkfont.Font(family="Consolas", size=24, weight="bold")
        self.f_btn = tkfont.Font(family="Consolas", size=12, weight="bold")
        self.f_lbl = tkfont.Font(family="Segoe UI", size=11)

        self.expression = ""
        self.last_ans = "0"
        self.angle_mode = "DEG"
        self.history = []
        self.telemetry_log = []
        self._visible_telemetry = []
        self.telemetry_filter_tab = "ALL"
        self.smart_history = []
        self._smart_live_after_id = None
        self._is_listening = False
        self.tabs = {}
        self.tab_buttons = {}
        self.active_tab = "MANUAL"

        self.tab_descriptions = [
            ("SCIENTIFIC", "01. SCI-CALC (SCIENTIFIC)", "Scientific calculator featuring sin, cos, tan, log, ln, square root, power, factorial, pi, e, ANS, DEG/RAD mode toggle, keyboard input, and a live Telemetry Log with Tab Filter, VIEW (Statement + Result), USE, and TXT/JSON export."),
            ("PROGRAMMER", "02. PROG (PROGRAMMER)", "Number-base converter for HEX (base 16), DEC (base 10), OCT (base 8), and BIN (base 2) with direct keyboard typing, real-time conversion, and 4-bit grouped binary display."),
            ("MATRIX", "03. MATRIX (MATRIX)", "Matrix processor supporting independent dimensions for Matrix A and Matrix B (1x1 up to 3x3/3x2/3x1/2x3) with A+B, A-B, A*B, B*A, determinant, transpose, and inverse."),
            ("EQUATION", "04. EQ SOLVER (EQUATION)", "Algebraic equation solver for quadratic equations (ax^2 + bx + c = 0, returning real, equal, or complex roots) and simultaneous 2-variable linear systems (x and y)."),
            ("GRAPH", "05. GRAPH (GRAPH)", "2D function graph plotter for primary f(x) and optional secondary g(x) curves, with configurable X range and AUTO or manual Y range on a live grid canvas."),
            ("EMI", "06. EMI (EMI)", "Loan EMI and amortization calculator computing monthly EMI, principal amount, total interest, and total payable amount from loan principal, interest rate, and tenure."),
            ("GST", "07. GST (GST)", "Goods & Services Tax calculator supporting Exclusive (add GST) and Inclusive (extract GST) modes with net amount, total GST, CGST/SGST split, and gross amount."),
            ("SIP", "08. LUMP+SIP (SIP)", "Lumpsum + SIP wealth calculator computing total invested amount, lumpsum value, SIP value, estimated gain, and maturity corpus with optional annual step-up."),
            ("CI", "09. CI (CI)", "Compound interest calculator computing compound interest, total maturity value, and effective annual rate across Yearly, Half-Yearly, Quarterly, and Monthly compounding."),
            ("INFLATION", "10. INFLATION (INFLATION)", "Inflation and purchasing power analyzer calculating future cost, future purchasing power of today's money, inflation-adjusted real return rate, and real corpus value."),
            ("CC_PAYOFF", "11. CC PAYOFF (CC_PAYOFF)", "Credit card payoff estimator calculating months and years required to clear a balance, total interest cost, and total payment based on balance, APR, and monthly payment."),
            ("CC_MIN", "12. CC MIN PAY (CC_MIN)", "Credit card minimum due calculator computing minimum payable amount (percentage or floor amount), first-month interest charge, and principal reduction impact."),
            ("STU_LOAN", "13. STU LOAN (STU_LOAN)", "Student loan calculator factoring in loan amount, APR, repayment tenure, and moratorium/grace period interest to compute monthly EMI, grace interest, and total payable."),
            ("BUDGET", "14. BUDGET (BUDGET)", "Monthly budget planner allocating net income into Needs %, Wants %, and remaining Savings %, while comparing against actual expenses to show monthly surplus or deficit."),
            ("DEBT_PAYOFF", "15. DEBT PAYOFF (DEBT_PAYOFF)", "Multi-debt payoff simulator comparing Avalanche (highest APR first) and Snowball (lowest balance first) strategies for multiple debts formatted as Name:Balance:APR."),
            ("OVERTIME", "16. OVERTIME (OVERTIME)", "Overtime and gross pay calculator computing regular pay, overtime pay at a custom multiplier (such as 1.5x), and total gross pay from hourly rate and worked hours."),
            ("MARGIN", "17. MARGIN (MARGIN)", "Profit margin and markup calculator computing gross profit, profit margin %, and markup % from cost and selling price, plus required selling price for a target margin."),
            ("CURRENCY", "18. CURRENCY (CURRENCY)", "Currency converter supporting INR, USD, EUR, GBP, AED, JPY, CAD, and AUD with instant conversion between selected source and target currencies."),
            ("UNIT", "19. UNIT (UNIT)", "Multi-domain unit converter for Length, Mass, Speed, Data (Bytes to TB), and Temperature (Celsius, Fahrenheit, Kelvin)."),
            ("MILEAGE", "20. MILEAGE (MILEAGE)", "Vehicle mileage and fuel cost calculator computing km/L efficiency, L/100km consumption, total trip fuel cost, and running cost per kilometer."),
            ("PRESSURE", "21. PRESSURE (PRESSURE)", "Pressure unit converter (Pa, kPa, Bar, PSI, atm, mmHg) paired with a hydrostatic fluid pressure calculator (P = rho * g * h) using fluid density and depth."),
            ("BMI", "22. BMI (BMI)", "Body Mass Index calculator computing BMI score, health category (Underweight, Normal, Overweight, Obese), and healthy weight range from weight and height."),
            ("AGE", "23. AGE (AGE)", "Age calculator determining exact age in years, months, and days, total weeks and days elapsed, and days remaining until the next birthday."),
            ("TIMEDIFF", "24. TIME DIFF (TIMEDIFF)", "Time difference calculator computing duration (HH:MM:SS), decimal hours, total minutes, and total seconds between start and end times (including overnight wrap)."),
            ("DATEDIFF", "25. DATE DIFF (DATEDIFF)", "Date difference calculator computing calendar span (years, months, days), total days, weeks and remaining days, and total hours between two dates."),
            ("SMART_SOLVE", "26. SMART ASK (SMART_SOLVE)", "Natural language statement and question solver with live typing, MIC voice input (EN-IN / HI-IN / EN-US), history log, and TXT/JSON export across math, finance, units, and dates."),
        ]

        self.fx_rates = {
            "INR (₹)": 84.50,
            "USD ($)": 1.00,
            "EUR (€)": 0.92,
            "GBP (£)": 0.79,
            "AED (د.إ)": 3.67,
            "JPY (¥)": 151.20,
            "CAD (C$)": 1.39,
            "AUD (A$)": 1.54,
        }

        self.unit_data = {
            "Length": {
                "Meter (m)": 1.0,
                "Kilometer (km)": 1000.0,
                "Centimeter (cm)": 0.01,
                "Mile (mi)": 1609.344,
                "Foot (ft)": 0.3048,
                "Inch (in)": 0.0254,
            },
            "Mass": {
                "Kilogram (kg)": 1.0,
                "Gram (g)": 0.001,
                "Milligram (mg)": 1e-6,
                "Pound (lb)": 0.453592,
                "Ounce (oz)": 0.0283495,
                "Tonne (t)": 1000.0,
            },
            "Speed": {
                "m/s": 1.0,
                "km/h": 1 / 3.6,
                "mph": 0.44704,
                "Knots": 0.514444,
            },
            "Data": {
                "Byte (B)": 1.0,
                "KB": 1024.0,
                "MB": 1024.0 ** 2,
                "GB": 1024.0 ** 3,
                "TB": 1024.0 ** 4,
            },
            "Temperature": {
                "Celsius (°C)": "C",
                "Fahrenheit (°F)": "F",
                "Kelvin (K)": "K",
            },
        }

        self.p_factors = {
            "Pascal (Pa)": 1.0,
            "Kilopascal (kPa)": 1000.0,
            "Bar": 100000.0,
            "PSI (lbf/in²)": 6894.757,
            "Atmosphere (atm)": 101325.0,
            "mmHg (Torr)": 133.322,
        }

        self._setup_styles()
        self._build_header()
        self._build_container()
        self._init_all_modules()
        self._refresh_telemetry_listbox()
        self.switch_tab("MANUAL")
        self._bind_keys()

    def _apply_hd_scaling(self):
        try:
            dpi = self.root.winfo_fpixels("1i")
            scale = max(1.0, min(2.0, dpi / 96.0))
            self.root.tk.call("tk", "scaling", scale)
        except Exception:
            pass

    def toggle_theme(self):
        idx = THEME_ORDER.index(self.theme_name) if self.theme_name in THEME_ORDER else 0
        self.theme_name = THEME_ORDER[(idx + 1) % len(THEME_ORDER)]
        self.c = dict(THEMES[self.theme_name])
        current_tab = self.active_tab

        for w in self.root.winfo_children():
            w.destroy()

        self.tabs.clear()
        self.tab_buttons.clear()
        self.root.configure(bg=self.c["bg_main"])
        self._setup_styles()
        self._build_header()
        self._build_container()
        self._init_all_modules()
        self._refresh_telemetry_listbox()
        self.switch_tab(current_tab)
        self._bind_keys()
        if current_tab == "GRAPH" and hasattr(self, "canvas"):
            self.root.after(40, self._plot_graph)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Nexus.TCombobox",
            fieldbackground="#ffffff",
            background=self.c["btn_op"],
            foreground="#000000",
            selectbackground="#d9ecff",
            selectforeground="#000000",
            arrowcolor="#000000",
            bordercolor=self.c["border"],
            lightcolor=self.c["border"],
            darkcolor=self.c["border"],
            font=self.f_lbl,
            padding=2,
        )
        style.map(
            "Nexus.TCombobox",
            fieldbackground=[("readonly", "#ffffff"), ("!disabled", "#ffffff")],
            foreground=[("readonly", "#000000"), ("!disabled", "#000000")],
            selectbackground=[("readonly", "#d9ecff")],
            selectforeground=[("readonly", "#000000")],
        )
        self.root.option_add("*TCombobox*Listbox.background", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.foreground", "#000000")
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#0078d7")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.font", self.f_lbl)

    def _build_header(self):
        tk.Frame(self.root, bg=self.c["cyan"], height=2).pack(fill=tk.X)

        top = tk.Frame(
            self.root, bg=self.c["bg_panel"], height=64,
            highlightbackground=self.c["border"], highlightthickness=1
        )
        top.pack(fill=tk.X, padx=8, pady=(5, 3))
        top.pack_propagate(False)

        brand_box = tk.Frame(
            top, bg=self.c["bg_elev"], padx=8, pady=4,
            highlightbackground=self.c["cyan"], highlightthickness=1
        )
        brand_box.pack(side=tk.LEFT, padx=(8, 6), pady=8)

        tk.Label(
            brand_box, text="✦ OMNI PRISM",
            bg=self.c["bg_elev"], fg=self.c["cyan"], font=self.f_title
        ).pack()

        self.theme_btn = tk.Button(
            top, text=self.c["label"], command=self.toggle_theme,
            bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
            bd=0, padx=7, pady=4, cursor="hand2",
            activebackground=self.c["btn_op_h"], activeforeground=self.c["text"],
            highlightbackground=self.c["amber"], highlightthickness=1
        )
        self.theme_btn.pack(side=tk.LEFT, padx=(0, 8), pady=12)

        nav_frame = tk.Frame(top, bg=self.c["bg_panel"])
        nav_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=3, padx=(0, 6))

        modules = [
            ("MANUAL", "MANUAL"),
            ("SCIENTIFIC", "SCI-CALC"),
            ("PROGRAMMER", "PROG"),
            ("MATRIX", "MATRIX"),
            ("EQUATION", "EQ SOLVER"),
            ("GRAPH", "GRAPH"),
            ("EMI", "EMI"),
            ("GST", "GST"),
            ("SIP", "LUMP+SIP"),
            ("CI", "CI"),
            ("INFLATION", "INFLATION"),
            ("CC_PAYOFF", "CC PAYOFF"),
            ("CC_MIN", "CC MIN PAY"),
            ("STU_LOAN", "STU LOAN"),
            ("BUDGET", "BUDGET"),
            ("DEBT_PAYOFF", "DEBT PAYOFF"),
            ("OVERTIME", "OVERTIME"),
            ("MARGIN", "MARGIN"),
            ("CURRENCY", "CURRENCY"),
            ("UNIT", "UNIT"),
            ("MILEAGE", "MILEAGE"),
            ("PRESSURE", "PRESSURE"),
            ("BMI", "BMI"),
            ("AGE", "AGE"),
            ("TIMEDIFF", "TIME DIFF"),
            ("DATEDIFF", "DATE DIFF"),
            ("SMART_SOLVE", "SMART ASK"),
        ]

        cols_per_row = 14
        for idx, (key, label) in enumerate(modules):
            r_idx = idx // cols_per_row
            c_idx = idx % cols_per_row
            is_manual = (key == "MANUAL")
            is_smart = (key == "SMART_SOLVE")
            idle_fg = self.c["amber"] if is_manual else (self.c["violet"] if is_smart else self.c["dim"])
            btn = tk.Button(
                nav_frame, text=label, font=self.f_tab, bd=0, padx=3, pady=2,
                bg=self.c["bg_card"],
                fg=idle_fg,
                cursor="hand2",
                activebackground=self.c["active_bg"], activeforeground=self.c["cyan"],
                command=lambda k=key: self.switch_tab(k)
            )
            btn.grid(row=r_idx, column=c_idx, padx=1, pady=1, sticky="ew")
            self.tab_buttons[key] = btn

        for c_i in range(cols_per_row):
            nav_frame.columnconfigure(c_i, weight=1)

    def _build_container(self):
        self.container = tk.Frame(self.root, bg=self.c["bg_main"])
        self.container.pack(fill=tk.BOTH, expand=True, padx=8, pady=(2, 8))

    def switch_tab(self, name):
        for frame in self.tabs.values():
            frame.pack_forget()
        for k, btn in self.tab_buttons.items():
            if k == name:
                btn.config(bg=self.c["active_bg"], fg=self.c["cyan"])
            else:
                if k == "MANUAL":
                    default_fg = self.c["amber"]
                elif k == "SMART_SOLVE":
                    default_fg = self.c["violet"]
                else:
                    default_fg = self.c["dim"]
                btn.config(bg=self.c["bg_card"], fg=default_fg)
        self.tabs[name].pack(fill=tk.BOTH, expand=True)
        self.active_tab = name
        if name == "SCIENTIFIC" and hasattr(self, "hist_box"):
            self._refresh_telemetry_listbox()
        elif name == "PROGRAMMER" and hasattr(self, "prog_input_ent"):
            self.prog_input_ent.focus_set()
        elif name == "SMART_SOLVE" and hasattr(self, "smart_query_ent"):
            self.smart_query_ent.focus_set()
        elif name == "MANUAL" and hasattr(self, "manual_search_ent"):
            self.manual_search_ent.focus_set()

    def _make_entry(self, parent, width=12, default=""):
        e = tk.Entry(
            parent, width=width, bg=self.c["bg_main"], fg=self.c["text"],
            insertbackground=self.c["cyan"], font=self.f_lbl, bd=0,
            highlightbackground=self.c["border"], highlightthickness=1, justify="center"
        )
        if default:
            e.insert(0, default)
        return e

    def _make_action_btn(self, parent, text, cmd, color="cyan"):
        fg_map = {
            "cyan": self.c["cyan"],
            "amber": self.c["amber"],
            "emerald": self.c["emerald"],
            "violet": self.c["violet"],
        }
        fg_col = fg_map.get(color, self.c["cyan"])
        btn = tk.Button(
            parent, text=text, command=cmd, bg=self.c["bg_elev"],
            fg=fg_col, font=self.f_title,
            bd=0, padx=12, pady=5, cursor="hand2",
            activebackground=self.c["btn_op_h"], activeforeground=self.c["text"],
            highlightbackground=fg_col, highlightthickness=1
        )
        btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.c["btn_op_h"]))
        btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.c["bg_elev"]))
        return btn

    def _set_entry_val(self, entry, val):
        entry.delete(0, tk.END)
        entry.insert(0, str(val))

    # =========================================================================
    # CROSS-TAB TELEMETRY LOG ENGINE (FILTER + VIEW STATEMENT/RESULT + USE + EXPORT)
    # =========================================================================
    def _log_telemetry(self, tab_key, summary, detail, payload=None, statement=None, result=None):
        if tab_key == "SMART_SOLVE":
            return

        stmt_text = (statement or summary).strip()
        res_text = (result or detail).strip()
        now_dt = datetime.now()

        entry = {
            "timestamp": now_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "time": now_dt.strftime("%H:%M:%S"),
            "tab": tab_key,
            "summary": summary.strip(),
            "statement": stmt_text,
            "result": res_text,
            "detail": detail.strip(),
            "payload": payload or {},
        }
        if (
            self.telemetry_log
            and self.telemetry_log[0]["tab"] == tab_key
            and self.telemetry_log[0]["summary"] == entry["summary"]
        ):
            self.telemetry_log[0].update(entry)
        else:
            self.telemetry_log.insert(0, entry)
            if len(self.telemetry_log) > 200:
                self.telemetry_log.pop()

        if tab_key == "SCIENTIFIC" and hasattr(self, "history"):
            ans_val = payload.get("ans") if isinstance(payload, dict) and "ans" in payload else summary
            self.history.insert(0, str(ans_val))

        self._refresh_telemetry_listbox()

    def _on_telemetry_filter_change(self, event=None):
        if hasattr(self, "telemetry_filter_var"):
            self.telemetry_filter_tab = self.telemetry_filter_var.get() or "ALL"
        self._refresh_telemetry_listbox()

    def _get_filtered_telemetry_items(self):
        selected_tab = self.telemetry_filter_tab or "ALL"
        if selected_tab == "ALL":
            return list(self.telemetry_log)
        return [item for item in self.telemetry_log if item["tab"] == selected_tab]

    def _refresh_telemetry_listbox(self):
        if not hasattr(self, "hist_box"):
            return
        self._visible_telemetry = self._get_filtered_telemetry_items()
        self.hist_box.delete(0, tk.END)
        for item in self._visible_telemetry:
            self.hist_box.insert(tk.END, f"[{item['time']}] {item['tab']}: {item['summary']}")
        if hasattr(self, "telemetry_count_lbl"):
            self.telemetry_count_lbl.config(text=f"{len(self._visible_telemetry)}/{len(self.telemetry_log)}")
        if self._visible_telemetry:
            self.hist_box.selection_clear(0, tk.END)
            self.hist_box.selection_set(0)
            self.hist_box.activate(0)

    def _get_selected_telemetry_entry(self):
        if not self._visible_telemetry:
            return None
        sel = self.hist_box.curselection() if hasattr(self, "hist_box") else ()
        idx = sel[0] if sel else 0
        if 0 <= idx < len(self._visible_telemetry):
            return self._visible_telemetry[idx]
        return None

    def _view_telemetry_entry(self):
        item = self._get_selected_telemetry_entry()
        if not item:
            messagebox.showinfo("Telemetry View", "Selected filter mein koi telemetry entry available nahi hai.")
            return

        win = tk.Toplevel(self.root)
        win.title(f"TELEMETRY VIEW // {item['tab']}")
        win.geometry("580x420")
        win.configure(bg=self.c["bg_panel"])
        win.transient(self.root)

        hdr = tk.Frame(win, bg=self.c["bg_panel"])
        hdr.pack(fill=tk.X, padx=14, pady=(12, 6))

        tk.Label(
            hdr, text=f"✦ TELEMETRY RECORD [{item['timestamp']}] — TAB: {item['tab']}",
            bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title
        ).pack(side=tk.LEFT)

        tk.Label(
            win, text="STATEMENT / INPUT:",
            bg=self.c["bg_panel"], fg=self.c["amber"], font=self.f_title
        ).pack(anchor="w", padx=14, pady=(2, 2))

        stmt_box = tk.Text(
            win, height=4, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_expr,
            bd=0, wrap=tk.WORD, padx=10, pady=8,
            highlightbackground=self.c["amber"], highlightthickness=1
        )
        stmt_box.pack(fill=tk.X, padx=14, pady=(0, 8))
        stmt_box.insert(tk.END, item.get("statement") or item["summary"])
        stmt_box.config(state=tk.DISABLED)

        tk.Label(
            win, text="RESULT / OUTPUT:",
            bg=self.c["bg_panel"], fg=self.c["emerald"], font=self.f_title
        ).pack(anchor="w", padx=14, pady=(2, 2))

        res_box = tk.Text(
            win, height=8, bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            bd=0, wrap=tk.WORD, padx=10, pady=8,
            highlightbackground=self.c["emerald"], highlightthickness=1
        )
        res_box.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 10))
        res_box.insert(tk.END, item.get("result") or item["detail"])
        res_box.config(state=tk.DISABLED)

        btn_row = tk.Frame(win, bg=self.c["bg_panel"])
        btn_row.pack(fill=tk.X, padx=14, pady=(0, 12))

        tk.Button(
            btn_row, text=f"USE IN {item['tab']}",
            command=lambda e=item, w=win: (w.destroy(), self._apply_telemetry_entry(e)),
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_title,
            bd=0, padx=12, pady=5, cursor="hand2",
            highlightbackground=self.c["emerald"], highlightthickness=1
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            btn_row, text="EXPORT SINGLE (.TXT)",
            command=lambda e=item: self._export_telemetry_txt(items=[e], default_name=f"{e['tab'].lower()}_record.txt"),
            bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
            bd=0, padx=10, pady=6, cursor="hand2",
            highlightbackground=self.c["amber"], highlightthickness=1
        ).pack(side=tk.LEFT)

        tk.Button(
            btn_row, text="CLOSE", command=win.destroy,
            bg=self.c["btn_clr"], fg=self.c["crimson"], font=self.f_title,
            bd=0, padx=14, pady=5, cursor="hand2"
        ).pack(side=tk.RIGHT)

    def _export_telemetry_txt(self, items=None, default_name="telemetry_history.txt"):
        records = items if items is not None else self._get_filtered_telemetry_items()
        if not records:
            messagebox.showinfo("Export Telemetry TXT", "Export karne ke liye koi telemetry record available nahi hai.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Telemetry History as TXT",
            initialfile=default_name,
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("OMNI HUD CALCULATOR - TELEMETRY HISTORY LOG\n")
                f.write(f"Filter: {self.telemetry_filter_tab} | Records: {len(records)}\n")
                f.write("=" * 64 + "\n\n")
                for idx, item in enumerate(reversed(records), start=1):
                    f.write(f"#{idx}  [{item['timestamp']}]  TAB: {item['tab']}\n")
                    f.write(f"STATEMENT:\n{item.get('statement') or item['summary']}\n\n")
                    f.write(f"RESULT:\n{item.get('result') or item['detail']}\n")
                    f.write("-" * 64 + "\n")
            messagebox.showinfo("Export Telemetry TXT", f"Telemetry history successfully save ho gayi:\n{path}")
        except Exception as exc:
            messagebox.showerror("Export Error", f"TXT export fail ho gaya:\n{exc}")

    def _export_telemetry_json(self):
        records = self._get_filtered_telemetry_items()
        if not records:
            messagebox.showinfo("Export Telemetry JSON", "Export karne ke liye koi telemetry record available nahi hai.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Telemetry History as JSON",
            initialfile="telemetry_history.json",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
        )
        if not path:
            return
        try:
            export_list = []
            for item in reversed(records):
                export_list.append({
                    "timestamp": item.get("timestamp", ""),
                    "time": item.get("time", ""),
                    "tab": item.get("tab", ""),
                    "summary": item.get("summary", ""),
                    "statement": item.get("statement") or item.get("summary", ""),
                    "result": item.get("result") or item.get("detail", ""),
                    "payload": item.get("payload", {}),
                })
            data = {
                "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "filter_tab": self.telemetry_filter_tab,
                "total_entries": len(export_list),
                "telemetry_history": export_list,
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Export Telemetry JSON", f"Telemetry history successfully save ho gayi:\n{path}")
        except Exception as exc:
            messagebox.showerror("Export Error", f"JSON export fail ho gaya:\n{exc}")

    def _use_telemetry_entry(self):
        item = self._get_selected_telemetry_entry()
        if not item:
            messagebox.showinfo("Telemetry Use", "Selected filter mein koi telemetry entry available nahi hai.")
            return
        self._apply_telemetry_entry(item)

    def _apply_telemetry_entry(self, item):
        tab_key = item.get("tab", "SCIENTIFIC")
        payload = item.get("payload") or {}

        if tab_key not in self.tabs or tab_key == "SMART_SOLVE":
            tab_key = "SCIENTIFIC"

        self.switch_tab(tab_key)

        if tab_key == "SCIENTIFIC":
            val = str(payload.get("ans") or payload.get("expr") or item.get("summary", ""))
            self.expression = val
            self.last_ans = val
            self.expr_var.set(val)
            self.res_var.set(val)
            if hasattr(self, "sci_ans_badge"):
                self.sci_ans_badge.config(text=f"ANS: {self.last_ans}")
        elif tab_key == "PROGRAMMER":
            if "dec" in payload and hasattr(self, "prog_val"):
                self.prog_val = max(0, int(payload["dec"]))
                self._refresh_prog_display(sync_input=True)
        elif tab_key == "EQUATION":
            if payload.get("mode") == "quad":
                self._set_entry_val(self.qa, payload.get("a", "1"))
                self._set_entry_val(self.qb, payload.get("b", "-5"))
                self._set_entry_val(self.qc, payload.get("c", "6"))
                self._solve_quadratic(log_it=False)
            elif payload.get("mode") == "lin":
                for ent, k in [
                    (self.a1, "a1"), (self.b1, "b1"), (self.c1, "c1"),
                    (self.a2, "a2"), (self.b2, "b2"), (self.c2, "c2"),
                ]:
                    if k in payload:
                        self._set_entry_val(ent, payload[k])
                self._solve_linear(log_it=False)
        elif tab_key == "GRAPH":
            if "f1" in payload:
                self._set_entry_val(self.fn_entry, payload["f1"])
            if "f2" in payload:
                self._set_entry_val(self.fn2_entry, payload["f2"])
            if "xr" in payload:
                self._set_entry_val(self.x_range_entry, payload["xr"])
            if "yr" in payload:
                self._set_entry_val(self.y_range_entry, payload["yr"])
            self._plot_graph(log_it=False)
        elif tab_key == "EMI" and "values" in payload:
            for ent, v in zip(self.emi_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_emi(log_it=False)
        elif tab_key == "GST" and "amt" in payload:
            self._set_entry_val(self.gst_amt, payload["amt"])
            if "rate" in payload:
                self.gst_rate.set(str(payload["rate"]))
            if "mode" in payload:
                self.gst_mode.set(payload["mode"])
            self._calc_gst(log_it=False)
        elif tab_key == "SIP" and "values" in payload:
            for ent, v in zip(self.sip_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_sip(log_it=False)
        elif tab_key == "CI" and "values" in payload:
            for ent, v in zip(self.ci_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            if "freq" in payload:
                self.ci_freq.set(payload["freq"])
            self._calc_ci(log_it=False)
        elif tab_key == "INFLATION" and "values" in payload:
            for ent, v in zip(self.inf_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_inflation(log_it=False)
        elif tab_key == "CC_PAYOFF" and "values" in payload:
            for ent, v in zip(self.cc_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_cc_payoff(log_it=False)
        elif tab_key == "CC_MIN" and "values" in payload:
            for ent, v in zip(self.cc_min_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_cc_min(log_it=False)
        elif tab_key == "STU_LOAN" and "values" in payload:
            for ent, v in zip(self.stu_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_student_loan(log_it=False)
        elif tab_key == "BUDGET" and "values" in payload:
            for ent, v in zip(self.bud_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_budget(log_it=False)
        elif tab_key == "DEBT_PAYOFF" and "debts" in payload:
            self._set_entry_val(self.debt_list_ent, payload["debts"])
            if "pmt" in payload:
                self._set_entry_val(self.debt_pmt_ent, payload["pmt"])
            if "strat" in payload:
                self.debt_strat.set(payload["strat"])
            self._calc_debt_payoff(log_it=False)
        elif tab_key == "OVERTIME" and "values" in payload:
            for ent, v in zip(self.ot_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_overtime(log_it=False)
        elif tab_key == "MARGIN" and "values" in payload:
            for ent, v in zip(self.mar_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_margin(log_it=False)
        elif tab_key == "CURRENCY" and "amt" in payload:
            self._set_entry_val(self.curr_amt, payload["amt"])
            if "from" in payload:
                self.curr_from.set(payload["from"])
            if "to" in payload:
                self.curr_to.set(payload["to"])
            self._calc_currency(log_it=False)
        elif tab_key == "UNIT" and "val" in payload:
            if "cat" in payload:
                self.unit_cat.set(payload["cat"])
                self._update_unit_lists(log_it=False)
            self._set_entry_val(self.unit_val, payload["val"])
            if "from" in payload:
                self.unit_from.set(payload["from"])
            if "to" in payload:
                self.unit_to.set(payload["to"])
            self._calc_unit(log_it=False)
        elif tab_key == "MILEAGE" and "values" in payload:
            for ent, v in zip(self.mil_inputs, payload["values"]):
                self._set_entry_val(ent, v)
            self._calc_mileage(log_it=False)
        elif tab_key == "PRESSURE":
            if payload.get("mode") == "unit":
                self._set_entry_val(self.p_val, payload.get("val", "32"))
                self.p_from.set(payload.get("from", "PSI (lbf/in²)"))
                self.p_to.set(payload.get("to", "Bar"))
                self._calc_pressure_unit(log_it=False)
            elif payload.get("mode") == "hydro":
                self._set_entry_val(self.rho_ent, payload.get("rho", "1000"))
                self._set_entry_val(self.depth_ent, payload.get("h", "10"))
                self._calc_hydrostatic(log_it=False)
        elif tab_key == "BMI" and "wt" in payload:
            self._set_entry_val(self.bmi_wt, payload["wt"])
            if "unit" in payload:
                self.bmi_h_unit.set(payload["unit"])
            if "ht" in payload:
                self._set_entry_val(self.bmi_ht, payload["ht"])
            self._calc_bmi(log_it=False)
        elif tab_key == "AGE" and "dob" in payload:
            self._set_entry_val(self.dob_ent, payload["dob"])
            if "ref" in payload:
                self._set_entry_val(self.age_ref_ent, payload["ref"])
            self._calc_age(log_it=False)
        elif tab_key == "TIMEDIFF" and "t1" in payload:
            self._set_entry_val(self.t_start_ent, payload["t1"])
            if "t2" in payload:
                self._set_entry_val(self.t_end_ent, payload["t2"])
            self._calc_timediff(log_it=False)
        elif tab_key == "DATEDIFF" and "d1" in payload:
            self._set_entry_val(self.d_start_ent, payload["d1"])
            if "d2" in payload:
                self._set_entry_val(self.d_end_ent, payload["d2"])
            self._calc_datediff(log_it=False)

    def _init_all_modules(self):
        self._build_manual_tab()
        self._build_scientific_tab()
        self._build_programmer_tab()
        self._build_matrix_tab()
        self._build_equation_tab()
        self._build_graph_tab()
        self._build_emi_tab()
        self._build_gst_tab()
        self._build_sip_tab()
        self._build_ci_tab()
        self._build_inflation_tab()
        self._build_cc_payoff_tab()
        self._build_cc_min_tab()
        self._build_student_loan_tab()
        self._build_budget_tab()
        self._build_debt_payoff_tab()
        self._build_overtime_tab()
        self._build_margin_tab()
        self._build_currency_tab()
        self._build_unit_tab()
        self._build_mileage_tab()
        self._build_pressure_tab()
        self._build_bmi_tab()
        self._build_age_tab()
        self._build_timediff_tab()
        self._build_datediff_tab()
        self._build_smart_solve_tab()

    # =========================================================================
    # MANUAL TAB (FIRST) // 26 TABS REFERENCE GUIDE IN ENGLISH + OPEN TAB BTN
    # =========================================================================
    def _build_manual_tab(self):
        tab = tk.Frame(
            self.container, bg=self.c["bg_panel"],
            highlightbackground=self.c["border"], highlightthickness=1
        )
        self.tabs["MANUAL"] = tab

        hdr = tk.Frame(tab, bg=self.c["bg_panel"])
        hdr.pack(fill=tk.X, padx=14, pady=(10, 6))

        tk.Label(
            hdr, text="✦ SYSTEM MANUAL // ALL 26 TABS GUIDE",
            bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title
        ).pack(side=tk.LEFT)

        self.manual_count_lbl = tk.Label(
            hdr, text="SHOWING: 26 / 26 TABS",
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab, padx=8, pady=3,
            highlightbackground=self.c["emerald"], highlightthickness=1
        )
        self.manual_count_lbl.pack(side=tk.RIGHT)

        search_row = tk.Frame(
            tab, bg=self.c["bg_card"], padx=12, pady=8,
            highlightbackground=self.c["border"], highlightthickness=1
        )
        search_row.pack(fill=tk.X, padx=14, pady=(0, 8))

        tk.Label(
            search_row, text="FILTER TAB / KEYWORD:",
            bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_lbl
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.manual_search_var = tk.StringVar(value="")
        self.manual_search_var.trace_add("write", lambda *args: self._render_manual())

        self.manual_search_ent = tk.Entry(
            search_row, textvariable=self.manual_search_var,
            bg=self.c["bg_main"], fg=self.c["cyan"], insertbackground=self.c["cyan"],
            font=self.f_expr, bd=0, highlightbackground=self.c["cyan_dim"], highlightthickness=1
        )
        self.manual_search_ent.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4, padx=(0, 8))

        tk.Button(
            search_row, text="ALL (26)", command=self._reset_manual_filter,
            bg=self.c["bg_elev"], fg=self.c["cyan"], font=self.f_tab,
            bd=0, padx=8, pady=4, cursor="hand2",
            highlightbackground=self.c["cyan_dim"], highlightthickness=1
        ).pack(side=tk.LEFT)

        scroll_container = tk.Frame(
            tab, bg=self.c["bg_main"],
            highlightbackground=self.c["cyan_dim"], highlightthickness=1
        )
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 12))

        self.manual_canvas = tk.Canvas(
            scroll_container, bg=self.c["bg_main"], bd=0, highlightthickness=0
        )
        scrollbar = tk.Scrollbar(
            scroll_container, orient=tk.VERTICAL, command=self.manual_canvas.yview,
            bg=self.c["bg_panel"], troughcolor=self.c["bg_main"]
        )
        self.manual_items_frame = tk.Frame(self.manual_canvas, bg=self.c["bg_main"])

        self.manual_canvas_window = self.manual_canvas.create_window(
            (0, 0), window=self.manual_items_frame, anchor="nw"
        )
        self.manual_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.manual_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.manual_items_frame.bind("<Configure>", self._on_manual_frame_configure)
        self.manual_canvas.bind("<Configure>", self._on_manual_canvas_configure)
        self.manual_canvas.bind_all("<MouseWheel>", self._on_manual_mousewheel, add="+")

        self._render_manual()

    def _on_manual_frame_configure(self, event=None):
        self.manual_canvas.configure(scrollregion=self.manual_canvas.bbox("all"))

    def _on_manual_canvas_configure(self, event=None):
        if event and event.width > 0:
            self.manual_canvas.itemconfig(self.manual_canvas_window, width=event.width)

    def _on_manual_mousewheel(self, event):
        if self.active_tab == "MANUAL" and hasattr(self, "manual_canvas"):
            self.manual_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _reset_manual_filter(self):
        self.manual_search_var.set("")
        self.manual_search_ent.focus_set()

    def _render_manual(self):
        if not hasattr(self, "manual_items_frame"):
            return

        for w in self.manual_items_frame.winfo_children():
            w.destroy()

        query = self.manual_search_var.get().strip().lower() if hasattr(self, "manual_search_var") else ""
        filtered = [
            (tab_key, title, desc)
            for tab_key, title, desc in self.tab_descriptions
            if not query or query in title.lower() or query in desc.lower() or query in tab_key.lower()
        ]

        self.manual_count_lbl.config(text=f"SHOWING: {len(filtered)} / {len(self.tab_descriptions)} TABS")

        if not filtered:
            tk.Label(
                self.manual_items_frame,
                text="No matching tabs found. Click 'ALL (26)' or try another keyword.",
                bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_lbl,
                padx=14, pady=12, anchor="w"
            ).pack(fill=tk.X, padx=10, pady=10)
            self.manual_canvas.yview_moveto(0)
            return

        for tab_key, title, desc in filtered:
            card = tk.Frame(
                self.manual_items_frame, bg=self.c["bg_card"], padx=12, pady=8,
                highlightbackground=self.c["border"], highlightthickness=1
            )
            card.pack(fill=tk.X, padx=10, pady=5)

            top_row = tk.Frame(card, bg=self.c["bg_card"])
            top_row.pack(fill=tk.X)

            tk.Label(
                top_row, text=title,
                bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_title, anchor="w"
            ).pack(side=tk.LEFT)

            tk.Button(
                top_row, text="OPEN TAB",
                command=lambda k=tab_key: self.switch_tab(k),
                bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab,
                bd=0, padx=10, pady=3, cursor="hand2",
                activebackground=self.c["btn_op_h"], activeforeground=self.c["text"],
                highlightbackground=self.c["emerald"], highlightthickness=1
            ).pack(side=tk.RIGHT)

            tk.Label(
                card, text=desc,
                bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl,
                wraplength=1060, justify="left", anchor="w"
            ).pack(fill=tk.X, pady=(4, 0))

        self.manual_canvas.yview_moveto(0)

    # =========================================================================
    # 1. SCIENTIFIC CALCULATOR + CROSS-TAB TELEMETRY LOG (FILTER + VIEW + USE + EXPORT)
    # =========================================================================
    def _build_scientific_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_main"])
        self.tabs["SCIENTIFIC"] = tab

        left = tk.Frame(tab, bg=self.c["bg_main"])
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        disp = tk.Frame(
            left, bg=self.c["bg_card"], height=112,
            highlightbackground=self.c["cyan"], highlightthickness=1
        )
        disp.pack(fill=tk.X, pady=(0, 6))
        disp.pack_propagate(False)

        tk.Frame(disp, bg=self.c["violet"], height=2).pack(fill=tk.X)

        top_disp = tk.Frame(disp, bg=self.c["bg_card"])
        top_disp.pack(fill=tk.X, padx=10, pady=(4, 0))

        tk.Label(
            top_disp, text="✦ SCI-CORE // PRECISION STREAM",
            bg=self.c["bg_elev"], fg=self.c["violet"], font=self.f_tab, padx=6, pady=1
        ).pack(side=tk.LEFT)

        self.sci_ans_badge = tk.Label(
            top_disp, text=f"ANS: {self.last_ans}",
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab, padx=6, pady=1
        )
        self.sci_ans_badge.pack(side=tk.LEFT, padx=(6, 0))

        self.angle_btn = tk.Button(
            top_disp, text=f"ANGLE: {self.angle_mode}", command=self._toggle_angle,
            bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
            bd=0, padx=8, pady=1, cursor="hand2",
            highlightbackground=self.c["amber"], highlightthickness=1
        )
        self.angle_btn.pack(side=tk.RIGHT)

        self.expr_var = tk.StringVar(value=self.expression)
        self.res_var = tk.StringVar(value=self.last_ans if self.expression else "0")

        tk.Label(
            disp, textvariable=self.expr_var, anchor="e",
            bg=self.c["bg_card"], fg=self.c["dim"], font=self.f_expr
        ).pack(fill=tk.X, padx=12)

        self.res_lbl = tk.Label(
            disp, textvariable=self.res_var, anchor="e",
            bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_res
        )
        self.res_lbl.pack(fill=tk.X, padx=12)

        grid = tk.Frame(left, bg=self.c["bg_main"])
        grid.pack(fill=tk.BOTH, expand=True)

        buttons = [
            [("sin", "sci"), ("cos", "sci"), ("tan", "sci"), ("AC", "clr"), ("DEL", "clr"), ("/", "op")],
            [("log", "sci"), ("ln", "sci"), ("√", "sci"), ("7", "num"), ("8", "num"), ("9", "num")],
            [("(", "sci"), (")", "sci"), ("xʸ", "sci"), ("4", "num"), ("5", "num"), ("6", "num")],
            [("π", "sci"), ("e", "sci"), ("n!", "sci"), ("1", "num"), ("2", "num"), ("3", "num")],
            [("ANS", "sci"), ("%", "sci"), ("*", "op"), ("0", "num"), (".", "num"), ("-", "op")],
            [("1/x", "sci"), ("|x|", "sci"), ("+", "op"), ("=", "eq")],
        ]

        for r in range(6):
            grid.rowconfigure(r, weight=1)
        for c in range(6):
            grid.columnconfigure(c, weight=1)

        for r, row in enumerate(buttons):
            c_idx = 0
            for text, btype in row:
                span = 3 if text == "=" else 1
                self._make_calc_btn(grid, text, btype, r, c_idx, span)
                c_idx += span

        right = tk.Frame(
            tab, bg=self.c["bg_panel"], width=290,
            highlightbackground=self.c["border"], highlightthickness=1
        )
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)

        h_top = tk.Frame(right, bg=self.c["bg_panel"])
        h_top.pack(fill=tk.X, padx=8, pady=(7, 4))
        tk.Label(h_top, text="TELEMETRY LOG", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(side=tk.LEFT)

        self.telemetry_count_lbl = tk.Label(
            h_top, text="0/0", bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab, padx=5, pady=1
        )
        self.telemetry_count_lbl.pack(side=tk.LEFT, padx=(6, 0))

        tk.Button(
            h_top, text="WIPE", command=self._wipe_history,
            bg=self.c["btn_clr"], fg=self.c["crimson"], font=self.f_tab, bd=0, padx=6, pady=2, cursor="hand2"
        ).pack(side=tk.RIGHT)

        filter_row = tk.Frame(right, bg=self.c["bg_panel"])
        filter_row.pack(fill=tk.X, padx=8, pady=(0, 5))

        tk.Label(
            filter_row, text="TAB FILTER:", bg=self.c["bg_panel"], fg=self.c["dim"], font=self.f_tab
        ).pack(side=tk.LEFT, padx=(0, 5))

        self.telemetry_filter_var = tk.StringVar(value=self.telemetry_filter_tab)
        self.telemetry_filter_combo = ttk.Combobox(
            filter_row, textvariable=self.telemetry_filter_var,
            values=TELEMETRY_FILTER_TABS, state="readonly", width=15, style="Nexus.TCombobox"
        )
        self.telemetry_filter_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.telemetry_filter_combo.bind("<<ComboboxSelected>>", self._on_telemetry_filter_change)

        act_row = tk.Frame(right, bg=self.c["bg_panel"])
        act_row.pack(fill=tk.X, padx=8, pady=(0, 5))

        tk.Button(
            act_row, text="VIEW", command=self._view_telemetry_entry,
            bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
            bd=0, padx=6, pady=4, cursor="hand2",
            highlightbackground=self.c["amber"], highlightthickness=1
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))

        tk.Button(
            act_row, text="USE", command=self._use_telemetry_entry,
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab,
            bd=0, padx=6, pady=4, cursor="hand2",
            highlightbackground=self.c["emerald"], highlightthickness=1
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        tk.Button(
            act_row, text="TXT", command=self._export_telemetry_txt,
            bg=self.c["bg_elev"], fg=self.c["cyan"], font=self.f_tab,
            bd=0, padx=6, pady=4, cursor="hand2",
            highlightbackground=self.c["cyan_dim"], highlightthickness=1
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        tk.Button(
            act_row, text="JSON", command=self._export_telemetry_json,
            bg=self.c["bg_elev"], fg=self.c["violet"], font=self.f_tab,
            bd=0, padx=6, pady=4, cursor="hand2",
            highlightbackground=self.c["violet"], highlightthickness=1
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(2, 0))

        self.hist_box = tk.Listbox(
            right, bg=self.c["bg_card"], fg=self.c["text"],
            selectbackground=self.c["active_bg"], selectforeground=self.c["cyan"],
            font=self.f_lbl, bd=0, highlightthickness=0, activestyle="none"
        )
        self.hist_box.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self.hist_box.bind("<Double-Button-1>", lambda e: self._view_telemetry_entry())

    def _make_calc_btn(self, parent, text, btype, r, c, span):
        palette = {
            "num": (self.c["btn_num"], self.c["btn_num_h"], self.c["text"], self.c["border"]),
            "sci": (self.c["btn_sci"], self.c["btn_sci_h"], self.c["cyan"], self.c["border"]),
            "op": (self.c["btn_op"], self.c["btn_op_h"], self.c["amber"], self.c["border"]),
            "clr": (self.c["btn_clr"], self.c["btn_clr_h"], self.c["crimson"], self.c["crimson"]),
            "eq": (self.c["btn_eq"], self.c["btn_eq_h"], self.c["btn_eq_fg"], self.c["cyan"]),
        }
        bg, hov, fg, hi = palette[btype]
        btn = tk.Button(
            parent, text=text, bg=bg, fg=fg, activebackground=hov, activeforeground=fg,
            font=self.f_btn, bd=0, cursor="hand2",
            highlightbackground=hi, highlightthickness=1,
            command=lambda t=text: self._on_calc_press(t)
        )
        btn.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=2, pady=2)
        btn.bind("<Enter>", lambda e, b=btn, h=hov: b.config(bg=h))
        btn.bind("<Leave>", lambda e, b=btn, o=bg: b.config(bg=o))

    def _toggle_angle(self):
        self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
        self.angle_btn.config(text=f"ANGLE: {self.angle_mode}")

    def _on_calc_press(self, ch):
        if ch == "AC":
            self.expression = ""
            self.expr_var.set("")
            self.res_var.set("0")
            self.res_lbl.config(fg=self.c["cyan"])
        elif ch == "DEL":
            self.expression = self.expression[:-1]
            self.expr_var.set(self.expression)
        elif ch == "=":
            self._eval_calc()
        elif ch == "ANS":
            self.expression += self.last_ans
            self.expr_var.set(self.expression)
        elif ch in ("sin", "cos", "tan", "log", "ln"):
            self.expression += f"{ch}("
            self.expr_var.set(self.expression)
        elif ch == "√":
            self.expression += "sqrt("
            self.expr_var.set(self.expression)
        elif ch == "xʸ":
            self.expression += "^"
            self.expr_var.set(self.expression)
        elif ch == "n!":
            self.expression += "!"
            self.expr_var.set(self.expression)
        elif ch == "1/x":
            self.expression = f"1/({self.expression})" if self.expression else "1/("
            self.expr_var.set(self.expression)
        elif ch == "|x|":
            self.expression = f"abs({self.expression})" if self.expression else "abs("
            self.expr_var.set(self.expression)
        else:
            self.expression += ch
            self.expr_var.set(self.expression)

    def _safe_eval_math(self, expr, x_val=None):
        expr = expr.replace("^", "**").replace("π", "pi")
        expr = re.sub(r'(\d+)!', r'factorial(\1)', expr)
        expr = re.sub(r'(\d)(x|pi|e|sin|cos|tan|log|ln|sqrt|abs|\()', r'\1*\2', expr)
        expr = re.sub(r'(x)(\()', r'\1*\2', expr)

        def sin_fn(v):
            return math.sin(math.radians(v)) if (self.angle_mode == "DEG" and x_val is None) else math.sin(v)

        def cos_fn(v):
            return math.cos(math.radians(v)) if (self.angle_mode == "DEG" and x_val is None) else math.cos(v)

        def tan_fn(v):
            if self.angle_mode == "DEG" and x_val is None and v % 180 == 90:
                raise ValueError("Undefined")
            return math.tan(math.radians(v)) if (self.angle_mode == "DEG" and x_val is None) else math.tan(v)

        env = {
            "sin": sin_fn, "cos": cos_fn, "tan": tan_fn,
            "log": math.log10, "ln": math.log, "sqrt": math.sqrt,
            "abs": abs, "factorial": math.factorial,
            "pi": math.pi, "e": math.e
        }
        if x_val is not None:
            env["x"] = x_val
        return eval(expr, {"__builtins__": None}, env)

    def _eval_calc(self):
        if not self.expression.strip():
            return
        try:
            raw = self.expression
            val = self._safe_eval_math(raw)
            if isinstance(val, float):
                val = round(val, 10)
                if val.is_integer():
                    val = int(val)
            self.last_ans = str(val)
            if hasattr(self, "sci_ans_badge"):
                self.sci_ans_badge.config(text=f"ANS: {self.last_ans}")
            self.res_var.set(self.last_ans)
            self.res_lbl.config(fg=self.c["cyan"])
            self._log_telemetry(
                "SCIENTIFIC",
                f"{raw} = {self.last_ans}",
                f"Expression : {raw}\nResult     : {self.last_ans}\nAngle Mode : {self.angle_mode}",
                {"expr": raw, "ans": self.last_ans},
                statement=f"{raw}  (Angle Mode: {self.angle_mode})",
                result=f"Result: {self.last_ans}",
            )
            self.expression = self.last_ans
        except Exception:
            self.res_var.set("SYNTAX ERR")
            self.res_lbl.config(fg=self.c["crimson"])

    def _wipe_history(self):
        self.history.clear()
        self.telemetry_log.clear()
        self._refresh_telemetry_listbox()

    # =========================================================================
    # 2. PROGRAMMER CALCULATOR
    # =========================================================================
    def _build_programmer_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["PROGRAMMER"] = tab

        top_bar = tk.Frame(tab, bg=self.c["bg_panel"])
        top_bar.pack(fill=tk.X, padx=16, pady=(10, 6))

        tk.Label(
            top_bar, text="✦ PROGRAMMER BASE CONVERTER (HEX / DEC / OCT / BIN)",
            bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title
        ).pack(side=tk.LEFT)

        tk.Label(
            top_bar, text="● DIRECT KEYBOARD INPUT",
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab, padx=8, pady=2
        ).pack(side=tk.RIGHT)

        self.prog_base = getattr(self, "prog_base", "DEC")
        self.prog_val = getattr(self, "prog_val", 0)

        input_bar = tk.Frame(tab, bg=self.c["bg_card"], padx=12, pady=8, highlightbackground=self.c["border"], highlightthickness=1)
        input_bar.pack(fill=tk.X, padx=16, pady=(2, 6))

        self.prog_input_lbl = tk.Label(
            input_bar, text=f"INPUT ({self.prog_base}):", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_title
        )
        self.prog_input_lbl.pack(side=tk.LEFT, padx=(0, 10))

        self.prog_input_var = tk.StringVar(value=str(self.prog_val))
        self.prog_input_ent = tk.Entry(
            input_bar, textvariable=self.prog_input_var,
            bg=self.c["bg_main"], fg=self.c["cyan"], insertbackground=self.c["cyan"],
            font=self.f_expr, bd=0, highlightbackground=self.c["cyan_dim"], highlightthickness=1
        )
        self.prog_input_ent.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)
        self.prog_input_ent.bind("<KeyRelease>", self._on_prog_typed)
        self.prog_input_ent.bind("<Escape>", self._clear_prog_input)

        readout = tk.Frame(tab, bg=self.c["bg_card"], padx=12, pady=10, highlightbackground=self.c["cyan"], highlightthickness=1)
        readout.pack(fill=tk.X, padx=16, pady=4)

        self.base_vars = {
            "HEX": tk.StringVar(value="0"),
            "DEC": tk.StringVar(value="0"),
            "OCT": tk.StringVar(value="0"),
            "BIN": tk.StringVar(value="0"),
        }
        self.base_btns = {}

        for bname in ["HEX", "DEC", "OCT", "BIN"]:
            r = tk.Frame(readout, bg=self.c["bg_card"])
            r.pack(fill=tk.X, pady=3)
            btn = tk.Button(
                r, text=bname, width=6, font=self.f_title, bd=0, pady=2, cursor="hand2",
                command=lambda b=bname: self._set_prog_base(b)
            )
            btn.pack(side=tk.LEFT, padx=(0, 12))
            self.base_btns[bname] = btn

            tk.Label(
                r, textvariable=self.base_vars[bname], anchor="w",
                bg=self.c["bg_card"], fg=self.c["text"], font=self.f_expr
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._set_prog_base(self.prog_base)

    def _allowed_chars_for_base(self, base):
        return {
            "BIN": set("01"),
            "OCT": set("01234567"),
            "DEC": set("0123456789"),
            "HEX": set("0123456789ABCDEF"),
        }[base]

    def _set_prog_base(self, base):
        self.prog_base = base
        if hasattr(self, "prog_input_lbl"):
            self.prog_input_lbl.config(text=f"INPUT ({base}):")

        for bname, btn in self.base_btns.items():
            if bname == base:
                btn.config(bg=self.c["cyan"], fg=self.c["btn_eq_fg"])
            else:
                btn.config(bg=self.c["btn_sci"], fg=self.c["dim"])

        self._refresh_prog_display(sync_input=True)
        if hasattr(self, "prog_input_ent"):
            self.prog_input_ent.focus_set()

    def _clear_prog_input(self, event=None):
        self.prog_val = 0
        self._refresh_prog_display(sync_input=True)
        return "break"

    def _refresh_prog_display(self, sync_input=True):
        uval = max(0, self.prog_val)
        dec_s = str(uval)
        hex_s = hex(uval)[2:].upper()
        oct_s = oct(uval)[2:]
        bin_str = bin(uval)[2:]
        pad = (4 - len(bin_str) % 4) % 4
        padded = "0" * pad + bin_str
        grouped_bin = " ".join(padded[i:i + 4] for i in range(0, len(padded), 4))

        self.base_vars["DEC"].set(dec_s)
        self.base_vars["HEX"].set(hex_s)
        self.base_vars["OCT"].set(oct_s)
        self.base_vars["BIN"].set(grouped_bin)

        if sync_input and hasattr(self, "prog_input_var"):
            raw_map = {"DEC": dec_s, "HEX": hex_s, "OCT": oct_s, "BIN": bin_str}
            self.prog_input_var.set(raw_map[self.prog_base])

    def _on_prog_typed(self, event=None):
        if self.active_tab != "PROGRAMMER":
            return
        radix = {"BIN": 2, "OCT": 8, "DEC": 10, "HEX": 16}[self.prog_base]
        allowed = self._allowed_chars_for_base(self.prog_base)
        raw = self.prog_input_var.get().upper().replace(" ", "")
        filtered = "".join(ch for ch in raw if ch in allowed)
        if filtered != raw:
            self.prog_input_var.set(filtered)
        if not filtered:
            self.prog_val = 0
            self._refresh_prog_display(sync_input=False)
            return
        try:
            self.prog_val = int(filtered, radix)
            self._refresh_prog_display(sync_input=False)
            if self.prog_val > 0:
                res_block = f"DEC : {self.prog_val}\nHEX : {hex(self.prog_val)[2:].upper()}\nOCT : {oct(self.prog_val)[2:]}\nBIN : {bin(self.prog_val)[2:]}"
                self._log_telemetry(
                    "PROGRAMMER",
                    f"DEC {self.prog_val} = 0x{hex(self.prog_val)[2:].upper()}",
                    res_block,
                    {"dec": self.prog_val, "base": self.prog_base},
                    statement=f"Input ({self.prog_base}): {filtered}",
                    result=res_block,
                )
        except ValueError:
            pass

    # =========================================================================
    # 3. MATRIX CALCULATOR
    # =========================================================================
    def _build_matrix_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["MATRIX"] = tab

        top_bar = tk.Frame(tab, bg=self.c["bg_panel"])
        top_bar.pack(fill=tk.X, padx=14, pady=(8, 3))

        tk.Label(
            top_bar, text="✦ MATRIX PROCESSOR // INDEPENDENT DIMENSIONS",
            bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title
        ).pack(side=tk.LEFT)

        dim_box = tk.Frame(top_bar, bg=self.c["bg_panel"])
        dim_box.pack(side=tk.RIGHT)

        sizes = ["1x1", "2x2", "3x3", "3x2", "3x1", "2x3", "1x3", "2x1"]

        tk.Label(
            dim_box, text="SIZE [A]:", bg=self.c["bg_panel"], fg=self.c["amber"], font=self.f_title
        ).pack(side=tk.LEFT, padx=(0, 3))

        self.mat_a_dim_var = tk.StringVar(value="3x3")
        self.mat_a_combo = ttk.Combobox(
            dim_box, textvariable=self.mat_a_dim_var,
            values=sizes, state="readonly", width=6, style="Nexus.TCombobox"
        )
        self.mat_a_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.mat_a_combo.bind("<<ComboboxSelected>>", lambda e: self._rebuild_matrix_grids())

        tk.Label(
            dim_box, text="SIZE [B]:", bg=self.c["bg_panel"], fg=self.c["emerald"], font=self.f_title
        ).pack(side=tk.LEFT, padx=(0, 3))

        self.mat_b_dim_var = tk.StringVar(value="3x3")
        self.mat_b_combo = ttk.Combobox(
            dim_box, textvariable=self.mat_b_dim_var,
            values=sizes, state="readonly", width=6, style="Nexus.TCombobox"
        )
        self.mat_b_combo.pack(side=tk.LEFT)
        self.mat_b_combo.bind("<<ComboboxSelected>>", lambda e: self._rebuild_matrix_grids())

        self.mat_grids_frame = tk.Frame(tab, bg=self.c["bg_panel"])
        self.mat_grids_frame.pack(pady=2)

        ops_container = tk.Frame(tab, bg=self.c["bg_panel"])
        ops_container.pack(pady=2)

        row1 = tk.Frame(ops_container, bg=self.c["bg_panel"])
        row1.pack(pady=1)
        for label, op in [
            ("A + B", "add"), ("A - B", "sub"), ("A × B", "mul_ab"), ("B × A", "mul_ba")
        ]:
            self._make_action_btn(row1, label, lambda o=op: self._calc_matrix(o), "cyan").pack(side=tk.LEFT, padx=3)

        row2 = tk.Frame(ops_container, bg=self.c["bg_panel"])
        row2.pack(pady=1)
        for label, op in [
            ("det(A)", "det_a"), ("Transpose(A)", "trans_a"), ("Inverse(A)", "inv_a")
        ]:
            self._make_action_btn(row2, label, lambda o=op: self._calc_matrix(o), "amber").pack(side=tk.LEFT, padx=3)

        tk.Label(row2, text=" | ", bg=self.c["bg_panel"], fg=self.c["dim"], font=self.f_title).pack(side=tk.LEFT, padx=2)

        for label, op in [
            ("det(B)", "det_b"), ("Transpose(B)", "trans_b"), ("Inverse(B)", "inv_b")
        ]:
            self._make_action_btn(row2, label, lambda o=op: self._calc_matrix(o), "emerald").pack(side=tk.LEFT, padx=3)

        self.mat_out = tk.Text(
            tab, height=5, width=74, bg=self.c["bg_card"], fg=self.c["emerald"],
            font=self.f_expr, bd=0, highlightbackground=self.c["cyan"], highlightthickness=1
        )
        self.mat_out.pack(pady=4)

        self.mat_a = []
        self.mat_b = []
        self._rebuild_matrix_grids()

    def _parse_dim_str(self, dim_str):
        r_str, c_str = dim_str.split("x")
        return int(r_str), int(c_str)

    def _rebuild_matrix_grids(self):
        for w in self.mat_grids_frame.winfo_children():
            w.destroy()

        rows_a, cols_a = self._parse_dim_str(self.mat_a_dim_var.get())
        rows_b, cols_b = self._parse_dim_str(self.mat_b_dim_var.get())

        self.mat_a = self._create_matrix_grid(self.mat_grids_frame, f"MATRIX [A] ({rows_a}x{cols_a})", 0, rows_a, cols_a, is_b=False)
        self.mat_b = self._create_matrix_grid(self.mat_grids_frame, f"MATRIX [B] ({rows_b}x{cols_b})", 1, rows_b, cols_b, is_b=True)
        self.mat_out.delete("1.0", tk.END)
        self.mat_out.insert(tk.END, f"ACTIVE SHAPES: [A] = {rows_a}x{cols_a} ,  [B] = {rows_b}x{cols_b}")

    def _create_matrix_grid(self, parent, title, col, rows, cols, is_b=False):
        box = tk.Frame(parent, bg=self.c["bg_card"], padx=10, pady=5, highlightbackground=self.c["border"], highlightthickness=1)
        box.grid(row=0, column=col, padx=10)
        title_col = self.c["emerald"] if is_b else self.c["amber"]
        tk.Label(box, text=title, bg=self.c["bg_card"], fg=title_col, font=self.f_title).grid(row=0, column=0, columnspan=max(1, cols), pady=(0, 3))

        entries = []
        for r in range(rows):
            row_e = []
            for c in range(cols):
                if not is_b:
                    default = "1" if r == c else str((r + c) % 3)
                else:
                    default = "1" if r == c else str(((r * 2 + c + 1) % 3))
                e = self._make_entry(box, width=6, default=default)
                e.grid(row=r + 1, column=c, padx=2, pady=1)
                row_e.append(e)
            entries.append(row_e)
        return entries

    def _read_matrix(self, grid):
        return [[float(cell.get() or 0) for cell in row] for row in grid]

    def _format_matrix(self, m):
        return "\n".join(["  [  " + "   ".join(f"{val:8.3f}" for val in row) + "  ]" for row in m])

    def _det_nxn(self, m):
        n = len(m)
        if n == 1:
            return m[0][0]
        if n == 2:
            return m[0][0] * m[1][1] - m[0][1] * m[1][0]
        if n == 3:
            return (
                m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
            )
        raise ValueError("Unsupported determinant size")

    def _inv_nxn(self, m):
        n = len(m)
        det = self._det_nxn(m)
        if abs(det) < 1e-12:
            return None
        if n == 1:
            return [[1.0 / m[0][0]]]
        if n == 2:
            return [
                [m[1][1] / det, -m[0][1] / det],
                [-m[1][0] / det, m[0][0] / det],
            ]
        if n == 3:
            adj = [[0.0] * 3 for _ in range(3)]
            for r in range(3):
                for c in range(3):
                    sub = [[m[i][j] for j in range(3) if j != c] for i in range(3) if i != r]
                    cof = ((-1) ** (r + c)) * (sub[0][0] * sub[1][1] - sub[0][1] * sub[1][0])
                    adj[c][r] = cof / det
            return adj
        raise ValueError("Unsupported inverse size")

    def _calc_matrix(self, op):
        self.mat_out.delete("1.0", tk.END)
        try:
            A = self._read_matrix(self.mat_a)
            B = self._read_matrix(self.mat_b)
            r_a, c_a = len(A), len(A[0])
            r_b, c_b = len(B), len(B[0])

            if op == "add":
                if (r_a, c_a) != (r_b, c_b):
                    out = f"ERROR: Cannot add {r_a}x{c_a} and {r_b}x{c_b} matrices (shapes must match)."
                else:
                    res = [[A[r][c] + B[r][c] for c in range(c_a)] for r in range(r_a)]
                    out = f"RESULT [A + B] ({r_a}x{c_a}):\n\n" + self._format_matrix(res)
            elif op == "sub":
                if (r_a, c_a) != (r_b, c_b):
                    out = f"ERROR: Cannot subtract {r_b}x{c_b} from {r_a}x{c_a} matrix (shapes must match)."
                else:
                    res = [[A[r][c] - B[r][c] for c in range(c_a)] for r in range(r_a)]
                    out = f"RESULT [A - B] ({r_a}x{c_a}):\n\n" + self._format_matrix(res)
            elif op == "mul_ab":
                if c_a != r_b:
                    out = (
                        f"ERROR: Cannot multiply A ({r_a}x{c_a}) × B ({r_b}x{c_b}).\n"
                        f"Columns of A ({c_a}) must equal rows of B ({r_b})."
                    )
                else:
                    res = [[sum(A[r][k] * B[k][c] for k in range(c_a)) for c in range(c_b)] for r in range(r_a)]
                    out = f"RESULT [A × B] ({r_a}x{c_b}):\n\n" + self._format_matrix(res)
            elif op == "mul_ba":
                if c_b != r_a:
                    out = (
                        f"ERROR: Cannot multiply B ({r_b}x{c_b}) × A ({r_a}x{c_a}).\n"
                        f"Columns of B ({c_b}) must equal rows of A ({r_a})."
                    )
                else:
                    res = [[sum(B[r][k] * A[k][c] for k in range(c_b)) for c in range(c_a)] for r in range(r_b)]
                    out = f"RESULT [B × A] ({r_b}x{c_a}):\n\n" + self._format_matrix(res)
            elif op in ("det_a", "det_b"):
                M, name, r_m, c_m = (A, "A", r_a, c_a) if op == "det_a" else (B, "B", r_b, c_b)
                if r_m != c_m:
                    out = f"ERROR: Determinant requires a square matrix; {name} is {r_m}x{c_m}."
                else:
                    out = f"DETERMINANT det({name}) = {self._det_nxn(M):.4f}"
            elif op in ("trans_a", "trans_b"):
                M, name, r_m, c_m = (A, "A", r_a, c_a) if op == "trans_a" else (B, "B", r_b, c_b)
                res = [[M[r][c] for r in range(r_m)] for c in range(c_m)]
                out = f"TRANSPOSE [{name}ᵀ] ({c_m}x{r_m}):\n\n" + self._format_matrix(res)
            elif op in ("inv_a", "inv_b"):
                M, name, r_m, c_m = (A, "A", r_a, c_a) if op == "inv_a" else (B, "B", r_b, c_b)
                if r_m != c_m:
                    out = f"ERROR: Inverse requires a square matrix; {name} is {r_m}x{c_m}."
                else:
                    inv = self._inv_nxn(M)
                    if inv is None:
                        out = f"ERROR: Matrix {name} is singular (det = 0), Inverse does not exist."
                    else:
                        out = f"INVERSE [{name}⁻¹] ({r_m}x{c_m}):\n\n" + self._format_matrix(inv)
            self.mat_out.insert(tk.END, out)
            if not out.startswith("ERROR"):
                first_line = out.splitlines()[0]
                stmt_txt = f"Operation: {op.upper()} | Matrix A ({r_a}x{c_a}) & Matrix B ({r_b}x{c_b})"
                self._log_telemetry("MATRIX", first_line, out, {"op": op}, statement=stmt_txt, result=out)
        except Exception as e:
            self.mat_out.insert(tk.END, f"INPUT ERROR: {e}")

    # =========================================================================
    # 4. EQUATION SOLVER
    # =========================================================================
    def _build_equation_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["EQUATION"] = tab

        tk.Label(tab, text="✦ ALGEBRAIC EQUATION SOLVER", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        q_card = tk.Frame(tab, bg=self.c["bg_card"], padx=16, pady=10, highlightbackground=self.c["border"], highlightthickness=1)
        q_card.pack(fill=tk.X, padx=28, pady=5)

        tk.Label(q_card, text="1. QUADRATIC EQUATION:  ax² + bx + c = 0", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_title).pack(anchor="w")
        q_row = tk.Frame(q_card, bg=self.c["bg_card"])
        q_row.pack(pady=6)

        self.qa = self._make_entry(q_row, 7, "1")
        self.qb = self._make_entry(q_row, 7, "-5")
        self.qc = self._make_entry(q_row, 7, "6")

        for w, txt in [(self.qa, " x² + "), (self.qb, " x + "), (self.qc, " = 0 ")]:
            w.pack(side=tk.LEFT)
            tk.Label(q_row, text=txt, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_expr).pack(side=tk.LEFT)

        self._make_action_btn(q_row, "SOLVE QUADRATIC", lambda: self._solve_quadratic(log_it=True)).pack(side=tk.LEFT, padx=10)
        self.q_res = tk.Label(q_card, text="ROOTS: x₁ = 3.0, x₂ = 2.0", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr)
        self.q_res.pack(anchor="w", pady=(2, 0))

        l_card = tk.Frame(
            tab, bg=self.c["bg_card"], padx=16, pady=10,
            highlightbackground=self.c["border"], highlightthickness=1
        )
        l_card.pack(fill=tk.X, padx=28, pady=6)

        tk.Label(l_card, text="2. SIMULTANEOUS LINEAR EQUATIONS (2 VARIABLES)", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_title).pack(anchor="w")

        r1 = tk.Frame(l_card, bg=self.c["bg_card"])
        r1.pack(pady=4)
        self.a1 = self._make_entry(r1, 6, "2")
        self.b1 = self._make_entry(r1, 6, "3")
        self.c1 = self._make_entry(r1, 6, "13")
        for w, txt in [(self.a1, " x + "), (self.b1, " y = "), (self.c1, "")]:
            w.pack(side=tk.LEFT)
            if txt:
                tk.Label(r1, text=txt, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_expr).pack(side=tk.LEFT)

        r2 = tk.Frame(l_card, bg=self.c["bg_card"])
        r2.pack(pady=4)
        self.a2 = self._make_entry(r2, 6, "4")
        self.b2 = self._make_entry(r2, 6, "-1")
        self.c2 = self._make_entry(r2, 6, "5")
        for w, txt in [(self.a2, " x + "), (self.b2, " y = "), (self.c2, "")]:
            w.pack(side=tk.LEFT)
            if txt:
                tk.Label(r2, text=txt, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_expr).pack(side=tk.LEFT)

        self._make_action_btn(l_card, "SOLVE SYSTEM (X, Y)", lambda: self._solve_linear(log_it=True), "emerald").pack(pady=6)
        self.l_res = tk.Label(l_card, text="SOLUTION: x = 2.0, y = 3.0", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr)
        self.l_res.pack(anchor="w")

    def _solve_quadratic(self, log_it=True):
        try:
            a, b, c = float(self.qa.get()), float(self.qb.get()), float(self.qc.get())
            if a == 0:
                self.q_res.config(text="ERROR: 'a' cannot be zero.", fg=self.c["crimson"])
                return
            d = b * b - 4 * a * c
            if d > 0:
                r1 = (-b + math.sqrt(d)) / (2 * a)
                r2 = (-b - math.sqrt(d)) / (2 * a)
                msg = f"REAL ROOTS (Δ={d:.2f}):  x₁ = {r1:.4f} ,  x₂ = {r2:.4f}"
                self.q_res.config(text=msg, fg=self.c["emerald"])
            elif d == 0:
                r = -b / (2 * a)
                msg = f"EQUAL ROOTS (Δ=0):  x₁ = x₂ = {r:.4f}"
                self.q_res.config(text=msg, fg=self.c["cyan"])
            else:
                real = -b / (2 * a)
                imag = math.sqrt(-d) / (2 * a)
                msg = f"COMPLEX ROOTS:  {real:.3f} ± {imag:.3f}i"
                self.q_res.config(text=msg, fg=self.c["amber"])
            if log_it:
                eq_stmt = f"Quadratic: {a:g}x² + {b:g}x + {c:g} = 0"
                self._log_telemetry(
                    "EQUATION",
                    f"{a:g}x²+{b:g}x+{c:g}=0",
                    f"{eq_stmt}\n{msg}",
                    {"mode": "quad", "a": self.qa.get(), "b": self.qb.get(), "c": self.qc.get()},
                    statement=eq_stmt,
                    result=msg,
                )
        except Exception:
            self.q_res.config(text="INVALID INPUT", fg=self.c["crimson"])

    def _solve_linear(self, log_it=True):
        try:
            a1, b1, c1 = float(self.a1.get()), float(self.b1.get()), float(self.c1.get())
            a2, b2, c2 = float(self.a2.get()), float(self.b2.get()), float(self.c2.get())
            det = a1 * b2 - a2 * b1
            if det == 0:
                self.l_res.config(text="NO UNIQUE SOLUTION (Parallel or Coincident Lines)", fg=self.c["crimson"])
            else:
                x = (c1 * b2 - c2 * b1) / det
                y = (a1 * c2 - a2 * c1) / det
                msg = f"SOLUTION:  x = {x:.4f} ,  y = {y:.4f}"
                self.l_res.config(text=msg, fg=self.c["cyan"])
                if log_it:
                    sys_stmt = f"Eq1: {a1:g}x + {b1:g}y = {c1:g}\nEq2: {a2:g}x + {b2:g}y = {c2:g}"
                    self._log_telemetry(
                        "EQUATION",
                        f"x={x:.2f}, y={y:.2f}",
                        f"{sys_stmt}\n{msg}",
                        {
                            "mode": "lin",
                            "a1": self.a1.get(), "b1": self.b1.get(), "c1": self.c1.get(),
                            "a2": self.a2.get(), "b2": self.b2.get(), "c2": self.c2.get(),
                        },
                        statement=sys_stmt,
                        result=msg,
                    )
        except Exception:
            self.l_res.config(text="INVALID INPUT", fg=self.c["crimson"])

    # =========================================================================
    # 5. GRAPH PLOTTER
    # =========================================================================
    def _build_graph_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["GRAPH"] = tab

        ctrl = tk.Frame(tab, bg=self.c["bg_card"], padx=8, pady=6, highlightbackground=self.c["border"], highlightthickness=1)
        ctrl.pack(fill=tk.X, padx=10, pady=6)

        tk.Label(ctrl, text="f(x)=", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr).pack(side=tk.LEFT)
        self.fn_entry = self._make_entry(ctrl, width=15, default="sin(x) * x")
        self.fn_entry.pack(side=tk.LEFT, padx=(2, 6))
        self.fn_entry.bind("<Return>", lambda e: self._plot_graph(log_it=True))

        tk.Label(ctrl, text="g(x)=", bg=self.c["bg_card"], fg=self.c["violet"], font=self.f_expr).pack(side=tk.LEFT)
        self.fn2_entry = self._make_entry(ctrl, width=13, default="")
        self.fn2_entry.pack(side=tk.LEFT, padx=(2, 6))
        self.fn2_entry.bind("<Return>", lambda e: self._plot_graph(log_it=True))

        tk.Label(ctrl, text="X(±):", bg=self.c["bg_card"], fg=self.c["dim"], font=self.f_tab).pack(side=tk.LEFT, padx=(2, 2))
        self.x_range_entry = self._make_entry(ctrl, width=5, default="10")
        self.x_range_entry.pack(side=tk.LEFT)
        self.x_range_entry.bind("<Return>", lambda e: self._plot_graph(log_it=True))

        tk.Label(ctrl, text="Y(±):", bg=self.c["bg_card"], fg=self.c["dim"], font=self.f_tab).pack(side=tk.LEFT, padx=(5, 2))
        self.y_range_entry = self._make_entry(ctrl, width=6, default="AUTO")
        self.y_range_entry.pack(side=tk.LEFT)
        self.y_range_entry.bind("<Return>", lambda e: self._plot_graph(log_it=True))

        self._make_action_btn(ctrl, "PLOT", lambda: self._plot_graph(log_it=True)).pack(side=tk.LEFT, padx=6)

        for p_txt in ["sin(x)", "x^2 - 4", "cos(x)*e^(-0.1*x)"]:
            tk.Button(
                ctrl, text=p_txt, bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
                bd=0, padx=5, pady=3, cursor="hand2",
                command=lambda s=p_txt: (
                    self.fn_entry.delete(0, tk.END),
                    self.fn_entry.insert(0, s),
                    self.y_range_entry.delete(0, tk.END),
                    self.y_range_entry.insert(0, "AUTO"),
                    self._plot_graph(log_it=True),
                )
            ).pack(side=tk.LEFT, padx=2)

        self.canvas = tk.Canvas(
            tab, bg=self.c["plot_bg"], height=360,
            highlightbackground=self.c["cyan"], highlightthickness=1
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 8))
        self.canvas.bind("<Configure>", lambda e: self._plot_graph(log_it=False))

    def _sample_curve(self, expr, xr, plot_w):
        samples = []
        valid_ys = []
        if not expr:
            return samples, valid_ys
        for i in range(0, plot_w + 1, 2):
            x_val = -xr + (i / plot_w) * (2 * xr)
            try:
                y_val = self._safe_eval_math(expr, x_val=x_val)
                if math.isnan(y_val) or math.isinf(y_val) or abs(y_val) > 1e6:
                    samples.append((i, None))
                else:
                    samples.append((i, y_val))
                    valid_ys.append(y_val)
            except Exception:
                samples.append((i, None))
        return samples, valid_ys

    def _draw_curve_series(self, samples, y_min, y_max, plot_h, pad_x, pad_y, color, width=2):
        y_span = max(1e-9, y_max - y_min)

        def to_py(y_val):
            return pad_y + ((y_max - y_val) / y_span) * plot_h

        pts = []
        prev_y = None
        for i, y_val in samples:
            if y_val is None or y_val < y_min - y_span * 0.25 or y_val > y_max + y_span * 0.25:
                if len(pts) >= 4:
                    self.canvas.create_line(*pts, fill=color, width=width, smooth=True)
                pts = []
                prev_y = None
                continue

            if prev_y is not None and abs(y_val - prev_y) > y_span * 0.75:
                if len(pts) >= 4:
                    self.canvas.create_line(*pts, fill=color, width=width, smooth=True)
                pts = []

            px = pad_x + i
            py = to_py(y_val)
            pts.extend([px, py])
            prev_y = y_val

        if len(pts) >= 4:
            self.canvas.create_line(*pts, fill=color, width=width, smooth=True)

    def _plot_graph(self, log_it=False):
        self.canvas.configure(bg=self.c["plot_bg"])
        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 360
        pad_x = 46
        pad_y = 28
        plot_w = max(100, w - 2 * pad_x)
        plot_h = max(100, h - 2 * pad_y)

        try:
            xr = float(self.x_range_entry.get() or 10)
            if xr <= 0:
                xr = 10.0
        except ValueError:
            xr = 10.0

        expr1 = self.fn_entry.get().strip()
        expr2 = self.fn2_entry.get().strip() if hasattr(self, "fn2_entry") else ""

        samples1, valid_ys1 = self._sample_curve(expr1, xr, plot_w)
        samples2, valid_ys2 = self._sample_curve(expr2, xr, plot_w)
        combined_ys = valid_ys1 + valid_ys2

        y_raw = self.y_range_entry.get().strip().upper()
        manual_yr = None
        if y_raw and y_raw != "AUTO":
            try:
                val = float(y_raw)
                if val > 0:
                    manual_yr = val
            except ValueError:
                manual_yr = None

        if manual_yr is not None:
            y_min, y_max = -manual_yr, manual_yr
            y_mode_label = f"±{manual_yr:g}"
        elif combined_ys:
            raw_min = min(combined_ys)
            raw_max = max(combined_ys)
            if math.isclose(raw_min, raw_max, abs_tol=1e-9):
                delta = max(1.0, abs(raw_max) * 0.25)
                y_min, y_max = raw_min - delta, raw_max + delta
            else:
                span = raw_max - raw_min
                margin = span * 0.12
                y_min = raw_min - margin
                y_max = raw_max + margin
            y_mode_label = f"AUTO [{y_min:.2f}, {y_max:.2f}]"
        else:
            y_min, y_max = -10.0, 10.0
            y_mode_label = "AUTO [-10, +10]"

        y_span = max(1e-9, y_max - y_min)

        def to_px(x_val):
            return pad_x + ((x_val + xr) / (2 * xr)) * plot_w

        def to_py(y_val):
            return pad_y + ((y_max - y_val) / y_span) * plot_h

        for gx in range(11):
            px = pad_x + (gx / 10.0) * plot_w
            self.canvas.create_line(px, pad_y, px, pad_y + plot_h, fill=self.c["plot_grid"])
        for gy in range(9):
            py = pad_y + (gy / 8.0) * plot_h
            self.canvas.create_line(pad_x, py, pad_x + plot_w, py, fill=self.c["plot_grid"])

        self.canvas.create_rectangle(pad_x, pad_y, pad_x + plot_w, pad_y + plot_h, outline=self.c["border"])

        y0_py = to_py(0.0)
        x0_px = to_px(0.0)

        if pad_y <= y0_py <= pad_y + plot_h:
            self.canvas.create_line(pad_x, y0_py, pad_x + plot_w, y0_py, fill=self.c["plot_axis"], width=2)
        if pad_x <= x0_px <= pad_x + plot_w:
            self.canvas.create_line(x0_px, pad_y, x0_px, pad_y + plot_h, fill=self.c["plot_axis"], width=2)

        for gy in range(0, 9, 2):
            py = pad_y + (gy / 8.0) * plot_h
            val = y_max - (gy / 8.0) * y_span
            self.canvas.create_text(
                pad_x - 5, py, anchor="e", text=f"{val:.2g}",
                fill=self.c["dim"], font=self.f_tab
            )

        for gx in range(0, 11, 2):
            px = pad_x + (gx / 10.0) * plot_w
            val = -xr + (gx / 10.0) * (2 * xr)
            self.canvas.create_text(
                px, pad_y + plot_h + 11, anchor="center", text=f"{val:.2g}",
                fill=self.c["dim"], font=self.f_tab
            )

        if expr1 and samples1:
            self._draw_curve_series(samples1, y_min, y_max, plot_h, pad_x, pad_y, self.c["plot_glow"], width=5)
            self._draw_curve_series(samples1, y_min, y_max, plot_h, pad_x, pad_y, self.c["cyan"], width=2)

        if expr2 and samples2:
            self._draw_curve_series(samples2, y_min, y_max, plot_h, pad_x, pad_y, self.c["violet"], width=2)

        g_part = f"   |   g(x) = {expr2}" if expr2 else ""
        info_txt = f"f(x) = {expr1 or '0'}{g_part}   |   X: [-{xr:g}, +{xr:g}]   |   Y: {y_mode_label}"
        self.canvas.create_text(
            pad_x + 6, 8, anchor="nw",
            text=info_txt,
            fill=self.c["emerald"], font=self.f_tab
        )
        if log_it and expr1:
            stmt_txt = f"f(x) = {expr1}" + (f" | g(x) = {expr2}" if expr2 else "")
            self._log_telemetry(
                "GRAPH",
                f"f(x)={expr1}",
                info_txt,
                {"f1": expr1, "f2": expr2, "xr": self.x_range_entry.get(), "yr": self.y_range_entry.get()},
                statement=stmt_txt,
                result=f"Plotted Domain X: [-{xr:g}, +{xr:g}], Range Y: {y_mode_label}",
            )

    # =========================================================================
    # 6. EMI & LOAN CALCULATOR
    # =========================================================================
    def _build_emi_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["EMI"] = tab

        tk.Label(tab, text="✦ EMI & LOAN AMORTIZATION ENGINE (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        form = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        form.pack(pady=4)

        fields = [
            ("Principal Loan Amount (₹):", "500000"),
            ("Annual Interest Rate (%):", "8.5"),
            ("Loan Tenure (Years):", "5"),
        ]
        self.emi_inputs = []
        for idx, (lbl, default) in enumerate(fields):
            tk.Label(form, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(form, width=14, default=default)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.emi_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE EMI BREAKDOWN", lambda: self._calc_emi(log_it=True), "amber").pack(pady=7)

        self.emi_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.emi_out.pack(pady=5)
        self._calc_emi(log_it=False)

    def _calc_emi(self, log_it=True):
        try:
            P = float(self.emi_inputs[0].get())
            annual_r = float(self.emi_inputs[1].get())
            years = float(self.emi_inputs[2].get())
            r = annual_r / (12 * 100)
            n = int(years * 12)
            if n <= 0:
                raise ValueError
            emi = P / n if r == 0 else P * r * ((1 + r) ** n) / (((1 + r) ** n) - 1)
            total_pay = emi * n
            total_int = total_pay - P
            detail = (
                f"MONTHLY EMI       :  ₹ {emi:,.2f}\n"
                f"PRINCIPAL AMOUNT  :  ₹ {P:,.2f}\n"
                f"TOTAL INTEREST    :  ₹ {total_int:,.2f}\n"
                f"TOTAL PAYABLE     :  ₹ {total_pay:,.2f}  ({n} Months)"
            )
            self.emi_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Loan Principal: ₹{P:,.2f} | Rate: {annual_r:g}% p.a. | Tenure: {years:g} Years ({n}m)"
                self._log_telemetry(
                    "EMI",
                    f"EMI ₹{emi:,.0f}/m (₹{P:,.0f} @ {annual_r:g}%)",
                    detail,
                    {"values": [e.get() for e in self.emi_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.emi_out.config(text="ERROR: Please enter valid numeric loan parameters.", fg=self.c["crimson"])

    # =========================================================================
    # 7. GST CALCULATOR
    # =========================================================================
    def _build_gst_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["GST"] = tab

        tk.Label(tab, text="✦ GOODS & SERVICES TAX (GST) ENGINE (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        tk.Label(card, text="Amount (₹):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.gst_amt = self._make_entry(card, 14, "10000")
        self.gst_amt.grid(row=0, column=1, pady=5, padx=8)

        tk.Label(card, text="GST Rate (%):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=1, column=0, sticky="w", pady=5, padx=8)
        self.gst_rate = ttk.Combobox(card, values=["5", "12", "18", "28", "0.25", "3"], width=12, style="Nexus.TCombobox")
        self.gst_rate.set("18")
        self.gst_rate.grid(row=1, column=1, pady=5, padx=8)

        tk.Label(card, text="Tax Mode:", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=2, column=0, sticky="w", pady=5, padx=8)
        self.gst_mode = ttk.Combobox(card, values=["Exclusive (Add GST)", "Inclusive (Remove GST)"], state="readonly", width=18, style="Nexus.TCombobox")
        self.gst_mode.set("Exclusive (Add GST)")
        self.gst_mode.grid(row=2, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "COMPUTE GST", lambda: self._calc_gst(log_it=True), "emerald").pack(pady=7)

        self.gst_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.gst_out.pack(pady=5)
        self._calc_gst(log_it=False)

    def _calc_gst(self, log_it=True):
        try:
            amt = float(self.gst_amt.get())
            rate = float(self.gst_rate.get())
            mode = self.gst_mode.get()
            if amt < 0 or rate < 0:
                raise ValueError

            if "Exclusive" in mode:
                net_amt = amt
                gst_amt = (net_amt * rate) / 100.0
                gross_amt = net_amt + gst_amt
            else:
                gross_amt = amt
                net_amt = gross_amt / (1.0 + (rate / 100.0))
                gst_amt = gross_amt - net_amt

            cgst = gst_amt / 2.0
            sgst = gst_amt / 2.0
            half_rate = rate / 2.0

            detail = (
                f"NET / BASE AMOUNT :  ₹ {net_amt:,.2f}\n"
                f"TOTAL GST ({rate:g}%)  :  ₹ {gst_amt:,.2f}\n"
                f"  ├─ CGST ({half_rate:g}%) :  ₹ {cgst:,.2f}\n"
                f"  └─ SGST ({half_rate:g}%) :  ₹ {sgst:,.2f}\n"
                f"GROSS / FINAL AMT :  ₹ {gross_amt:,.2f}"
            )
            self.gst_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Amount: ₹{amt:,.2f} | GST Rate: {rate:g}% | Mode: {mode}"
                self._log_telemetry(
                    "GST",
                    f"₹{amt:,.0f} @ {rate:g}% -> Gross ₹{gross_amt:,.2f}",
                    detail,
                    {"amt": self.gst_amt.get(), "rate": self.gst_rate.get(), "mode": mode},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.gst_out.config(text="ERROR: Enter valid non-negative amount and GST rate.", fg=self.c["crimson"])

    # =========================================================================
    # 8. LUMPSUM + SIP WEALTH CALCULATOR
    # =========================================================================
    def _build_sip_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["SIP"] = tab

        tk.Label(tab, text="✦ LUMPSUM + SIP HYBRID WEALTH ENGINE (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=7)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=10, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=3)

        rows = [
            ("Initial Lumpsum Amount (₹):", "100000"),
            ("Monthly SIP Contribution (₹):", "5000"),
            ("Annual SIP Step-Up (%):", "0"),
            ("Expected Return Rate (% p.a.):", "12.0"),
            ("Investment Tenure (Years):", "10"),
        ]
        self.sip_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=4, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=4, padx=8)
            self.sip_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE LUMPSUM + SIP CORPUS", lambda: self._calc_sip(log_it=True), "cyan").pack(pady=6)

        self.sip_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=10, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.sip_out.pack(pady=4)
        self._calc_sip(log_it=False)

    def _calc_sip(self, log_it=True):
        try:
            lumpsum = float(self.sip_inputs[0].get() or 0)
            monthly_sip = float(self.sip_inputs[1].get() or 0)
            step_up = float(self.sip_inputs[2].get() or 0) / 100.0
            annual_r = float(self.sip_inputs[3].get()) / 100.0
            years = int(float(self.sip_inputs[4].get()))

            if lumpsum < 0 or monthly_sip < 0 or years <= 0:
                raise ValueError

            monthly_r = annual_r / 12.0
            total_months = years * 12

            lumpsum_fv = lumpsum * ((1 + monthly_r) ** total_months)

            sip_fv = 0.0
            sip_invested = 0.0
            cur_sip = monthly_sip
            for m in range(1, total_months + 1):
                sip_invested += cur_sip
                sip_fv = (sip_fv + cur_sip) * (1 + monthly_r)
                if m % 12 == 0:
                    cur_sip *= (1 + step_up)

            total_invested = lumpsum + sip_invested
            total_maturity = lumpsum_fv + sip_fv
            total_gain = total_maturity - total_invested

            detail = (
                f"TOTAL INVESTED        :  ₹ {total_invested:,.2f}  (Lump ₹{lumpsum:,.0f} + SIP ₹{sip_invested:,.0f})\n"
                f"LUMPSUM VALUE         :  ₹ {lumpsum_fv:,.2f}\n"
                f"SIP VALUE             :  ₹ {sip_fv:,.2f}\n"
                f"ESTIMATED WEALTH GAIN :  ₹ {total_gain:,.2f}\n"
                f"TOTAL MATURITY        :  ₹ {total_maturity:,.2f}"
            )
            self.sip_out.config(text=detail, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"Lumpsum: ₹{lumpsum:,.0f} | SIP: ₹{monthly_sip:,.0f}/m | Step-Up: {step_up*100:g}% | Rate: {annual_r*100:g}% | Tenure: {years}y"
                self._log_telemetry(
                    "SIP",
                    f"Corpus ₹{total_maturity:,.0f} ({years}y @ {annual_r*100:g}%)",
                    detail,
                    {"values": [e.get() for e in self.sip_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.sip_out.config(text="ERROR: Enter valid positive numbers for investments and years.", fg=self.c["crimson"])

    # =========================================================================
    # 9. COMPOUND INTEREST (CI) CALCULATOR
    # =========================================================================
    def _build_ci_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["CI"] = tab

        tk.Label(tab, text="✦ COMPOUND INTEREST & GROWTH ENGINE (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Principal Amount (₹):", "100000"),
            ("Annual Interest Rate (% p.a.):", "8.0"),
            ("Time Period (Years):", "5"),
        ]
        self.ci_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.ci_inputs.append(ent)

        tk.Label(card, text="Compounding Frequency:", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=3, column=0, sticky="w", pady=5, padx=8)
        self.ci_freq = ttk.Combobox(
            card, values=["Yearly (1)", "Half-Yearly (2)", "Quarterly (4)", "Monthly (12)"],
            state="readonly", width=15, style="Nexus.TCombobox"
        )
        self.ci_freq.set("Yearly (1)")
        self.ci_freq.grid(row=3, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "COMPUTE COMPOUND INTEREST", lambda: self._calc_ci(log_it=True), "amber").pack(pady=7)

        self.ci_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.ci_out.pack(pady=5)
        self._calc_ci(log_it=False)

    def _calc_ci(self, log_it=True):
        try:
            P = float(self.ci_inputs[0].get())
            r_pct = float(self.ci_inputs[1].get())
            t = float(self.ci_inputs[2].get())
            freq_map = {
                "Yearly (1)": 1,
                "Half-Yearly (2)": 2,
                "Quarterly (4)": 4,
                "Monthly (12)": 12,
            }
            n = freq_map.get(self.ci_freq.get(), 1)
            if P < 0 or t < 0:
                raise ValueError

            r = r_pct / 100.0
            amount = P * ((1 + (r / n)) ** (n * t))
            ci = amount - P
            eff_rate = (((1 + (r / n)) ** n) - 1) * 100.0

            detail = (
                f"PRINCIPAL AMOUNT  :  ₹ {P:,.2f}\n"
                f"COMPOUND INTEREST :  ₹ {ci:,.2f}\n"
                f"TOTAL MATURITY    :  ₹ {amount:,.2f}\n"
                f"EFFECTIVE RATE    :  {eff_rate:.2f}% p.a."
            )
            self.ci_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Principal: ₹{P:,.2f} | Rate: {r_pct:g}% | Time: {t:g}y | Freq: {self.ci_freq.get()}"
                self._log_telemetry(
                    "CI",
                    f"Maturity ₹{amount:,.2f} (₹{P:,.0f} @ {r_pct:g}%)",
                    detail,
                    {"values": [e.get() for e in self.ci_inputs], "freq": self.ci_freq.get()},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.ci_out.config(text="ERROR: Enter valid principal, rate, and years.", fg=self.c["crimson"])

    # =========================================================================
    # 10. INFLATION & PURCHASING POWER CALCULATOR
    # =========================================================================
    def _build_inflation_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["INFLATION"] = tab

        tk.Label(tab, text="✦ INFLATION & PURCHASING POWER TELEMETRY (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Current Amount / Cost (₹):", "100000"),
            ("Expected Inflation Rate (% p.a.):", "6.0"),
            ("Time Period (Years):", "10"),
            ("Investment Return Rate (% p.a.):", "10.0"),
        ]
        self.inf_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.inf_inputs.append(ent)

        self._make_action_btn(tab, "ANALYZE INFLATION IMPACT", lambda: self._calc_inflation(log_it=True), "amber").pack(pady=7)

        self.inf_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.inf_out.pack(pady=5)
        self._calc_inflation(log_it=False)

    def _calc_inflation(self, log_it=True):
        try:
            amt = float(self.inf_inputs[0].get())
            inf_r = float(self.inf_inputs[1].get()) / 100.0
            yrs = float(self.inf_inputs[2].get())
            inv_r = float(self.inf_inputs[3].get()) / 100.0

            if amt < 0 or yrs < 0:
                raise ValueError

            future_cost = amt * ((1 + inf_r) ** yrs)
            cost_increase = future_cost - amt
            purchasing_power = amt / ((1 + inf_r) ** yrs) if (1 + inf_r) != 0 else 0.0
            real_rate = (((1 + inv_r) / (1 + inf_r)) - 1) * 100.0 if (1 + inf_r) != 0 else 0.0
            real_corpus = amt * ((1 + (real_rate / 100.0)) ** yrs)

            detail = (
                f"FUTURE COST (AFTER {yrs:g}Y)   :  ₹ {future_cost:,.2f}  (+₹ {cost_increase:,.2f})\n"
                f"PURCHASING POWER OF ₹{amt:,.0f} :  ₹ {purchasing_power:,.2f} (Today's Value)\n"
                f"REAL RETURN RATE           :  {real_rate:.2f}% p.a. (Inflation-Adjusted)\n"
                f"REAL INVESTMENT VALUE      :  ₹ {real_corpus:,.2f}"
            )
            self.inf_out.config(text=detail, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"Current Cost: ₹{amt:,.2f} | Inflation: {inf_r*100:g}% | Years: {yrs:g} | Return: {inv_r*100:g}%"
                self._log_telemetry(
                    "INFLATION",
                    f"Future Cost ₹{future_cost:,.0f} ({yrs:g}y @ {inf_r*100:g}%)",
                    detail,
                    {"values": [e.get() for e in self.inf_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.inf_out.config(text="ERROR: Enter valid positive numbers for amount and years.", fg=self.c["crimson"])

    # =========================================================================
    # 11. CREDIT CARD PAYOFF CALCULATOR
    # =========================================================================
    def _build_cc_payoff_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["CC_PAYOFF"] = tab

        tk.Label(tab, text="✦ CREDIT CARD PAYOFF & INTEREST ENGINE (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Card Balance (₹):", "85000"),
            ("Annual Interest Rate / APR (%):", "36.0"),
            ("Monthly Payment (₹):", "8000"),
        ]
        self.cc_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.cc_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE CC PAYOFF", lambda: self._calc_cc_payoff(log_it=True), "amber").pack(pady=7)

        self.cc_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.cc_out.pack(pady=5)
        self._calc_cc_payoff(log_it=False)

    def _calc_cc_payoff(self, log_it=True):
        try:
            bal = float(self.cc_inputs[0].get())
            apr = float(self.cc_inputs[1].get())
            pmt = float(self.cc_inputs[2].get())
            if bal < 0 or apr < 0 or pmt <= 0:
                raise ValueError
            if bal == 0:
                self.cc_out.config(text="BALANCE IS ₹0.00 — NO PAYOFF REQUIRED.", fg=self.c["emerald"])
                return

            m_rate = (apr / 100.0) / 12.0
            first_interest = bal * m_rate
            if pmt <= first_interest:
                self.cc_out.config(
                    text=(
                        f"WARNING: Monthly payment (₹ {pmt:,.2f}) is <= first month interest (₹ {first_interest:,.2f}).\n"
                        f"Balance will never pay off at this payment rate."
                    ),
                    fg=self.c["crimson"]
                )
                return

            months = 0
            total_interest = 0.0
            cur_bal = bal
            while cur_bal > 1e-6 and months < 1200:
                interest = cur_bal * m_rate
                principal_paid = min(cur_bal, pmt - interest)
                cur_bal -= principal_paid
                total_interest += interest
                months += 1

            total_paid = bal + total_interest
            yrs = months // 12
            rem_m = months % 12
            detail = (
                f"PAYOFF TIME       :  {months} Months ({yrs}y {rem_m}m)\n"
                f"PRINCIPAL BALANCE :  ₹ {bal:,.2f}\n"
                f"TOTAL INTEREST    :  ₹ {total_interest:,.2f}\n"
                f"TOTAL PAYMENT     :  ₹ {total_paid:,.2f}"
            )
            self.cc_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Card Balance: ₹{bal:,.2f} | APR: {apr:g}% | Monthly Payment: ₹{pmt:,.2f}"
                self._log_telemetry(
                    "CC_PAYOFF",
                    f"₹{bal:,.0f} -> {months}m payoff",
                    detail,
                    {"values": [e.get() for e in self.cc_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.cc_out.config(text="ERROR: Enter valid balance, APR, and positive monthly payment.", fg=self.c["crimson"])

    # =========================================================================
    # 12. CREDIT CARD MINIMUM PAYMENT CALCULATOR
    # =========================================================================
    def _build_cc_min_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["CC_MIN"] = tab

        tk.Label(tab, text="✦ CREDIT CARD MINIMUM PAYMENT CALCULATOR (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Statement Balance (₹):", "65000"),
            ("Minimum Due Rate (%):", "5.0"),
            ("Minimum Floor Amount (₹):", "250"),
            ("Annual Interest Rate / APR (%):", "36.0"),
        ]
        self.cc_min_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.cc_min_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE MINIMUM DUE", lambda: self._calc_cc_min(log_it=True), "amber").pack(pady=7)

        self.cc_min_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.cc_min_out.pack(pady=5)
        self._calc_cc_min(log_it=False)

    def _calc_cc_min(self, log_it=True):
        try:
            bal = float(self.cc_min_inputs[0].get())
            min_pct = float(self.cc_min_inputs[1].get())
            floor_amt = float(self.cc_min_inputs[2].get() or 0)
            apr = float(self.cc_min_inputs[3].get() or 0)

            if bal < 0 or min_pct < 0 or floor_amt < 0 or apr < 0:
                raise ValueError

            if bal == 0:
                self.cc_min_out.config(
                    text="STATEMENT BALANCE :  ₹ 0.00\nMINIMUM DUE       :  ₹ 0.00",
                    fg=self.c["emerald"]
                )
                return

            pct_due = bal * (min_pct / 100.0)
            min_due = min(bal, max(pct_due, floor_amt))
            m_interest = bal * ((apr / 100.0) / 12.0)
            principal_impact = min_due - m_interest
            rem_bal = max(0.0, bal - max(0.0, principal_impact))

            if principal_impact <= 0:
                impact_line = f"WARNING: Min due is less than monthly interest (₹ {m_interest:,.2f}) — balance grows."
                out_col = self.c["crimson"]
            else:
                impact_line = f"PRINCIPAL REDUCED :  ₹ {principal_impact:,.2f}  (Est. Next Bal: ₹ {rem_bal:,.2f})"
                out_col = self.c["cyan"]

            detail = (
                f"MINIMUM DUE       :  ₹ {min_due:,.2f}  ({min_pct:g}% or ₹{floor_amt:,.0f} floor)\n"
                f"EST. 1ST-MO INT.  :  ₹ {m_interest:,.2f}  (@ {apr:g}% APR)\n"
                f"{impact_line}"
            )
            self.cc_min_out.config(text=detail, fg=out_col)
            if log_it:
                stmt_txt = f"Statement Balance: ₹{bal:,.2f} | Min Rate: {min_pct:g}% | Floor: ₹{floor_amt:,.0f} | APR: {apr:g}%"
                self._log_telemetry(
                    "CC_MIN",
                    f"Min Due ₹{min_due:,.2f} (Bal ₹{bal:,.0f})",
                    detail,
                    {"values": [e.get() for e in self.cc_min_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.cc_min_out.config(text="ERROR: Enter valid non-negative balance, %, floor, and APR.", fg=self.c["crimson"])

    # =========================================================================
    # 13. STUDENT LOAN CALCULATOR
    # =========================================================================
    def _build_student_loan_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["STU_LOAN"] = tab

        tk.Label(tab, text="✦ STUDENT EDUCATION LOAN REPAYMENT ENGINE (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Loan Amount (₹):", "800000"),
            ("Annual Interest Rate (%):", "9.5"),
            ("Repayment Tenure (Years):", "7"),
            ("Grace / Moratorium Period (Months):", "6"),
        ]
        self.stu_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.stu_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE STUDENT LOAN", lambda: self._calc_student_loan(log_it=True), "cyan").pack(pady=7)

        self.stu_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.stu_out.pack(pady=5)
        self._calc_student_loan(log_it=False)

    def _calc_student_loan(self, log_it=True):
        try:
            loan = float(self.stu_inputs[0].get())
            apr = float(self.stu_inputs[1].get())
            years = float(self.stu_inputs[2].get())
            grace_m = int(float(self.stu_inputs[3].get() or 0))
            if loan <= 0 or apr < 0 or years <= 0 or grace_m < 0:
                raise ValueError

            m_rate = (apr / 100.0) / 12.0
            grace_interest = loan * m_rate * grace_m
            start_principal = loan + grace_interest
            n = int(years * 12)

            emi = start_principal / n if m_rate == 0 else start_principal * m_rate * ((1 + m_rate) ** n) / (((1 + m_rate) ** n) - 1)
            total_repaid = emi * n
            total_interest = grace_interest + (total_repaid - start_principal)

            detail = (
                f"MONTHLY EMI       :  ₹ {emi:,.2f}  ({n} Months)\n"
                f"GRACE INTEREST    :  ₹ {grace_interest:,.2f}  ({grace_m}m Moratorium)\n"
                f"TOTAL INTEREST    :  ₹ {total_interest:,.2f}\n"
                f"TOTAL PAYABLE     :  ₹ {total_repaid:,.2f}"
            )
            self.stu_out.config(text=detail, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"Student Loan: ₹{loan:,.2f} | APR: {apr:g}% | Tenure: {years:g}y | Moratorium: {grace_m}m"
                self._log_telemetry(
                    "STU_LOAN",
                    f"Stu EMI ₹{emi:,.0f}/m (₹{loan:,.0f})",
                    detail,
                    {"values": [e.get() for e in self.stu_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.stu_out.config(text="ERROR: Enter valid loan amount, interest rate, and tenure.", fg=self.c["crimson"])

    # =========================================================================
    # 14. BUDGET CALCULATOR
    # =========================================================================
    def _build_budget_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["BUDGET"] = tab

        tk.Label(tab, text="✦ MONTHLY BUDGET & ALLOCATION PLANNER (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Monthly Net Income (₹):", "60000"),
            ("Needs Target (%):", "50"),
            ("Wants Target (%):", "30"),
            ("Actual Monthly Expenses (₹):", "42000"),
        ]
        self.bud_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.bud_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE BUDGET PLAN", lambda: self._calc_budget(log_it=True), "emerald").pack(pady=7)

        self.bud_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.bud_out.pack(pady=5)
        self._calc_budget(log_it=False)

    def _calc_budget(self, log_it=True):
        try:
            income = float(self.bud_inputs[0].get())
            needs_pct = float(self.bud_inputs[1].get())
            wants_pct = float(self.bud_inputs[2].get())
            actual_exp = float(self.bud_inputs[3].get() or 0)
            if income < 0 or needs_pct < 0 or wants_pct < 0 or (needs_pct + wants_pct) > 100 or actual_exp < 0:
                raise ValueError

            sav_pct = 100.0 - (needs_pct + wants_pct)
            needs_amt = income * (needs_pct / 100.0)
            wants_amt = income * (wants_pct / 100.0)
            sav_amt = income * (sav_pct / 100.0)
            net_bal = income - actual_exp
            status_lbl = "SURPLUS" if net_bal >= 0 else "DEFICIT"
            status_col = self.c["emerald"] if net_bal >= 0 else self.c["crimson"]

            detail = (
                f"NEEDS ({needs_pct:g}%) / WANTS ({wants_pct:g}%) :  ₹ {needs_amt:,.2f}  /  ₹ {wants_amt:,.2f}\n"
                f"SAVINGS TARGET ({sav_pct:g}%)      :  ₹ {sav_amt:,.2f} / month\n"
                f"ACTUAL EXPENSES           :  ₹ {actual_exp:,.2f}\n"
                f"MONTHLY {status_lbl:<16} :  ₹ {abs(net_bal):,.2f}"
            )
            self.bud_out.config(text=detail, fg=status_col)
            if log_it:
                stmt_txt = f"Income: ₹{income:,.2f} | Split: {needs_pct:g}/{wants_pct:g}/{sav_pct:g}% | Expenses: ₹{actual_exp:,.2f}"
                self._log_telemetry(
                    "BUDGET",
                    f"{status_lbl} ₹{abs(net_bal):,.0f} (Inc ₹{income:,.0f})",
                    detail,
                    {"values": [e.get() for e in self.bud_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.bud_out.config(text="ERROR: Check income, percentages (Needs+Wants <= 100%), and expenses.", fg=self.c["crimson"])

    # =========================================================================
    # 15. DEBT PAYOFF CALCULATOR
    # =========================================================================
    def _build_debt_payoff_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["DEBT_PAYOFF"] = tab

        tk.Label(tab, text="✦ MULTI-DEBT PAYOFF SIMULATOR (AVALANCHE / SNOWBALL)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        tk.Label(card, text="Debts (Name:Bal:APR, ...):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.debt_list_ent = self._make_entry(card, 28, "Card:45000:24, Bike:60000:11, Personal:80000:15")
        self.debt_list_ent.grid(row=0, column=1, pady=5, padx=8)

        tk.Label(card, text="Total Monthly Payment (₹):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=1, column=0, sticky="w", pady=5, padx=8)
        self.debt_pmt_ent = self._make_entry(card, 14, "12000")
        self.debt_pmt_ent.grid(row=1, column=1, pady=5, padx=8)

        tk.Label(card, text="Payoff Strategy:", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=2, column=0, sticky="w", pady=5, padx=8)
        self.debt_strat = ttk.Combobox(
            card, values=["Avalanche (Highest APR)", "Snowball (Lowest Balance)"],
            state="readonly", width=22, style="Nexus.TCombobox"
        )
        self.debt_strat.set("Avalanche (Highest APR)")
        self.debt_strat.grid(row=2, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "SIMULATE DEBT PAYOFF", lambda: self._calc_debt_payoff(log_it=True), "amber").pack(pady=7)

        self.debt_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.debt_out.pack(pady=5)
        self._calc_debt_payoff(log_it=False)

    def _calc_debt_payoff(self, log_it=True):
        try:
            raw_items = [x.strip() for x in self.debt_list_ent.get().split(",") if x.strip()]
            pmt = float(self.debt_pmt_ent.get())
            if not raw_items or pmt <= 0:
                raise ValueError

            debts = []
            for item in raw_items:
                parts = [p.strip() for p in item.split(":")]
                if len(parts) != 3:
                    raise ValueError
                name, bal_s, apr_s = parts
                bal = float(bal_s)
                apr = float(apr_s)
                if bal < 0 or apr < 0:
                    raise ValueError
                debts.append({"name": name or "Debt", "bal": bal, "apr": apr})

            total_bal = sum(d["bal"] for d in debts)
            if total_bal <= 0:
                self.debt_out.config(text="ALL DEBTS PAID OFF (₹0.00).", fg=self.c["emerald"])
                return

            first_month_int = sum(d["bal"] * ((d["apr"] / 100.0) / 12.0) for d in debts)
            if pmt <= first_month_int:
                self.debt_out.config(
                    text=(
                        f"WARNING: Monthly payment (₹ {pmt:,.2f}) is <= first month interest (₹ {first_month_int:,.2f}).\n"
                        f"Increase monthly payment to reduce principal."
                    ),
                    fg=self.c["crimson"]
                )
                return

            is_avalanche = "Avalanche" in self.debt_strat.get()
            months = 0
            total_interest = 0.0

            while sum(d["bal"] for d in debts) > 1e-6 and months < 1200:
                for d in debts:
                    if d["bal"] > 0:
                        m_int = d["bal"] * ((d["apr"] / 100.0) / 12.0)
                        d["bal"] += m_int
                        total_interest += m_int

                active = [d for d in debts if d["bal"] > 1e-6]
                if is_avalanche:
                    active.sort(key=lambda x: (-x["apr"], x["bal"]))
                else:
                    active.sort(key=lambda x: (x["bal"], -x["apr"]))

                rem_pmt = pmt
                for d in active:
                    if rem_pmt <= 0:
                        break
                    pay = min(d["bal"], rem_pmt)
                    d["bal"] -= pay
                    rem_pmt -= pay

                months += 1

            total_paid = total_bal + total_interest
            yrs = months // 12
            rem_m = months % 12
            mode_short = "AVALANCHE" if is_avalanche else "SNOWBALL"

            detail = (
                f"STRATEGY ({mode_short:<9}) :  {months} Months ({yrs}y {rem_m}m)\n"
                f"TOTAL DEBT PRINCIPAL :  ₹ {total_bal:,.2f}\n"
                f"TOTAL INTEREST COST  :  ₹ {total_interest:,.2f}\n"
                f"TOTAL REPAYMENT      :  ₹ {total_paid:,.2f}"
            )
            self.debt_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Debts: {self.debt_list_ent.get()} | Monthly Payment: ₹{pmt:,.2f} | Strategy: {self.debt_strat.get()}"
                self._log_telemetry(
                    "DEBT_PAYOFF",
                    f"{mode_short} -> {months}m (₹{total_bal:,.0f})",
                    detail,
                    {"debts": self.debt_list_ent.get(), "pmt": self.debt_pmt_ent.get(), "strat": self.debt_strat.get()},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.debt_out.config(
                text="ERROR: Use format 'Name:Balance:APR, Name2:Balance2:APR2' with positive payment.",
                fg=self.c["crimson"]
            )

    # =========================================================================
    # 16. OVERTIME PAY CALCULATOR
    # =========================================================================
    def _build_overtime_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["OVERTIME"] = tab

        tk.Label(tab, text="✦ OVERTIME & GROSS PAY CALCULATOR (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Regular Hourly Rate (₹/hr):", "250"),
            ("Regular Hours Worked:", "160"),
            ("Overtime Hours Worked:", "18"),
            ("Overtime Multiplier (e.g. 1.5):", "1.5"),
        ]
        self.ot_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.ot_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE OVERTIME PAY", lambda: self._calc_overtime(log_it=True), "emerald").pack(pady=7)

        self.ot_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.ot_out.pack(pady=5)
        self._calc_overtime(log_it=False)

    def _calc_overtime(self, log_it=True):
        try:
            rate = float(self.ot_inputs[0].get())
            reg_hrs = float(self.ot_inputs[1].get() or 0)
            ot_hrs = float(self.ot_inputs[2].get() or 0)
            mult = float(self.ot_inputs[3].get() or 1.5)

            if rate < 0 or reg_hrs < 0 or ot_hrs < 0 or mult < 0:
                raise ValueError

            reg_pay = rate * reg_hrs
            ot_rate = rate * mult
            ot_pay = ot_rate * ot_hrs
            gross_pay = reg_pay + ot_pay
            total_hrs = reg_hrs + ot_hrs

            detail = (
                f"REGULAR PAY ({reg_hrs:g}h) :  ₹ {reg_pay:,.2f}\n"
                f"OVERTIME PAY ({ot_hrs:g}h) :  ₹ {ot_pay:,.2f}  (@ ₹{ot_rate:,.2f}/hr, {mult:g}x)\n"
                f"TOTAL GROSS PAY    :  ₹ {gross_pay:,.2f}  ({total_hrs:g} Total Hrs)"
            )
            self.ot_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Rate: ₹{rate:,.2f}/hr | Regular: {reg_hrs:g}h | Overtime: {ot_hrs:g}h @ {mult:g}x"
                self._log_telemetry(
                    "OVERTIME",
                    f"Gross ₹{gross_pay:,.2f} ({ot_hrs:g}h OT)",
                    detail,
                    {"values": [e.get() for e in self.ot_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.ot_out.config(text="ERROR: Enter valid non-negative rates, hours, and multiplier.", fg=self.c["crimson"])

    # =========================================================================
    # 17. PROFIT MARGIN & MARKUP CALCULATOR
    # =========================================================================
    def _build_margin_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["MARGIN"] = tab

        tk.Label(tab, text="✦ PROFIT MARGIN & MARKUP ANALYZER (INR ₹)", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Cost Price / COGS (₹):", "800"),
            ("Selling Price / Revenue (₹):", "1000"),
            ("Target Margin % (Optional):", "25"),
        ]
        self.mar_inputs = []
        for idx, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=idx, column=0, sticky="w", pady=5, padx=8)
            ent = self._make_entry(card, 14, d)
            ent.grid(row=idx, column=1, pady=5, padx=8)
            self.mar_inputs.append(ent)

        self._make_action_btn(tab, "COMPUTE MARGIN", lambda: self._calc_margin(log_it=True), "amber").pack(pady=7)

        self.mar_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.mar_out.pack(pady=5)
        self._calc_margin(log_it=False)

    def _calc_margin(self, log_it=True):
        try:
            cost = float(self.mar_inputs[0].get())
            sell = float(self.mar_inputs[1].get())
            target_s = self.mar_inputs[2].get().strip()

            if cost < 0 or sell < 0:
                raise ValueError

            profit = sell - cost
            margin_pct = (profit / sell) * 100.0 if sell > 0 else 0.0
            markup_pct = (profit / cost) * 100.0 if cost > 0 else 0.0

            target_line = ""
            if target_s != "":
                t_pct = float(target_s)
                if t_pct >= 100.0 or t_pct < 0:
                    target_line = "TARGET PRICE      :  N/A (Target margin must be 0% to <100%)"
                else:
                    req_sell = cost / (1.0 - (t_pct / 100.0))
                    req_profit = req_sell - cost
                    target_line = f"AT {t_pct:g}% MARGIN    :  Sell @ ₹ {req_sell:,.2f}  (Profit ₹ {req_profit:,.2f})"

            out_col = self.c["emerald"] if profit >= 0 else self.c["crimson"]
            lines = [
                f"GROSS PROFIT      :  ₹ {profit:,.2f}",
                f"PROFIT MARGIN     :  {margin_pct:.2f}%  (of Selling Price)",
                f"MARKUP ON COST    :  {markup_pct:.2f}%  (of Cost Price)",
            ]
            if target_line:
                lines.append(target_line)

            detail = "\n".join(lines)
            self.mar_out.config(text=detail, fg=out_col)
            if log_it:
                stmt_txt = f"Cost Price: ₹{cost:,.2f} | Selling Price: ₹{sell:,.2f}" + (f" | Target Margin: {target_s}%" if target_s else "")
                self._log_telemetry(
                    "MARGIN",
                    f"Margin {margin_pct:.1f}% (Profit ₹{profit:,.0f})",
                    detail,
                    {"values": [e.get() for e in self.mar_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.mar_out.config(text="ERROR: Enter valid cost, selling price, and target margin.", fg=self.c["crimson"])

    # =========================================================================
    # 18. CURRENCY CONVERTER
    # =========================================================================
    def _build_currency_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["CURRENCY"] = tab

        tk.Label(tab, text="✦ GLOBAL CURRENCY EXCHANGE TERMINAL", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=10)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=14, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=6)

        tk.Label(card, text="Amount:", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, padx=6, pady=6)
        self.curr_amt = self._make_entry(card, 12, "1000")
        self.curr_amt.grid(row=0, column=1, padx=6, pady=6)

        currencies = list(self.fx_rates.keys())
        self.curr_from = ttk.Combobox(card, values=currencies, state="readonly", width=11, style="Nexus.TCombobox")
        self.curr_from.set("INR (₹)")
        self.curr_from.grid(row=0, column=2, padx=6)

        tk.Label(card, text="➔", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_expr).grid(row=0, column=3, padx=4)

        self.curr_to = ttk.Combobox(card, values=currencies, state="readonly", width=11, style="Nexus.TCombobox")
        self.curr_to.set("USD ($)")
        self.curr_to.grid(row=0, column=4, padx=6)

        self._make_action_btn(tab, "CONVERT CURRENCY", lambda: self._calc_currency(log_it=True)).pack(pady=8)
        self.curr_res = tk.Label(tab, text="", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_res)
        self.curr_res.pack(pady=6)
        self._calc_currency(log_it=False)

    def _calc_currency(self, log_it=True):
        try:
            amt = float(self.curr_amt.get())
            f_c = self.curr_from.get()
            t_c = self.curr_to.get()
            usd_val = amt / self.fx_rates[f_c]
            converted = usd_val * self.fx_rates[t_c]
            msg = f"{amt:,.2f} {f_c}  =  {converted:,.4f} {t_c}"
            self.curr_res.config(text=msg, fg=self.c["cyan"])
            if log_it:
                self._log_telemetry(
                    "CURRENCY",
                    f"{amt:g} {f_c} -> {converted:.2f} {t_c}",
                    msg,
                    {"amt": self.curr_amt.get(), "from": f_c, "to": t_c},
                    statement=f"Convert {amt:,.2f} {f_c} to {t_c}",
                    result=msg,
                )
        except Exception:
            self.curr_res.config(text="INVALID AMOUNT", fg=self.c["crimson"])

    # =========================================================================
    # 19. MULTI-DOMAIN UNIT CONVERTER
    # =========================================================================
    def _build_unit_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["UNIT"] = tab

        tk.Label(tab, text="✦ UNIVERSAL UNIT CONVERSION MATRIX", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=10)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=14, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=6)

        tk.Label(card, text="Category:", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_lbl).grid(row=0, column=0, padx=6, pady=6)
        self.unit_cat = ttk.Combobox(card, values=list(self.unit_data.keys()), state="readonly", width=13, style="Nexus.TCombobox")
        self.unit_cat.set("Length")
        self.unit_cat.grid(row=0, column=1, padx=6, pady=6)
        self.unit_cat.bind("<<ComboboxSelected>>", lambda e: self._update_unit_lists(log_it=False))

        self.unit_val = self._make_entry(card, 12, "100")
        self.unit_val.grid(row=1, column=0, padx=6, pady=8)

        self.unit_from = ttk.Combobox(card, state="readonly", width=14, style="Nexus.TCombobox")
        self.unit_from.grid(row=1, column=1, padx=6)

        self.unit_to = ttk.Combobox(card, state="readonly", width=14, style="Nexus.TCombobox")
        self.unit_to.grid(row=1, column=2, padx=6)

        self._make_action_btn(tab, "CONVERT UNIT", lambda: self._calc_unit(log_it=True), "emerald").pack(pady=8)
        self.unit_res = tk.Label(tab, text="", bg=self.c["bg_panel"], fg=self.c["emerald"], font=self.f_res)
        self.unit_res.pack(pady=6)
        self._update_unit_lists(log_it=False)

    def _update_unit_lists(self, _=None, log_it=False):
        cat = self.unit_cat.get()
        items = list(self.unit_data[cat].keys())
        self.unit_from["values"] = items
        self.unit_to["values"] = items
        self.unit_from.set(items[0])
        self.unit_to.set(items[1] if len(items) > 1 else items[0])
        self._calc_unit(log_it=log_it)

    def _calc_unit(self, log_it=True):
        try:
            cat = self.unit_cat.get()
            val = float(self.unit_val.get())
            u1, u2 = self.unit_from.get(), self.unit_to.get()

            if cat == "Temperature":
                if "Celsius" in u1:
                    c = val
                elif "Fahrenheit" in u1:
                    c = (val - 32) * 5 / 9
                else:
                    c = val - 273.15

                if "Celsius" in u2:
                    res = c
                elif "Fahrenheit" in u2:
                    res = (c * 9 / 5) + 32
                else:
                    res = c + 273.15
            else:
                factors = self.unit_data[cat]
                res = (val * factors[u1]) / factors[u2]

            msg = f"{val:g} {u1}  =  {res:.6g} {u2}"
            self.unit_res.config(text=msg, fg=self.c["emerald"])
            if log_it:
                self._log_telemetry(
                    "UNIT",
                    f"{val:g} {u1} -> {res:.4g} {u2}",
                    f"Category : {cat}\n{msg}",
                    {"cat": cat, "val": self.unit_val.get(), "from": u1, "to": u2},
                    statement=f"[{cat}] Convert {val:g} {u1} to {u2}",
                    result=msg,
                )
        except Exception:
            self.unit_res.config(text="INVALID INPUT", fg=self.c["crimson"])

    # =========================================================================
    # 20. FUEL MILEAGE & TRIP COST CALCULATOR
    # =========================================================================
    def _build_mileage_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["MILEAGE"] = tab

        tk.Label(tab, text="✦ VEHICLE MILEAGE & FUEL TELEMETRY", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        rows = [
            ("Distance Travelled (km):", "320"),
            ("Fuel Consumed (Liters):", "16"),
            ("Fuel Price per Liter (₹):", "96.50"),
        ]
        self.mil_inputs = []
        for i, (lbl, d) in enumerate(rows):
            tk.Label(card, text=lbl, bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=i, column=0, sticky="w", pady=5, padx=8)
            e = self._make_entry(card, 14, d)
            e.grid(row=i, column=1, pady=5, padx=8)
            self.mil_inputs.append(e)

        self._make_action_btn(tab, "CALCULATE EFFICIENCY", lambda: self._calc_mileage(log_it=True)).pack(pady=7)
        self.mil_res = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.mil_res.pack(pady=5)
        self._calc_mileage(log_it=False)

    def _calc_mileage(self, log_it=True):
        try:
            dist = float(self.mil_inputs[0].get())
            fuel = float(self.mil_inputs[1].get())
            price = float(self.mil_inputs[2].get())
            if dist <= 0 or fuel <= 0:
                raise ValueError
            kmpl = dist / fuel
            l_per_100 = (fuel / dist) * 100
            total_cost = fuel * price
            cost_per_km = total_cost / dist
            detail = (
                f"FUEL EFFICIENCY   :  {kmpl:.2f} km/L\n"
                f"CONSUMPTION RATE  :  {l_per_100:.2f} L/100km\n"
                f"TOTAL TRIP COST   :  ₹ {total_cost:,.2f}\n"
                f"RUNNING COST      :  ₹ {cost_per_km:.2f} / km"
            )
            self.mil_res.config(text=detail, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"Distance: {dist:g} km | Fuel: {fuel:g} L | Price: ₹{price:g}/L"
                self._log_telemetry(
                    "MILEAGE",
                    f"{kmpl:.2f} km/L (Trip ₹{total_cost:,.0f})",
                    detail,
                    {"values": [e.get() for e in self.mil_inputs]},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.mil_res.config(text="ERROR: Enter positive numbers for distance & fuel.", fg=self.c["crimson"])

    # =========================================================================
    # 21. PRESSURE CONVERTER & HYDROSTATIC CALCULATOR
    # =========================================================================
    def _build_pressure_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["PRESSURE"] = tab

        tk.Label(tab, text="✦ PRESSURE CONVERTER & FLUID HYDROSTATICS", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=7)

        p_card = tk.Frame(tab, bg=self.c["bg_card"], padx=16, pady=10, highlightbackground=self.c["border"], highlightthickness=1)
        p_card.pack(fill=tk.X, padx=24, pady=4)

        tk.Label(p_card, text="1. PRESSURE UNIT CONVERTER (Bar / PSI / Pa / atm / mmHg)", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_title).pack(anchor="w")

        row = tk.Frame(p_card, bg=self.c["bg_card"])
        row.pack(pady=6)

        units = list(self.p_factors.keys())
        self.p_val = self._make_entry(row, 10, "32")
        self.p_val.pack(side=tk.LEFT, padx=4)

        self.p_from = ttk.Combobox(row, values=units, state="readonly", width=14, style="Nexus.TCombobox")
        self.p_from.set("PSI (lbf/in²)")
        self.p_from.pack(side=tk.LEFT, padx=4)

        self.p_to = ttk.Combobox(row, values=units, state="readonly", width=14, style="Nexus.TCombobox")
        self.p_to.set("Bar")
        self.p_to.pack(side=tk.LEFT, padx=4)

        self._make_action_btn(row, "CONVERT", lambda: self._calc_pressure_unit(log_it=True)).pack(side=tk.LEFT, padx=8)
        self.p_unit_res = tk.Label(p_card, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr)
        self.p_unit_res.pack(anchor="w")
        self._calc_pressure_unit(log_it=False)

        h_card = tk.Frame(tab, bg=self.c["bg_card"], padx=16, pady=10, highlightbackground=self.c["border"], highlightthickness=1)
        h_card.pack(fill=tk.X, padx=24, pady=5)

        tk.Label(h_card, text="2. HYDROSTATIC FLUID PRESSURE  (P = ρ · g · h)", bg=self.c["bg_card"], fg=self.c["amber"], font=self.f_title).pack(anchor="w")

        h_row = tk.Frame(h_card, bg=self.c["bg_card"])
        h_row.pack(pady=6)

        tk.Label(h_row, text="Density ρ (kg/m³):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).pack(side=tk.LEFT)
        self.rho_ent = self._make_entry(h_row, 9, "1000")
        self.rho_ent.pack(side=tk.LEFT, padx=4)

        tk.Label(h_row, text="Depth h (m):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).pack(side=tk.LEFT, padx=(8, 0))
        self.depth_ent = self._make_entry(h_row, 9, "10")
        self.depth_ent.pack(side=tk.LEFT, padx=4)

        self._make_action_btn(h_row, "COMPUTE P", lambda: self._calc_hydrostatic(log_it=True), "emerald").pack(side=tk.LEFT, padx=8)
        self.hydro_res = tk.Label(h_card, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr)
        self.hydro_res.pack(anchor="w")
        self._calc_hydrostatic(log_it=False)

    def _calc_pressure_unit(self, log_it=True):
        try:
            v = float(self.p_val.get())
            u1, u2 = self.p_from.get(), self.p_to.get()
            res = (v * self.p_factors[u1]) / self.p_factors[u2]
            msg = f"RESULT:  {v:g} {u1}  =  {res:.5f} {u2}"
            self.p_unit_res.config(text=msg, fg=self.c["emerald"])
            if log_it:
                self._log_telemetry(
                    "PRESSURE",
                    f"{v:g} {u1} -> {res:.4f} {u2}",
                    msg,
                    {"mode": "unit", "val": self.p_val.get(), "from": u1, "to": u2},
                    statement=f"Convert {v:g} {u1} to {u2}",
                    result=msg,
                )
        except Exception:
            self.p_unit_res.config(text="INVALID INPUT", fg=self.c["crimson"])

    def _calc_hydrostatic(self, log_it=True):
        try:
            rho = float(self.rho_ent.get())
            h = float(self.depth_ent.get())
            g = 9.80665
            pa = rho * g * h
            bar = pa / 100000.0
            psi = pa / 6894.757
            msg = f"GAUGE PRESSURE:  {pa:,.2f} Pa  |  {bar:.4f} Bar  |  {psi:.3f} PSI"
            self.hydro_res.config(text=msg, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"Hydrostatic Pressure: Density ρ = {rho:g} kg/m³, Depth h = {h:g} m"
                self._log_telemetry(
                    "PRESSURE",
                    f"Hydrostatic {bar:.3f} Bar (h={h:g}m)",
                    f"{stmt_txt}\n{msg}",
                    {"mode": "hydro", "rho": self.rho_ent.get(), "h": self.depth_ent.get()},
                    statement=stmt_txt,
                    result=msg,
                )
        except Exception:
            self.hydro_res.config(text="INVALID INPUT", fg=self.c["crimson"])

    # =========================================================================
    # 22. BMI CALCULATOR
    # =========================================================================
    def _build_bmi_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["BMI"] = tab

        tk.Label(tab, text="✦ BODY MASS INDEX (BMI) TELEMETRY", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        tk.Label(card, text="Weight (kg):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.bmi_wt = self._make_entry(card, 12, "70")
        self.bmi_wt.grid(row=0, column=1, pady=5, padx=8)

        tk.Label(card, text="Height Unit:", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=1, column=0, sticky="w", pady=5, padx=8)
        self.bmi_h_unit = ttk.Combobox(card, values=["cm", "feet"], state="readonly", width=10, style="Nexus.TCombobox")
        self.bmi_h_unit.set("cm")
        self.bmi_h_unit.grid(row=1, column=1, pady=5, padx=8)

        tk.Label(card, text="Height Value:", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=2, column=0, sticky="w", pady=5, padx=8)
        self.bmi_ht = self._make_entry(card, 12, "175")
        self.bmi_ht.grid(row=2, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "COMPUTE BMI", lambda: self._calc_bmi(log_it=True), "emerald").pack(pady=7)

        self.bmi_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.bmi_out.pack(pady=5)
        self._calc_bmi(log_it=False)

    def _calc_bmi(self, log_it=True):
        try:
            wt = float(self.bmi_wt.get())
            ht_raw = float(self.bmi_ht.get())
            unit = self.bmi_h_unit.get()
            if wt <= 0 or ht_raw <= 0:
                raise ValueError
            height_m = (ht_raw / 100.0) if unit == "cm" else (ht_raw * 0.3048)
            bmi = wt / (height_m ** 2)

            if bmi < 18.5:
                cat, col = "UNDERWEIGHT", self.c["amber"]
            elif bmi < 25.0:
                cat, col = "NORMAL (HEALTHY)", self.c["emerald"]
            elif bmi < 30.0:
                cat, col = "OVERWEIGHT", self.c["amber"]
            else:
                cat, col = "OBESE", self.c["crimson"]

            min_w = 18.5 * (height_m ** 2)
            max_w = 24.9 * (height_m ** 2)
            detail = (
                f"BMI SCORE       :  {bmi:.2f} kg/m²\n"
                f"STATUS          :  {cat}\n"
                f"HEALTHY WEIGHT  :  {min_w:.1f} kg – {max_w:.1f} kg"
            )
            self.bmi_out.config(text=detail, fg=col)
            if log_it:
                stmt_txt = f"Weight: {wt:g} kg | Height: {ht_raw:g} {unit}"
                self._log_telemetry(
                    "BMI",
                    f"BMI {bmi:.1f} ({cat})",
                    detail,
                    {"wt": self.bmi_wt.get(), "unit": unit, "ht": self.bmi_ht.get()},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.bmi_out.config(text="ERROR: Enter valid positive weight and height.", fg=self.c["crimson"])

    # =========================================================================
    # 23. AGE CALCULATOR
    # =========================================================================
    def _build_age_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["AGE"] = tab

        tk.Label(tab, text="✦ CHRONOLOGICAL AGE & BIRTHDAY ANALYZER", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        today_str = date.today().strftime("%Y-%m-%d")
        tk.Label(card, text="Birth Date (YYYY-MM-DD):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.dob_ent = self._make_entry(card, 14, "2000-01-15")
        self.dob_ent.grid(row=0, column=1, pady=5, padx=8)

        tk.Label(card, text="Target Date (YYYY-MM-DD):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=1, column=0, sticky="w", pady=5, padx=8)
        self.age_ref_ent = self._make_entry(card, 14, today_str)
        self.age_ref_ent.grid(row=1, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "CALCULATE AGE", lambda: self._calc_age(log_it=True)).pack(pady=7)

        self.age_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.age_out.pack(pady=5)
        self._calc_age(log_it=False)

    def _calc_age(self, log_it=True):
        try:
            dob = datetime.strptime(self.dob_ent.get().strip(), "%Y-%m-%d").date()
            ref = datetime.strptime(self.age_ref_ent.get().strip(), "%Y-%m-%d").date()
            if ref < dob:
                self.age_out.config(text="ERROR: Target date is earlier than birth date.", fg=self.c["crimson"])
                return

            years = ref.year - dob.year
            months = ref.month - dob.month
            days = ref.day - dob.day

            if days < 0:
                months -= 1
                prev_month = ref.month - 1 if ref.month > 1 else 12
                prev_year = ref.year if ref.month > 1 else ref.year - 1
                days += calendar.monthrange(prev_year, prev_month)[1]

            if months < 0:
                years -= 1
                months += 12

            total_days = (ref - dob).days
            total_weeks = total_days // 7

            next_bday_year = ref.year
            try:
                next_bday = date(next_bday_year, dob.month, dob.day)
            except ValueError:
                next_bday = date(next_bday_year, 2, 28)
            if next_bday < ref:
                try:
                    next_bday = date(next_bday_year + 1, dob.month, dob.day)
                except ValueError:
                    next_bday = date(next_bday_year + 1, 2, 28)
            days_to_bday = (next_bday - ref).days

            detail = (
                f"EXACT AGE       :  {years} Years, {months} Months, {days} Days\n"
                f"TOTAL WEEKS     :  {total_weeks:,} Weeks\n"
                f"TOTAL DAYS      :  {total_days:,} Days\n"
                f"NEXT BIRTHDAY   :  In {days_to_bday} Days ({next_bday})"
            )
            self.age_out.config(text=detail, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"DOB: {dob} | Target Date: {ref}"
                self._log_telemetry(
                    "AGE",
                    f"{years}y {months}m {days}d (DOB {dob})",
                    detail,
                    {"dob": self.dob_ent.get().strip(), "ref": self.age_ref_ent.get().strip()},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.age_out.config(text="ERROR: Use valid YYYY-MM-DD format.", fg=self.c["crimson"])

    # =========================================================================
    # 24. TIME DIFFERENCE CALCULATOR
    # =========================================================================
    def _build_timediff_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["TIMEDIFF"] = tab

        tk.Label(tab, text="✦ TEMPORAL DELTA // TIME DIFFERENCE ENGINE", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        tk.Label(card, text="Start Time (HH:MM or HH:MM:SS):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.t_start_ent = self._make_entry(card, 14, "09:15:00")
        self.t_start_ent.grid(row=0, column=1, pady=5, padx=8)

        tk.Label(card, text="End Time (HH:MM or HH:MM:SS):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=1, column=0, sticky="w", pady=5, padx=8)
        self.t_end_ent = self._make_entry(card, 14, "17:45:30")
        self.t_end_ent.grid(row=1, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "COMPUTE TIME DELTA", lambda: self._calc_timediff(log_it=True), "amber").pack(pady=7)

        self.t_diff_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["emerald"], highlightthickness=1, justify="left"
        )
        self.t_diff_out.pack(pady=5)
        self._calc_timediff(log_it=False)

    def _parse_time_str(self, s):
        s = s.strip()
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                return datetime.strptime(s, fmt)
            except ValueError:
                continue
        raise ValueError("Invalid time")

    def _calc_timediff(self, log_it=True):
        try:
            t1 = self._parse_time_str(self.t_start_ent.get())
            t2 = self._parse_time_str(self.t_end_ent.get())
            wrapped = False
            if t2 < t1:
                t2 += timedelta(days=1)
                wrapped = True
            delta = t2 - t1
            total_sec = int(delta.total_seconds())
            hrs = total_sec // 3600
            mins = (total_sec % 3600) // 60
            secs = total_sec % 60
            dec_hrs = total_sec / 3600.0
            total_mins = total_sec / 60.0
            wrap_note = " (Next Day Wrap)" if wrapped else ""

            detail = (
                f"DURATION        :  {hrs}h {mins}m {secs}s{wrap_note}\n"
                f"DECIMAL HOURS   :  {dec_hrs:.4f} hr\n"
                f"TOTAL MINUTES   :  {total_mins:,.2f} min\n"
                f"TOTAL SECONDS   :  {total_sec:,} sec"
            )
            self.t_diff_out.config(text=detail, fg=self.c["emerald"])
            if log_it:
                stmt_txt = f"Start Time: {self.t_start_ent.get().strip()} | End Time: {self.t_end_ent.get().strip()}"
                self._log_telemetry(
                    "TIMEDIFF",
                    f"{hrs}h {mins}m {secs}s ({self.t_start_ent.get().strip()}->{self.t_end_ent.get().strip()})",
                    detail,
                    {"t1": self.t_start_ent.get().strip(), "t2": self.t_end_ent.get().strip()},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.t_diff_out.config(text="ERROR: Use HH:MM or HH:MM:SS (24h format).", fg=self.c["crimson"])

    # =========================================================================
    # 25. DATE DIFFERENCE CALCULATOR
    # =========================================================================
    def _build_datediff_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_panel"], highlightbackground=self.c["border"], highlightthickness=1)
        self.tabs["DATEDIFF"] = tab

        tk.Label(tab, text="✦ CALENDAR SPAN // DATE DIFFERENCE ENGINE", bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title).pack(pady=8)

        card = tk.Frame(tab, bg=self.c["bg_card"], padx=18, pady=12, highlightbackground=self.c["border"], highlightthickness=1)
        card.pack(pady=4)

        today_str = date.today().strftime("%Y-%m-%d")
        tk.Label(card, text="Start Date (YYYY-MM-DD):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.d_start_ent = self._make_entry(card, 14, "2025-01-01")
        self.d_start_ent.grid(row=0, column=1, pady=5, padx=8)

        tk.Label(card, text="End Date (YYYY-MM-DD):", bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl).grid(row=1, column=0, sticky="w", pady=5, padx=8)
        self.d_end_ent = self._make_entry(card, 14, today_str)
        self.d_end_ent.grid(row=1, column=1, pady=5, padx=8)

        self._make_action_btn(tab, "COMPUTE DATE SPAN", lambda: self._calc_datediff(log_it=True), "emerald").pack(pady=7)

        self.d_diff_out = tk.Label(
            tab, text="", bg=self.c["bg_card"], fg=self.c["cyan"], font=self.f_expr,
            padx=18, pady=12, highlightbackground=self.c["cyan"], highlightthickness=1, justify="left"
        )
        self.d_diff_out.pack(pady=5)
        self._calc_datediff(log_it=False)

    def _calc_datediff(self, log_it=True):
        try:
            d1 = datetime.strptime(self.d_start_ent.get().strip(), "%Y-%m-%d").date()
            d2 = datetime.strptime(self.d_end_ent.get().strip(), "%Y-%m-%d").date()
            reverse = d2 < d1
            start_d, end_d = (d2, d1) if reverse else (d1, d2)

            years = end_d.year - start_d.year
            months = end_d.month - start_d.month
            days = end_d.day - start_d.day

            if days < 0:
                months -= 1
                prev_m = end_d.month - 1 if end_d.month > 1 else 12
                prev_y = end_d.year if end_d.month > 1 else end_d.year - 1
                days += calendar.monthrange(prev_y, prev_m)[1]

            if months < 0:
                years -= 1
                months += 12

            total_days = (end_d - start_d).days
            total_weeks = total_days // 7
            rem_days = total_days % 7
            sign_note = " (End < Start)" if reverse else ""

            detail = (
                f"CALENDAR SPAN   :  {years}y {months}m {days}d{sign_note}\n"
                f"TOTAL DAYS      :  {total_days:,} Days\n"
                f"WEEKS & DAYS    :  {total_weeks:,} Weeks, {rem_days} Days\n"
                f"TOTAL HOURS     :  {total_days * 24:,} Hours"
            )
            self.d_diff_out.config(text=detail, fg=self.c["cyan"])
            if log_it:
                stmt_txt = f"Start Date: {d1} | End Date: {d2}"
                self._log_telemetry(
                    "DATEDIFF",
                    f"{total_days:,} Days ({years}y {months}m {days}d)",
                    detail,
                    {"d1": self.d_start_ent.get().strip(), "d2": self.d_end_ent.get().strip()},
                    statement=stmt_txt,
                    result=detail,
                )
        except Exception:
            self.d_diff_out.config(text="ERROR: Use valid YYYY-MM-DD format.", fg=self.c["crimson"])

    # =========================================================================
    # 26. SMART STATEMENT / QUESTION SOLVER (EXCLUDED FROM TELEMETRY LOG)
    # =========================================================================
    def _build_smart_solve_tab(self):
        tab = tk.Frame(self.container, bg=self.c["bg_main"])
        self.tabs["SMART_SOLVE"] = tab

        left = tk.Frame(
            tab, bg=self.c["bg_panel"],
            highlightbackground=self.c["border"], highlightthickness=1
        )
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        top_hdr = tk.Frame(left, bg=self.c["bg_panel"])
        top_hdr.pack(fill=tk.X, padx=14, pady=(8, 4))

        tk.Label(
            top_hdr, text="✦ SMART STATEMENT & QUESTION SOLVER // LIVE ENGINE",
            bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title
        ).pack(side=tk.LEFT)

        tk.Label(
            top_hdr, text="● LIVE TYPING ON",
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab, padx=6, pady=2
        ).pack(side=tk.RIGHT, padx=(6, 0))

        self.smart_badge_lbl = tk.Label(
            top_hdr, text="MODULE: READY",
            bg=self.c["bg_elev"], fg=self.c["violet"], font=self.f_tab, padx=8, pady=2
        )
        self.smart_badge_lbl.pack(side=tk.RIGHT)

        q_card = tk.Frame(
            left, bg=self.c["bg_card"], padx=14, pady=10,
            highlightbackground=self.c["violet"], highlightthickness=1
        )
        q_card.pack(fill=tk.X, padx=14, pady=4)

        q_lbl_row = tk.Frame(q_card, bg=self.c["bg_card"])
        q_lbl_row.pack(fill=tk.X, pady=(0, 5))

        tk.Label(
            q_lbl_row, text="APNA QUESTION YA STATEMENT LIKHEIN YA MIC SE BOLEIN:",
            bg=self.c["bg_card"], fg=self.c["text"], font=self.f_lbl
        ).pack(side=tk.LEFT)

        self.voice_lang_var = tk.StringVar(value="EN-IN")
        self.voice_lang_combo = ttk.Combobox(
            q_lbl_row, textvariable=self.voice_lang_var,
            values=["EN-IN", "HI-IN", "EN-US"], state="readonly", width=7, style="Nexus.TCombobox"
        )
        self.voice_lang_combo.pack(side=tk.RIGHT)

        tk.Label(
            q_lbl_row, text="VOICE LANG:",
            bg=self.c["bg_card"], fg=self.c["dim"], font=self.f_tab
        ).pack(side=tk.RIGHT, padx=(0, 4))

        q_row = tk.Frame(q_card, bg=self.c["bg_card"])
        q_row.pack(fill=tk.X)

        default_q = getattr(self, "_last_smart_query", "500000 loan at 8.5% for 5 years emi")
        self.smart_query_var = tk.StringVar(value=default_q)
        self.smart_query_var.trace_add("write", self._on_smart_query_change)

        self.smart_query_ent = tk.Entry(
            q_row, textvariable=self.smart_query_var,
            bg=self.c["bg_main"], fg=self.c["cyan"], insertbackground=self.c["cyan"],
            font=self.f_expr, bd=0, highlightbackground=self.c["border"], highlightthickness=1
        )
        self.smart_query_ent.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6, padx=(0, 6))
        self.smart_query_ent.bind("<Return>", lambda e: self._run_smart_solve(record_history=True))

        self.mic_btn = tk.Button(
            q_row, text="🎤 MIC", command=self._start_voice_input,
            bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_title,
            bd=0, padx=10, pady=4, cursor="hand2",
            activebackground=self.c["btn_op_h"], activeforeground=self.c["text"],
            highlightbackground=self.c["amber"], highlightthickness=1
        )
        self.mic_btn.pack(side=tk.LEFT, padx=(0, 6))

        self._make_action_btn(
            q_row, "LOG & SOLVE", lambda: self._run_smart_solve(record_history=True), "emerald"
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            q_row, text="CLEAR", command=self._clear_smart_query,
            bg=self.c["btn_clr"], fg=self.c["crimson"], font=self.f_title,
            bd=0, padx=10, pady=4, cursor="hand2"
        ).pack(side=tk.LEFT)

        sample_bar = tk.Frame(left, bg=self.c["bg_panel"])
        sample_bar.pack(fill=tk.X, padx=14, pady=(4, 4))

        tk.Label(sample_bar, text="SAMPLES:", bg=self.c["bg_panel"], fg=self.c["dim"], font=self.f_tab).pack(side=tk.LEFT, padx=(0, 4))

        samples = [
            ("EMI", "500000 loan at 8.5% for 5 years emi"),
            ("GST", "10000 + 18% gst"),
            ("SIP", "100000 lumpsum + 5000 sip at 12% for 10 years"),
            ("BMI", "weight 70 kg height 175 cm bmi"),
            ("CURRENCY", "1000 inr to usd"),
            ("MILEAGE", "320 km 16 liters price 96.5 mileage"),
            ("EQUATION", "x^2 - 5x + 6 = 0"),
            ("UNIT", "100 km to miles"),
            ("AGE", "dob 2000-01-15 age"),
        ]
        for s_lbl, s_txt in samples:
            tk.Button(
                sample_bar, text=s_lbl, bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
                bd=0, padx=6, pady=2, cursor="hand2",
                command=lambda q=s_txt: self._select_smart_preset(q)
            ).pack(side=tk.LEFT, padx=2)

        out_card = tk.Frame(
            left, bg=self.c["bg_card"], padx=14, pady=10,
            highlightbackground=self.c["border"], highlightthickness=1
        )
        out_card.pack(fill=tk.BOTH, expand=True, padx=14, pady=(2, 10))

        tk.Label(
            out_card, text="LIVE AUTOMATIC SOLUTION OUTPUT:",
            bg=self.c["bg_card"], fg=self.c["emerald"], font=self.f_title
        ).pack(anchor="w", pady=(0, 4))

        self.smart_out_txt = tk.Text(
            out_card, bg=self.c["bg_main"], fg=self.c["text"],
            font=self.f_expr, bd=0, wrap=tk.WORD, padx=12, pady=10,
            highlightbackground=self.c["cyan"], highlightthickness=1
        )
        self.smart_out_txt.pack(fill=tk.BOTH, expand=True)

        right = tk.Frame(
            tab, bg=self.c["bg_panel"], width=295,
            highlightbackground=self.c["border"], highlightthickness=1
        )
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)

        h_top = tk.Frame(right, bg=self.c["bg_panel"])
        h_top.pack(fill=tk.X, padx=8, pady=(8, 4))

        tk.Label(
            h_top, text="SMART HISTORY LOG",
            bg=self.c["bg_panel"], fg=self.c["cyan"], font=self.f_title
        ).pack(side=tk.LEFT)

        tk.Button(
            h_top, text="CLEAR", command=self._wipe_smart_history,
            bg=self.c["btn_clr"], fg=self.c["crimson"], font=self.f_tab,
            bd=0, padx=6, pady=2, cursor="hand2"
        ).pack(side=tk.RIGHT)

        exp_row = tk.Frame(right, bg=self.c["bg_panel"])
        exp_row.pack(fill=tk.X, padx=8, pady=(0, 4))

        tk.Button(
            exp_row, text="EXPORT TXT", command=self._export_smart_history_txt,
            bg=self.c["bg_elev"], fg=self.c["amber"], font=self.f_tab,
            bd=0, padx=6, pady=3, cursor="hand2"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 3))

        tk.Button(
            exp_row, text="EXPORT JSON", command=self._export_smart_history_json,
            bg=self.c["bg_elev"], fg=self.c["emerald"], font=self.f_tab,
            bd=0, padx=6, pady=3, cursor="hand2"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(3, 0))

        tk.Label(
            right, text="Click any entry to reload & solve",
            bg=self.c["bg_panel"], fg=self.c["dim"], font=self.f_tab
        ).pack(anchor="w", padx=8, pady=(0, 4))

        self.smart_hist_box = tk.Listbox(
            right, bg=self.c["bg_card"], fg=self.c["text"],
            selectbackground=self.c["active_bg"], selectforeground=self.c["cyan"],
            font=self.f_lbl, bd=0, highlightthickness=0, activestyle="none"
        )
        self.smart_hist_box.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        self.smart_hist_box.bind("<<ListboxSelect>>", self._recall_smart_history)

        for item in self.smart_history:
            self.smart_hist_box.insert(tk.END, f"[{item['time']}] {item['module']}: {item['query']}")

        self._run_smart_solve(record_history=not bool(self.smart_history))

    def _start_voice_input(self):
        if self._is_listening:
            return
        if sr is None:
            typed = simpledialog.askstring(
                "Voice Input Fallback",
                "SpeechRecognition library install nahi hai.\nAap apna question/statement yahan type karke test kar sakte hain:",
                parent=self.root
            )
            if typed and typed.strip():
                self.smart_query_var.set(typed.strip())
                self._run_smart_solve(record_history=True)
            else:
                messagebox.showinfo(
                    "Mic Setup",
                    "Bol kar question dene ke liye 'SpeechRecognition' aur 'PyAudio' install karein:\n"
                    "pip install SpeechRecognition pyaudio"
                )
            return

        lang_map = {"EN-IN": "en-IN", "HI-IN": "hi-IN", "EN-US": "en-US"}
        lang_code = lang_map.get(self.voice_lang_var.get(), "en-IN")
        self._is_listening = True
        self.mic_btn.config(text="🎙 LISTENING...", bg=self.c["btn_clr"], fg=self.c["crimson"])
        self.smart_badge_lbl.config(text=f"MIC LISTENING ({lang_code})...", fg=self.c["crimson"])

        threading.Thread(target=self._listen_voice_worker, args=(lang_code,), daemon=True).start()

    def _listen_voice_worker(self, lang_code):
        recognizer = sr.Recognizer()
        spoken_text = None
        err_msg = None
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.4)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            spoken_text = recognizer.recognize_google(audio, language=lang_code)
        except sr.WaitTimeoutError:
            err_msg = "Koi awaaz sunai nahi di (timeout)."
        except sr.UnknownValueError:
            err_msg = "Awaaz samajh nahi aayi. Kripya dobara bolein."
        except Exception as exc:
            err_msg = f"Mic error: {exc}"

        self.root.after(0, lambda: self._finish_voice_input(spoken_text, err_msg))

    def _finish_voice_input(self, spoken_text, err_msg):
        self._is_listening = False
        self.mic_btn.config(text="🎤 MIC", bg=self.c["bg_elev"], fg=self.c["amber"])
        if spoken_text:
            self.smart_query_var.set(spoken_text.strip())
            self._run_smart_solve(record_history=True)
        else:
            self.smart_badge_lbl.config(text="MIC: READY", fg=self.c["amber"])
            if err_msg:
                messagebox.showwarning("Voice Input", err_msg)

    def _on_smart_query_change(self, *args):
        self._last_smart_query = self.smart_query_var.get()
        if self._smart_live_after_id is not None:
            try:
                self.root.after_cancel(self._smart_live_after_id)
            except Exception:
                pass
        self._smart_live_after_id = self.root.after(80, lambda: self._run_smart_solve(record_history=False))

    def _select_smart_preset(self, query_text):
        self.smart_query_var.set(query_text)
        self._run_smart_solve(record_history=True)

    def _clear_smart_query(self):
        self.smart_query_var.set("")
        self.smart_badge_lbl.config(text="MODULE: CLEARED", fg=self.c["dim"])
        self.smart_out_txt.delete("1.0", tk.END)
        self.smart_query_ent.focus_set()

    def _set_smart_output(self, module_name, text, color=None):
        self.smart_badge_lbl.config(text=f"DETECTED: {module_name}", fg=color or self.c["emerald"])
        self.smart_out_txt.delete("1.0", tk.END)
        self.smart_out_txt.config(fg=color or self.c["cyan"])
        self.smart_out_txt.insert(tk.END, text)

    def _record_smart_history(self, query, module_name, full_output):
        lines = [ln.strip() for ln in full_output.strip().splitlines() if ln.strip()]
        summary = " | ".join(lines[:2]) if lines else ""
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "time": datetime.now().strftime("%H:%M:%S"),
            "module": module_name,
            "query": query,
            "summary": summary,
            "output": full_output.strip(),
        }
        if self.smart_history and self.smart_history[0]["query"] == query and self.smart_history[0]["module"] == module_name:
            return
        self.smart_history.insert(0, entry)
        display_line = f"[{entry['time']}] {module_name}: {query}"
        self.smart_hist_box.insert(0, display_line)

    def _wipe_smart_history(self):
        self.smart_history.clear()
        self.smart_hist_box.delete(0, tk.END)

    def _recall_smart_history(self, event=None):
        sel = self.smart_hist_box.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(self.smart_history):
            item = self.smart_history[idx]
            self.smart_query_var.set(item["query"])
            self._run_smart_solve(record_history=False)

    def _export_smart_history_txt(self):
        if not self.smart_history:
            messagebox.showinfo("Export TXT", "History log abhi khali hai. Pehle koi query log karein.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Smart History as TXT",
            initialfile="smart_history.txt",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("OMNI HUD CALCULATOR - SMART ASK HISTORY LOG\n")
                f.write("=" * 56 + "\n\n")
                for idx, item in enumerate(reversed(self.smart_history), start=1):
                    f.write(f"#{idx}  [{item['timestamp']}]  Module: {item['module']}\n")
                    f.write(f"Query : {item['query']}\n")
                    f.write(f"Result:\n{item['output']}\n")
                    f.write("-" * 56 + "\n")
            messagebox.showinfo("Export TXT", f"History successfully save ho gayi:\n{path}")
        except Exception as exc:
            messagebox.showerror("Export Error", f"TXT export fail ho gaya:\n{exc}")

    def _export_smart_history_json(self):
        if not self.smart_history:
            messagebox.showinfo("Export JSON", "History log abhi khali hai. Pehle koi query log karein.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Smart History as JSON",
            initialfile="smart_history.json",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if not path:
            return
        try:
            payload = {
                "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_entries": len(self.smart_history),
                "history": list(reversed(self.smart_history)),
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Export JSON", f"History successfully save ho gayi:\n{path}")
        except Exception as exc:
            messagebox.showerror("Export Error", f"JSON export fail ho gaya:\n{exc}")

    def _extract_numbers(self, text):
        cleaned = text.replace(",", "")
        return [float(m) for m in re.findall(r"(?<![a-zA-Z0-9_])-?\d+(?:\.\d+)?", cleaned)]

    def _run_smart_solve(self, record_history=False):
        self._smart_live_after_id = None
        raw = self.smart_query_var.get().strip()
        if not raw:
            self._set_smart_output("EMPTY", "Kripya apna question ya statement likhein.", self.c["amber"])
            return

        mod_name, out_text, out_color = self._evaluate_smart_query(raw)
        self._set_smart_output(mod_name, out_text, out_color)

        if record_history and mod_name != "NOT RECOGNIZED":
            self._record_smart_history(raw, mod_name, out_text)

    def _evaluate_smart_query(self, raw):
        q = raw.lower()
        nums = self._extract_numbers(raw)

        # 1. AGE CALCULATOR
        if "dob" in q or "birth" in q or ("age" in q and re.search(r"\d{4}-\d{2}-\d{2}", raw)):
            dates = re.findall(r"\b(\d{4}-\d{2}-\d{2})\b", raw)
            if dates:
                try:
                    dob = datetime.strptime(dates[0], "%Y-%m-%d").date()
                    ref = datetime.strptime(dates[1], "%Y-%m-%d").date() if len(dates) > 1 else date.today()
                    if ref < dob:
                        return "AGE", "Target date birth date se pehle ki hai.", self.c["crimson"]
                    years = ref.year - dob.year
                    months = ref.month - dob.month
                    days = ref.day - dob.day
                    if days < 0:
                        months -= 1
                        pm = ref.month - 1 if ref.month > 1 else 12
                        py = ref.year if ref.month > 1 else ref.year - 1
                        days += calendar.monthrange(py, pm)[1]
                    if months < 0:
                        years -= 1
                        months += 12
                    total_days = (ref - dob).days
                    return (
                        "AGE CALCULATOR",
                        f"DOB: {dob}  |  Target: {ref}\n"
                        f"EXACT AGE  : {years} Years, {months} Months, {days} Days\n"
                        f"TOTAL DAYS : {total_days:,} Days  (~{total_days // 7:,} Weeks)",
                        self.c["cyan"],
                    )
                except Exception:
                    pass

        # 2. DATE DIFFERENCE
        if "date diff" in q or "days between" in q or len(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", raw)) >= 2:
            dates = re.findall(r"\b(\d{4}-\d{2}-\d{2})\b", raw)
            if len(dates) >= 2:
                try:
                    d1 = datetime.strptime(dates[0], "%Y-%m-%d").date()
                    d2 = datetime.strptime(dates[1], "%Y-%m-%d").date()
                    diff_days = abs((d2 - d1).days)
                    return (
                        "DATE DIFFERENCE",
                        f"From {d1} to {d2}\n"
                        f"TOTAL DAYS : {diff_days:,} Days\n"
                        f"WEEKS/DAYS : {diff_days // 7:,} Weeks, {diff_days % 7} Days\n"
                        f"HOURS      : {diff_days * 24:,} Hours",
                        self.c["cyan"],
                    )
                except Exception:
                    pass

        # 3. TIME DIFFERENCE
        times = re.findall(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\b", raw)
        if "time diff" in q or "duration" in q or len(times) >= 2:
            if len(times) >= 2:
                try:
                    t1 = self._parse_time_str(times[0])
                    t2 = self._parse_time_str(times[1])
                    if t2 < t1:
                        t2 += timedelta(days=1)
                    sec = int((t2 - t1).total_seconds())
                    return (
                        "TIME DIFFERENCE",
                        f"Start: {times[0]}  ->  End: {times[1]}\n"
                        f"DURATION      : {sec // 3600}h {(sec % 3600) // 60}m {sec % 60}s\n"
                        f"DECIMAL HOURS : {sec / 3600:.4f} hr\n"
                        f"TOTAL MINUTES : {sec / 60:,.2f} min",
                        self.c["cyan"],
                    )
                except Exception:
                    pass

        # 4. BMI CALCULATOR
        if "bmi" in q or ("weight" in q and "height" in q):
            wt_m = re.search(r"(?:weight|wt)\s*(?:of|is|:)?\s*(\d+(?:\.\d+)?)\s*(kg|lbs?|lb)?", q)
            ht_m = re.search(r"(?:height|ht)\s*(?:of|is|:)?\s*(\d+(?:\.\d+)?)\s*(cm|m|meter|meters|ft|feet|foot)?", q)
            wt = float(wt_m.group(1)) if wt_m else (nums[0] if len(nums) >= 1 else None)
            ht_raw = float(ht_m.group(1)) if ht_m else (nums[1] if len(nums) >= 2 else None)
            ht_unit = (
                ht_m.group(2)
                if ht_m and ht_m.group(2)
                else ("m" if (ht_raw and ht_raw < 3) else ("ft" if "ft" in q or "feet" in q else "cm"))
            )
            if wt and ht_raw and wt > 0 and ht_raw > 0:
                if wt_m and wt_m.group(2) and wt_m.group(2).startswith("lb"):
                    wt *= 0.453592
                if ht_unit in ("cm",):
                    h_m = ht_raw / 100.0
                elif ht_unit in ("ft", "feet", "foot"):
                    h_m = ht_raw * 0.3048
                else:
                    h_m = ht_raw
                bmi = wt / (h_m ** 2)
                cat = "UNDERWEIGHT" if bmi < 18.5 else ("NORMAL" if bmi < 25 else ("OVERWEIGHT" if bmi < 30 else "OBESE"))
                return (
                    "BMI CALCULATOR",
                    f"Weight: {wt:.1f} kg  |  Height: {h_m:.2f} m\n"
                    f"BMI SCORE : {bmi:.2f} kg/m²\n"
                    f"CATEGORY  : {cat}\n"
                    f"IDEAL WT  : {18.5*(h_m**2):.1f} kg – {24.9*(h_m**2):.1f} kg",
                    self.c["emerald"],
                )

        # 5. GST CALCULATOR
        if "gst" in q and len(nums) >= 1:
            amt = nums[0]
            rate = nums[1] if len(nums) >= 2 else 18.0
            inclusive = ("inclusive" in q) or ("remove gst" in q) or ("minus gst" in q) or ("incl" in q)
            if inclusive:
                net_amt = amt / (1.0 + rate / 100.0)
                gst_amt = amt - net_amt
                gross_amt = amt
            else:
                net_amt = amt
                gst_amt = (net_amt * rate) / 100.0
                gross_amt = net_amt + gst_amt
            return (
                "GST CALCULATOR",
                f"Mode: {'Inclusive' if inclusive else 'Exclusive'}  |  GST Rate: {rate:g}%\n"
                f"NET AMOUNT   : ₹ {net_amt:,.2f}\n"
                f"TOTAL GST    : ₹ {gst_amt:,.2f} (CGST ₹{gst_amt/2:,.2f} + SGST ₹{gst_amt/2:,.2f})\n"
                f"GROSS AMOUNT : ₹ {gross_amt:,.2f}",
                self.c["emerald"],
            )

        # 6. LUMPSUM + SIP
        if "sip" in q and len(nums) >= 3:
            if "lumpsum" in q or "lump" in q or "+" in q:
                lump = nums[0] if len(nums) >= 4 else 0.0
                sip_m = nums[1] if len(nums) >= 4 else nums[0]
                rate = nums[2] if len(nums) >= 4 else nums[1]
                yrs = int(nums[3] if len(nums) >= 4 else nums[2])
            else:
                lump = 0.0
                sip_m = nums[0]
                rate = nums[1]
                yrs = int(nums[2])
            if yrs > 0:
                mr = (rate / 100.0) / 12.0
                months = yrs * 12
                lump_fv = lump * ((1 + mr) ** months)
                sip_fv = 0.0
                for _ in range(months):
                    sip_fv = (sip_fv + sip_m) * (1 + mr)
                inv = lump + sip_m * months
                mat = lump_fv + sip_fv
                return (
                    "LUMPSUM + SIP",
                    f"Lumpsum: ₹{lump:,.0f} | Monthly SIP: ₹{sip_m:,.0f} | Rate: {rate:g}% | {yrs} Years\n"
                    f"TOTAL INVESTED : ₹ {inv:,.2f}\n"
                    f"EST. GAIN      : ₹ {mat - inv:,.2f}\n"
                    f"MATURITY VALUE : ₹ {mat:,.2f}",
                    self.c["cyan"],
                )

        # 7. CREDIT CARD MIN DUE
        if ("cc min" in q or "minimum due" in q or "min due" in q) and len(nums) >= 2:
            bal = nums[0]
            min_pct = nums[1]
            floor_amt = nums[2] if len(nums) >= 3 else 250.0
            apr = nums[3] if len(nums) >= 4 else 36.0
            min_due = min(bal, max(bal * (min_pct / 100.0), floor_amt))
            m_int = bal * ((apr / 100.0) / 12.0)
            return (
                "CC MINIMUM PAYMENT",
                f"Balance: ₹ {bal:,.2f}  |  Min Rate: {min_pct:g}%  |  Floor: ₹ {floor_amt:,.0f}\n"
                f"MINIMUM DUE PAYABLE : ₹ {min_due:,.2f}\n"
                f"1ST MONTH INTEREST  : ₹ {m_int:,.2f} (@ {apr:g}% APR)",
                self.c["cyan"],
            )

        # 8. CREDIT CARD PAYOFF
        if ("credit card" in q or "card payoff" in q or "cc payoff" in q or "apr" in q) and len(nums) >= 3:
            bal, apr, pmt = nums[0], nums[1], nums[2]
            mr = (apr / 100.0) / 12.0
            if pmt <= bal * mr:
                return "CC PAYOFF", "Monthly payment pehle mahine ke interest se kam hai.", self.c["crimson"]
            months, tot_int, cur = 0, 0.0, bal
            while cur > 1e-6 and months < 1200:
                it = cur * mr
                cur -= min(cur, pmt - it)
                tot_int += it
                months += 1
            return (
                "CREDIT CARD PAYOFF",
                f"Balance: ₹ {bal:,.2f}  |  APR: {apr:g}%  |  Monthly: ₹ {pmt:,.2f}\n"
                f"PAYOFF TIME    : {months} Months ({months // 12}y {months % 12}m)\n"
                f"TOTAL INTEREST : ₹ {tot_int:,.2f}\n"
                f"TOTAL PAYMENT  : ₹ {bal + tot_int:,.2f}",
                self.c["emerald"],
            )

        # 9. STUDENT LOAN
        if ("student" in q or "education loan" in q or "moratorium" in q or "grace" in q) and len(nums) >= 3:
            loan, apr, yrs = nums[0], nums[1], nums[2]
            grace_m = int(nums[3]) if len(nums) >= 4 else 6
            if yrs > 0:
                mr = (apr / 100.0) / 12.0
                grace_int = loan * mr * grace_m
                start_p = loan + grace_int
                n = int(yrs * 12)
                emi = start_p / n if mr == 0 else start_p * mr * ((1 + mr) ** n) / (((1 + mr) ** n) - 1)
                return (
                    "STUDENT LOAN",
                    f"Loan: ₹ {loan:,.2f} | APR: {apr:g}% | Tenure: {yrs:g}y | Grace: {grace_m}m\n"
                    f"MONTHLY EMI    : ₹ {emi:,.2f}\n"
                    f"GRACE INTEREST : ₹ {grace_int:,.2f}\n"
                    f"TOTAL PAYABLE  : ₹ {emi * n:,.2f}",
                    self.c["cyan"],
                )

        # 10. BUDGET CALCULATOR
        if "budget" in q and len(nums) >= 1:
            inc = nums[0]
            need_p = nums[1] if len(nums) >= 2 else 50.0
            want_p = nums[2] if len(nums) >= 3 else 30.0
            sav_p = max(0.0, 100.0 - need_p - want_p)
            exp = nums[3] if len(nums) >= 4 else 0.0
            return (
                "BUDGET PLANNER",
                f"Monthly Income: ₹ {inc:,.2f}\n"
                f"NEEDS ({need_p:g}%)   : ₹ {inc * need_p / 100:,.2f}\n"
                f"WANTS ({want_p:g}%)   : ₹ {inc * want_p / 100:,.2f}\n"
                f"SAVINGS ({sav_p:g}%) : ₹ {inc * sav_p / 100:,.2f}\n"
                f"NET BALANCE    : ₹ {inc - exp:,.2f} (Expenses ₹ {exp:,.2f})",
                self.c["emerald"],
            )

        # 11. DEBT PAYOFF (AVALANCHE / SNOWBALL)
        if ("debt" in q or "avalanche" in q or "snowball" in q) and ":" in raw:
            items = [x.strip() for x in re.findall(r"[A-Za-z0-9_]+\s*:\s*\d+(?:\.\d+)?\s*:\s*\d+(?:\.\d+)?", raw)]
            pmt_m = re.search(r"(?:monthly|payment|pmt|pay)\s*(?:of|is|:)?\s*(\d+(?:\.\d+)?)", q)
            pmt = float(pmt_m.group(1)) if pmt_m else (nums[-1] if nums else 0.0)
            if items and pmt > 0:
                debts = []
                for it in items:
                    nm, b_s, a_s = [p.strip() for p in it.split(":")]
                    debts.append({"name": nm, "bal": float(b_s), "apr": float(a_s)})
                tot_bal = sum(d["bal"] for d in debts)
                is_av = "snowball" not in q
                months, tot_int = 0, 0.0
                while sum(d["bal"] for d in debts) > 1e-6 and months < 1200:
                    for d in debts:
                        if d["bal"] > 0:
                            mi = d["bal"] * ((d["apr"] / 100.0) / 12.0)
                            d["bal"] += mi
                            tot_int += mi
                    act = [d for d in debts if d["bal"] > 1e-6]
                    act.sort(key=lambda x: (-x["apr"], x["bal"]) if is_av else (x["bal"], -x["apr"]))
                    rem = pmt
                    for d in act:
                        if rem <= 0:
                            break
                        pay = min(d["bal"], rem)
                        d["bal"] -= pay
                        rem -= pay
                    months += 1
                return (
                    "DEBT PAYOFF",
                    f"Strategy: {'Avalanche' if is_av else 'Snowball'}  |  Monthly Payment: ₹ {pmt:,.2f}\n"
                    f"PAYOFF TIME    : {months} Months ({months // 12}y {months % 12}m)\n"
                    f"TOTAL INTEREST : ₹ {tot_int:,.2f}\n"
                    f"TOTAL PAID     : ₹ {tot_bal + tot_int:,.2f}",
                    self.c["emerald"],
                )

        # 12. OVERTIME PAY
        if ("overtime" in q or "ot " in q or "hourly" in q or "hr" in q) and len(nums) >= 2:
            rate = nums[0]
            reg_h = nums[1] if len(nums) >= 3 else 160.0
            ot_h = nums[2] if len(nums) >= 3 else nums[1]
            mult = nums[3] if len(nums) >= 4 else 1.5
            reg_p = rate * reg_h
            ot_p = rate * mult * ot_h
            return (
                "OVERTIME PAY",
                f"Rate: ₹ {rate:,.2f}/hr  |  Multiplier: {mult:g}x\n"
                f"REGULAR PAY ({reg_h:g}h) : ₹ {reg_p:,.2f}\n"
                f"OT PAY ({ot_h:g}h)      : ₹ {ot_p:,.2f}\n"
                f"GROSS PAY          : ₹ {reg_p + ot_p:,.2f}",
                self.c["emerald"],
            )

        # 13. PROFIT MARGIN & MARKUP
        if ("margin" in q or "markup" in q or ("cost" in q and "sell" in q)) and len(nums) >= 2:
            cost, sell = nums[0], nums[1]
            profit = sell - cost
            margin = (profit / sell * 100.0) if sell > 0 else 0.0
            markup = (profit / cost * 100.0) if cost > 0 else 0.0
            return (
                "PROFIT MARGIN",
                f"Cost: ₹ {cost:,.2f}  |  Selling: ₹ {sell:,.2f}\n"
                f"PROFIT        : ₹ {profit:,.2f}\n"
                f"PROFIT MARGIN : {margin:.2f}%\n"
                f"MARKUP        : {markup:.2f}%",
                self.c["emerald"] if profit >= 0 else self.c["crimson"],
            )

        # 14. INFLATION
        if "inflation" in q and len(nums) >= 3:
            amt, inf_r, yrs = nums[0], nums[1] / 100.0, nums[2]
            fut_c = amt * ((1 + inf_r) ** yrs)
            pp = amt / ((1 + inf_r) ** yrs) if (1 + inf_r) != 0 else 0.0
            return (
                "INFLATION CALCULATOR",
                f"Amount: ₹ {amt:,.2f}  |  Inflation: {nums[1]:g}%  |  {yrs:g} Years\n"
                f"FUTURE COST      : ₹ {fut_c:,.2f}\n"
                f"PURCHASING POWER : ₹ {pp:,.2f} (Today's Value)",
                self.c["cyan"],
            )

        # 15. COMPOUND INTEREST / EMI LOAN
        if ("compound" in q or "ci" in q.split()) and len(nums) >= 3:
            P, r_pct, t = nums[0], nums[1], nums[2]
            n = 12 if "month" in q else (4 if "quart" in q else (2 if "half" in q else 1))
            amt_ci = P * ((1 + (r_pct / 100.0) / n) ** (n * t))
            return (
                "COMPOUND INTEREST",
                f"Principal: ₹ {P:,.2f}  |  Rate: {r_pct:g}%  |  Time: {t:g}y  |  Freq: {n}/yr\n"
                f"COMPOUND INTEREST : ₹ {amt_ci - P:,.2f}\n"
                f"MATURITY AMOUNT   : ₹ {amt_ci:,.2f}",
                self.c["emerald"],
            )

        if ("emi" in q or "loan" in q) and len(nums) >= 3:
            P, ann_r, yrs = nums[0], nums[1], nums[2]
            if yrs > 0:
                r = ann_r / (12 * 100)
                n = int(yrs * 12)
                emi = P / n if r == 0 else P * r * ((1 + r) ** n) / (((1 + r) ** n) - 1)
                tot = emi * n
                return (
                    "EMI CALCULATOR",
                    f"Loan: ₹ {P:,.2f}  |  Interest: {ann_r:g}%  |  Tenure: {yrs:g} Years ({n}m)\n"
                    f"MONTHLY EMI    : ₹ {emi:,.2f}\n"
                    f"TOTAL INTEREST : ₹ {tot - P:,.2f}\n"
                    f"TOTAL PAYABLE  : ₹ {tot:,.2f}",
                    self.c["emerald"],
                )

        # 16. MILEAGE
        if ("mileage" in q or "kmpl" in q or "fuel" in q or ("km" in q and ("liter" in q or "litre" in q))) and len(nums) >= 2:
            dist, fuel = nums[0], nums[1]
            price = nums[2] if len(nums) >= 3 else 96.50
            if dist > 0 and fuel > 0:
                kmpl = dist / fuel
                cost = fuel * price
                return (
                    "MILEAGE CALCULATOR",
                    f"Distance: {dist:g} km  |  Fuel: {fuel:g} L  |  Price: ₹{price:g}/L\n"
                    f"MILEAGE       : {kmpl:.2f} km/L\n"
                    f"TOTAL COST    : ₹ {cost:,.2f}\n"
                    f"COST PER KM   : ₹ {cost / dist:.2f} / km",
                    self.c["cyan"],
                )

        # 17. HYDROSTATIC PRESSURE
        if ("density" in q or "depth" in q or "hydrostatic" in q) and len(nums) >= 2:
            rho, h = nums[0], nums[1]
            pa = rho * 9.80665 * h
            return (
                "HYDROSTATIC PRESSURE",
                f"Density ρ = {rho:g} kg/m³  |  Depth h = {h:g} m\n"
                f"PRESSURE : {pa:,.2f} Pa  |  {pa / 1e5:.4f} Bar  |  {pa / 6894.757:.3f} PSI",
                self.c["cyan"],
            )

        # 18. CURRENCY CONVERSION
        curr_aliases = {
            "inr": "INR (₹)", "rupee": "INR (₹)", "rupees": "INR (₹)", "rs": "INR (₹)", "₹": "INR (₹)",
            "usd": "USD ($)", "dollar": "USD ($)", "dollars": "USD ($)", "$": "USD ($)",
            "eur": "EUR (€)", "euro": "EUR (€)", "€": "EUR (€)",
            "gbp": "GBP (£)", "pound": "GBP (£)", "£": "GBP (£)",
            "aed": "AED (د.إ)", "dirham": "AED (د.إ)",
            "jpy": "JPY (¥)", "yen": "JPY (¥)", "¥": "JPY (¥)",
            "cad": "CAD (C$)", "aud": "AUD (A$)",
        }
        found_curr = [curr_aliases[k] for k in curr_aliases if re.search(rf"(?<![a-z]){re.escape(k)}(?![a-z])", q)]
        if len(found_curr) >= 2 and len(nums) >= 1:
            amt = nums[0]
            c1, c2 = found_curr[0], found_curr[1]
            conv = (amt / self.fx_rates[c1]) * self.fx_rates[c2]
            return "CURRENCY CONVERTER", f"{amt:,.2f} {c1}  =  {conv:,.4f} {c2}", self.c["cyan"]

        # 19. TEMPERATURE / UNIT CONVERSION
        if any(t in q for t in ["celsius", "fahrenheit", "kelvin", "°c", "°f"]) and len(nums) >= 1:
            val = nums[0]
            if "fahrenheit" in q or "°f" in q:
                c = (val - 32) * 5 / 9
                return "TEMPERATURE", f"{val:g} °F  =  {c:.2f} °C  |  {c + 273.15:.2f} K", self.c["emerald"]
            if "kelvin" in q:
                c = val - 273.15
                return "TEMPERATURE", f"{val:g} K  =  {c:.2f} °C  |  {(c * 9 / 5) + 32:.2f} °F", self.c["emerald"]
            return "TEMPERATURE", f"{val:g} °C  =  {(val * 9 / 5) + 32:.2f} °F  |  {val + 273.15:.2f} K", self.c["emerald"]

        unit_aliases = {
            "km": ("Length", "Kilometer (km)"), "kilometer": ("Length", "Kilometer (km)"), "kilometers": ("Length", "Kilometer (km)"),
            "meter": ("Length", "Meter (m)"), "meters": ("Length", "Meter (m)"), "m": ("Length", "Meter (m)"),
            "cm": ("Length", "Centimeter (cm)"), "mile": ("Length", "Mile (mi)"), "miles": ("Length", "Mile (mi)"),
            "ft": ("Length", "Foot (ft)"), "feet": ("Length", "Foot (ft)"), "inch": ("Length", "Inch (in)"), "inches": ("Length", "Inch (in)"),
            "kg": ("Mass", "Kilogram (kg)"), "gram": ("Mass", "Gram (g)"), "g": ("Mass", "Gram (g)"),
            "mg": ("Mass", "Milligram (mg)"), "lb": ("Mass", "Pound (lb)"), "lbs": ("Mass", "Pound (lb)"), "pound": ("Mass", "Pound (lb)"),
            "oz": ("Mass", "Ounce (oz)"), "tonne": ("Mass", "Tonne (t)"),
            "km/h": ("Speed", "km/h"), "kmph": ("Speed", "km/h"), "mph": ("Speed", "mph"), "m/s": ("Speed", "m/s"), "knots": ("Speed", "Knots"),
            "kb": ("Data", "KB"), "mb": ("Data", "MB"), "gb": ("Data", "GB"), "tb": ("Data", "TB"), "byte": ("Data", "Byte (B)"),
            "psi": ("Pressure", "PSI (lbf/in²)"), "bar": ("Pressure", "Bar"), "kpa": ("Pressure", "Kilopascal (kPa)"),
            "pa": ("Pressure", "Pascal (Pa)"), "atm": ("Pressure", "Atmosphere (atm)"), "mmhg": ("Pressure", "mmHg (Torr)"),
        }
        tokens = re.findall(r"[a-zA-Z/]+", q)
        matched_units = [unit_aliases[t] for t in tokens if t in unit_aliases]
        if len(matched_units) >= 2 and matched_units[0][0] == matched_units[1][0] and len(nums) >= 1:
            cat = matched_units[0][0]
            u1, u2 = matched_units[0][1], matched_units[1][1]
            val = nums[0]
            table = self.p_factors if cat == "Pressure" else self.unit_data[cat]
            res = (val * table[u1]) / table[u2]
            return f"{cat.upper()} CONVERTER", f"{val:g} {u1}  =  {res:.6g} {u2}", self.c["emerald"]

        # 20. NUMBER BASE CONVERSION
        if any(b in q for b in ["binary", "hex", "octal", "decimal", "to bin", "to hex", "to oct"]) and len(nums) >= 1:
            ival = int(abs(nums[0]))
            return (
                "PROGRAMMER BASE",
                f"DEC : {ival}\nHEX : {hex(ival)[2:].upper()}\nOCT : {oct(ival)[2:]}\nBIN : {bin(ival)[2:]}",
                self.c["cyan"],
            )

        # 21. QUADRATIC EQUATION
        if "x^2" in q or "x²" in q or "quadratic" in q:
            if "quadratic" in q and len(nums) >= 3:
                a, b, c = nums[0], nums[1], nums[2]
            else:
                norm = raw.replace(" ", "").replace("²", "^2").replace("−", "-")
                lhs = norm.split("=")[0]
                m_a = re.search(r"([+-]?\d*(?:\.\d+)?)x\^2", lhs)
                m_b = re.search(r"([+-]?\d*(?:\.\d+)?)x(?!\^)", lhs)
                rem = re.sub(r"[+-]?\d*(?:\.\d+)?x\^2", "", lhs)
                rem = re.sub(r"[+-]?\d*(?:\.\d+)?x", "", rem)

                def _coef(m):
                    if not m:
                        return 0.0
                    s = m.group(1)
                    if s in ("", "+"):
                        return 1.0
                    if s == "-":
                        return -1.0
                    return float(s)

                a = _coef(m_a)
                b = _coef(m_b)
                c = float(rem) if rem else 0.0

            if a != 0:
                d = b * b - 4 * a * c
                if d > 0:
                    r1 = (-b + math.sqrt(d)) / (2 * a)
                    r2 = (-b - math.sqrt(d)) / (2 * a)
                    return "QUADRATIC SOLVER", f"Equation: {a:g}x² + {b:g}x + {c:g} = 0\nREAL ROOTS (Δ={d:.2f}) : x₁ = {r1:.4f},  x₂ = {r2:.4f}", self.c["emerald"]
                elif d == 0:
                    return "QUADRATIC SOLVER", f"Equation: {a:g}x² + {b:g}x + {c:g} = 0\nEQUAL ROOTS : x₁ = x₂ = {-b / (2 * a):.4f}", self.c["cyan"]
                else:
                    return "QUADRATIC SOLVER", f"Equation: {a:g}x² + {b:g}x + {c:g} = 0\nCOMPLEX ROOTS : {-b / (2 * a):.3f} ± {math.sqrt(-d) / (2 * a):.3f}i", self.c["amber"]

        # 22. PERCENTAGE EXPRESSIONS
        m_pct = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:of|ka)\s*(\d+(?:\.\d+)?)", q)
        if m_pct:
            p, base = float(m_pct.group(1)), float(m_pct.group(2))
            val = (p / 100.0) * base
            return "PERCENTAGE", f"{p:g}% of {base:g}  =  {val:,.4f}", self.c["cyan"]

        # 23. DIRECT ARITHMETIC / SCIENTIFIC EXPRESSION
        expr_candidate = re.sub(
            r"^(?:what is|calculate|compute|solve|evaluate|find|kitna hoga|batao)\s+",
            "", raw, flags=re.IGNORECASE
        ).strip().rstrip("?=")
        try:
            res = self._safe_eval_math(expr_candidate)
            if isinstance(res, (int, float)):
                if isinstance(res, float):
                    res = round(res, 10)
                    if res.is_integer():
                        res = int(res)
                return "SCIENTIFIC MATH", f"Expression : {expr_candidate}\nRESULT     : {res}", self.c["cyan"]
        except Exception:
            pass

        return (
            "NOT RECOGNIZED",
            "Question format samajh nahi aaya. Upar diye gaye SAMPLE buttons mein se ek try karein\n"
            "(jaise: '500000 loan at 8.5% for 5 years emi', '10000 + 18% gst', '1000 inr to usd', ya '25 * 48 + sqrt(144)').",
            self.c["amber"],
        )

    # =========================================================================
    # GLOBAL KEYBOARD ROUTER
    # =========================================================================
    def _bind_keys(self):
        self.root.bind("<Key>", self._handle_keypress)

    def _handle_keypress(self, event):
        if isinstance(event.widget, (tk.Entry, tk.Text, ttk.Combobox)):
            return
        if self.active_tab == "SCIENTIFIC":
            ch = event.char
            if ch in "0123456789+-*/().%^":
                self._on_calc_press(ch)
            elif event.keysym == "Return":
                self._on_calc_press("=")
            elif event.keysym == "BackSpace":
                self._on_calc_press("DEL")
            elif event.keysym == "Escape":
                self._on_calc_press("AC")
        elif self.active_tab == "PROGRAMMER":
            ch = event.char.upper()
            if ch in self._allowed_chars_for_base(self.prog_base):
                self.prog_input_ent.focus_set()
                self.prog_input_ent.insert(tk.END, ch)
                self._on_prog_typed()
            elif event.keysym == "BackSpace":
                self.prog_input_ent.focus_set()
                cur = self.prog_input_var.get()
                self.prog_input_var.set(cur[:-1])
                self._on_prog_typed()
            elif event.keysym == "Escape":
                self._clear_prog_input()


if __name__ == "__main__":
    enable_high_dpi()
    root = tk.Tk()
    app = OmniHudCalculator(root)
    root.mainloop()