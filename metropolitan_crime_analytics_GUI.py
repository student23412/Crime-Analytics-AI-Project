import os
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

APP_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_FOLDER, "crime_data.csv")

# -------------------- Theme --------------------
BG = "#0f172a"
SIDEBAR = "#111827"
CARD = "#1e293b"
CARD2 = "#243244"
TEXT = "#f8fafc"
MUTED = "#94a3b8"
ACCENT = "#38bdf8"
ACCENT2 = "#22c55e"
BORDER = "#334155"

SUPPORTED_CATEGORIES = [
    "IPC Crimes", "SLL Crimes", "Violent Crimes", "Crimes Against Women",
    "Crimes Against Children", "Cyber Crime", "Economic Offences", "Murder",
    "Attempt to Murder", "Kidnapping & Abduction", "Rape", "Theft", "Robbery",
    "Burglary", "Motor Vehicle Theft", "Cheating", "Criminal Breach of Trust",
    "Dowry Deaths", "Assault on Women", "Sexual Harassment",
    "Cruelty by Husband/Relatives", "Crime Against Senior Citizens",
    "Crime Against SCs", "Crime Against STs"
]

def load_data():
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(
            f"crime_data.csv was not found.\n\nPut crime_data.csv in:\n{APP_FOLDER}"
        )
    df = pd.read_csv(DATA_FILE)
    required = {"City", "Year", "Crime_Category", "Cases"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing))}")
    df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
    df["Cases"] = pd.to_numeric(df["Cases"], errors="coerce").fillna(0)
    df["City"] = df["City"].astype(str)
    df["Crime_Category"] = df["Crime_Category"].astype(str)
    return df.dropna(subset=["Year"]).copy()

class CrimeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Metropolitan Crime Analytics")
        self.root.geometry("1480x900")
        self.root.minsize(1180, 760)
        self.root.configure(bg=BG)

        try:
            self.df = load_data()
        except Exception as e:
            messagebox.showerror("Data Error", str(e))
            self.df = pd.DataFrame(columns=["City","Year","Crime_Category","Cases"])

        self.current_page = None
        self.setup_style()
        self.build_shell()
        self.show_dashboard()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=CARD2, background=CARD2,
                        foreground=TEXT, arrowcolor=TEXT, bordercolor=BORDER)
        style.map("TCombobox", fieldbackground=[("readonly", CARD2)],
                  foreground=[("readonly", TEXT)])
        style.configure("Treeview", background=CARD, fieldbackground=CARD,
                        foreground=TEXT, rowheight=30, bordercolor=BORDER)
        style.configure("Treeview.Heading", background=CARD2, foreground=TEXT,
                        font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#164e63")],
                  foreground=[("selected", TEXT)])

    def build_shell(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=250)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo = tk.Frame(self.sidebar, bg=SIDEBAR)
        logo.pack(fill="x", padx=22, pady=(25, 20))
        tk.Label(logo, text="CRIME", bg=SIDEBAR, fg=ACCENT,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(logo, text="ANALYTICS", bg=SIDEBAR, fg=TEXT,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(logo, text="Metropolitan Intelligence", bg=SIDEBAR,
                 fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(4,0))

        self.nav_buttons = {}
        nav = [
            ("Dashboard", self.show_dashboard),
            ("Compare Cities", self.show_compare),
            ("Trends", self.show_trends),
            ("Crime Categories", self.show_categories),
            ("Rankings", self.show_rankings),
            ("Data Explorer", self.show_explorer),
            ("City-Year Reports", self.show_reports),
            ("AI Action Planner", self.show_ai_planner),
            ("Add Crime Data", self.show_add_data),
            ("About & Sources", self.show_about),
        ]
        for name, command in nav:
            b = tk.Button(self.sidebar, text="  " + name, command=command,
                          anchor="w", bd=0, relief="flat", bg=SIDEBAR,
                          fg=MUTED, activebackground=CARD2, activeforeground=TEXT,
                          font=("Segoe UI", 11), padx=18, pady=12, cursor="hand2")
            b.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[name] = b

        bottom = tk.Frame(self.sidebar, bg=SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=20, pady=20)
        tk.Label(bottom, text="DATA STATUS", bg=SIDEBAR, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        cats = self.df["Crime_Category"].nunique() if not self.df.empty else 0
        years = self.df["Year"].nunique() if not self.df.empty else 0
        tk.Label(bottom, text=f"{len(self.df):,} records  •  {years} years  •  {cats} categories",
                 bg=SIDEBAR, fg=TEXT, font=("Segoe UI", 9)).pack(anchor="w", pady=(4,0))

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="right", fill="both", expand=True)

    def clear(self):
        for w in self.main.winfo_children():
            w.destroy()

    def activate(self, name):
        for n, b in self.nav_buttons.items():
            b.configure(bg=CARD2 if n == name else SIDEBAR,
                        fg=TEXT if n == name else MUTED)

    def header(self, title, subtitle, page):
        self.activate(page)
        top = tk.Frame(self.main, bg=BG)
        top.pack(fill="x", padx=30, pady=(25, 18))
        tk.Label(top, text=title, bg=BG, fg=TEXT,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(top, text=subtitle, bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(4,0))

    def card(self, parent, title, value, subtitle="", width=None):
        f = tk.Frame(parent, bg=CARD, highlightthickness=1,
                     highlightbackground=BORDER)
        f.pack(side="left", fill="both", expand=True, padx=6)
        tk.Label(f, text=title.upper(), bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(15,2))
        tk.Label(f, text=value, bg=CARD, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=18)
        if subtitle:
            tk.Label(f, text=subtitle, bg=CARD, fg=ACCENT,
                     font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(2,15))
        else:
            tk.Label(f, text="", bg=CARD).pack(pady=7)
        return f

    def filters(self, parent, fields):
        bar = tk.Frame(parent, bg=CARD, highlightthickness=1,
                       highlightbackground=BORDER)
        bar.pack(fill="x", pady=(0,15))
        vars_ = {}
        for label, values, default in fields:
            box = tk.Frame(bar, bg=CARD)
            box.pack(side="left", padx=12, pady=12)
            tk.Label(box, text=label, bg=CARD, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            var = tk.StringVar(value=default)
            cb = ttk.Combobox(box, textvariable=var, values=values,
                              state="readonly", width=20)
            cb.pack(pady=(4,0))
            vars_[label] = var
        return bar, vars_

    def chart_frame(self, parent):
        f = tk.Frame(parent, bg=CARD, highlightthickness=1,
                     highlightbackground=BORDER)
        f.pack(fill="both", expand=True)
        return f

    def draw(self, parent, fig):
        for w in parent.winfo_children():
            w.destroy()
        fig.patch.set_facecolor(CARD)
        for ax in fig.axes:
            ax.set_facecolor(CARD)
            ax.tick_params(colors=TEXT, labelsize=9)
            ax.xaxis.label.set_color(MUTED)
            ax.yaxis.label.set_color(MUTED)
            ax.title.set_color(TEXT)
            for spine in ax.spines.values():
                spine.set_color(BORDER)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)
        plt.close(fig)

    def show_dashboard(self):
        self.clear()
        self.header("Dashboard", "A clean overview of metropolitan crime statistics.", "Dashboard")

        years = ["All"] + [str(int(x)) for x in sorted(self.df.Year.unique(), reverse=True)]
        cities = ["All"] + sorted(self.df.City.unique())
        cats = ["All"] + sorted(self.df.Crime_Category.unique())
        bar, v = self.filters(self.main, [
            ("YEAR", years, "All"), ("CITY", cities, "All"), ("CATEGORY", cats, "All")
        ])

        cards = tk.Frame(self.main, bg=BG)
        cards.pack(fill="x", pady=(0, 15))
        total = self.df.Cases.sum()
        highest = self.df.groupby("City")["Cases"].sum().idxmax() if not self.df.empty else "—"
        self.card(cards, "Total Cases", f"{total:,.0f}", "Current dataset")
        self.card(cards, "Cities", f"{self.df.City.nunique():,}", "Metropolitan areas")
        self.card(cards, "Years", f"{self.df.Year.nunique():,}", "Years covered")
        self.card(cards, "Highest Total", highest, "Across selected data")

        chart = self.chart_frame(self.main)
        def update(*args):
            d = self.filtered(v)
            grouped = d.groupby("City")["Cases"].sum().sort_values(ascending=False).head(12)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.bar(grouped.index, grouped.values)
            ax.set_title("Top Metropolitan Cities by Recorded Cases", fontsize=14, fontweight="bold")
            ax.set_ylabel("Cases")
            ax.tick_params(axis="x", rotation=35)
            fig.tight_layout()
            self.draw(chart, fig)
        for var in v.values():
            var.trace_add("write", update)
        update()

    def filtered(self, vars_):
        d = self.df.copy()
        if "YEAR" in vars_ and vars_["YEAR"].get() != "All":
            d = d[d.Year == int(vars_["YEAR"].get())]
        if "CITY" in vars_ and vars_["CITY"].get() != "All":
            d = d[d.City == vars_["CITY"].get()]
        if "CATEGORY" in vars_ and vars_["CATEGORY"].get() != "All":
            d = d[d.Crime_Category == vars_["CATEGORY"].get()]
        return d

    def show_compare(self):
        self.clear()
        self.header("Compare Cities", "Put two metropolitan cities head-to-head.", "Compare Cities")
        cities = sorted(self.df.City.unique())
        years = ["All"] + [str(int(x)) for x in sorted(self.df.Year.unique(), reverse=True)]
        _, v = self.filters(self.main, [
            ("CITY A", cities, cities[0] if cities else ""),
            ("CITY B", cities, cities[1] if len(cities)>1 else (cities[0] if cities else "")),
            ("YEAR", years, "All")
        ])
        stats = tk.Frame(self.main, bg=BG)
        stats.pack(fill="x", pady=(0,15))
        chart = self.chart_frame(self.main)

        def update(*args):
            a, b = v["CITY A"].get(), v["CITY B"].get()
            d = self.df.copy()
            if v["YEAR"].get() != "All":
                d = d[d.Year == int(v["YEAR"].get())]
            av = d[d.City == a].Cases.sum()
            bv = d[d.City == b].Cases.sum()
            for w in stats.winfo_children(): w.destroy()
            self.card(stats, a, f"{av:,.0f}", "Recorded cases")
            self.card(stats, b, f"{bv:,.0f}", "Recorded cases")
            self.card(stats, "Difference", f"{abs(av-bv):,.0f}", "Absolute difference")
            if v["YEAR"].get() == "All":
                aa = self.df[self.df.City == a].groupby("Year").Cases.sum()
                bb = self.df[self.df.City == b].groupby("Year").Cases.sum()
                years2 = sorted(set(aa.index) | set(bb.index))
                fig, ax = plt.subplots(figsize=(10,5))
                ax.plot(years2, [aa.get(y,0) for y in years2], marker="o", label=a)
                ax.plot(years2, [bb.get(y,0) for y in years2], marker="o", label=b)
                ax.set_title("Year-by-Year Comparison", fontsize=14, fontweight="bold")
                ax.set_xlabel("Year"); ax.set_ylabel("Cases")
                ax.legend()
            else:
                fig, ax = plt.subplots(figsize=(9,5))
                ax.bar([a,b], [av,bv])
                ax.set_ylabel("Cases")
                ax.set_title(f"Comparison for {v['YEAR'].get()}", fontsize=14, fontweight="bold")
            fig.tight_layout()
            self.draw(chart, fig)
        for var in v.values(): var.trace_add("write", update)
        update()

    def show_trends(self):
        self.clear()
        self.header("Crime Trends", "See how recorded cases change over time.", "Trends")
        cities = sorted(self.df.City.unique())
        _, v = self.filters(self.main, [("CITY", cities, cities[0] if cities else "")])
        chart = self.chart_frame(self.main)
        def update(*args):
            city = v["CITY"].get()
            d = self.df[self.df.City == city].groupby("Year").Cases.sum()
            fig, ax = plt.subplots(figsize=(10,5))
            ax.plot(d.index, d.values, marker="o", linewidth=2)
            ax.fill_between(d.index, d.values, alpha=0.12)
            ax.set_title(f"Recorded Crime Trend — {city}", fontsize=14, fontweight="bold")
            ax.set_xlabel("Year"); ax.set_ylabel("Cases")
            ax.grid(alpha=.15)
            fig.tight_layout()
            self.draw(chart, fig)
        v["CITY"].trace_add("write", update)
        update()

    def show_categories(self):
        self.clear()
        self.header("Crime Categories", "Explore the categories that actually exist in the loaded dataset.", "Crime Categories")
        cats = sorted(self.df.Crime_Category.unique())
        years = ["All"] + [str(int(x)) for x in sorted(self.df.Year.unique(), reverse=True)]
        _, v = self.filters(self.main, [("CATEGORY", cats, cats[0] if cats else ""),
                                        ("YEAR", years, "All")])
        chart = self.chart_frame(self.main)
        def update(*args):
            d = self.df.copy()
            if v["YEAR"].get() != "All": d = d[d.Year == int(v["YEAR"].get())]
            # Show cities for selected category, or all categories when only one exists.
            cat = v["CATEGORY"].get()
            d = d[d.Crime_Category == cat]
            g = d.groupby("City").Cases.sum().sort_values(ascending=False).head(15)
            fig, ax = plt.subplots(figsize=(10,5))
            ax.barh(g.index[::-1], g.values[::-1])
            ax.set_title(f"{cat} — City Breakdown", fontsize=14, fontweight="bold")
            ax.set_xlabel("Cases")
            fig.tight_layout()
            self.draw(chart, fig)
        for var in v.values(): var.trace_add("write", update)
        update()

    def show_rankings(self):
        self.clear()
        self.header("City Rankings", "Rank metropolitan cities by recorded cases.", "Rankings")
        years = [str(int(x)) for x in sorted(self.df.Year.unique(), reverse=True)]
        _, v = self.filters(self.main, [("YEAR", years, years[0] if years else "")])
        chart = self.chart_frame(self.main)
        def update(*args):
            d = self.df[self.df.Year == int(v["YEAR"].get())]
            g = d.groupby("City").Cases.sum().sort_values(ascending=True)
            fig, ax = plt.subplots(figsize=(10,6))
            ax.barh(g.index, g.values)
            ax.set_title(f"Metropolitan Crime Ranking — {v['YEAR'].get()}",
                         fontsize=14, fontweight="bold")
            ax.set_xlabel("Cases")
            fig.tight_layout()
            self.draw(chart, fig)
        v["YEAR"].trace_add("write", update)
        update()

    def show_explorer(self):
        self.clear()
        self.header("Data Explorer", "Search, inspect and sort the loaded crime dataset.", "Data Explorer")
        top = tk.Frame(self.main, bg=BG)
        top.pack(fill="x", pady=(0,12))
        tk.Label(top, text="Search", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        search = tk.StringVar()
        entry = tk.Entry(top, textvariable=search, bg=CARD2, fg=TEXT,
                         insertbackground=TEXT, relief="flat", width=35)
        entry.pack(side="left", padx=10, ipady=7)

        wrap = tk.Frame(self.main, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        wrap.pack(fill="both", expand=True)
        cols = list(self.df.columns)
        tree = ttk.Treeview(wrap, columns=cols, show="headings")
        vs = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        hs = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        tree.pack(side="left", fill="both", expand=True)
        vs.pack(side="right", fill="y")
        hs.pack(side="bottom", fill="x")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=150, anchor="center")
        def refresh(*args):
            q = search.get().lower()
            for i in tree.get_children(): tree.delete(i)
            d = self.df if not q else self.df[
                self.df.astype(str).apply(lambda row: row.str.lower().str.contains(q).any(), axis=1)
            ]
            for _, r in d.head(1000).iterrows():
                tree.insert("", "end", values=list(r))
        search.trace_add("write", refresh)
        refresh()

    def show_add_data(self):
        self.clear()
        self.header(
            "Add Crime Data",
            "Import real NCRB/official CSV files and merge them into the project safely.",
            "Add Crime Data"
        )

        outer = tk.Frame(self.main, bg=BG)
        outer.pack(fill="both", expand=True)

        # Instructions card
        info = tk.Frame(outer, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER)
        info.pack(fill="x", pady=(0, 14))

        instructions = (
            "SUPPORTED CSV FORMAT\n"
            "Your file should contain these columns:\n"
            "City, Year, Crime_Category, Cases\n\n"
            "Examples of Crime_Category values:\n"
            "Murder • Rape • Theft • Robbery • Cyber Crime • Crimes Against Women • "
            "Crimes Against Children • Economic Offences • SLL Crimes • Violent Crimes\n\n"
            "The app does NOT invent missing figures. Imported rows are added only when "
            "they contain valid city/year/category/case data."
        )
        tk.Label(info, text=instructions, justify="left", anchor="w",
                 bg=CARD, fg=TEXT, font=("Segoe UI", 10),
                 padx=22, pady=18).pack(fill="x")

        controls = tk.Frame(outer, bg=BG)
        controls.pack(fill="x", pady=(0, 14))

        status = tk.StringVar(value="No file selected.")
        selected_path = tk.StringVar(value="")

        def choose_file():
            from tkinter import filedialog
            filename = filedialog.askopenfilename(
                title="Choose official crime CSV",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if filename:
                selected_path.set(filename)
                status.set("Selected: " + os.path.basename(filename))

        def import_file():
            filename = selected_path.get()
            if not filename:
                messagebox.showwarning("No file", "Choose a CSV file first.")
                return

            try:
                incoming = pd.read_csv(filename)
                required = {"City", "Year", "Crime_Category", "Cases"}
                missing = required - set(incoming.columns)
                if missing:
                    raise ValueError(
                        "Missing required columns: " + ", ".join(sorted(missing))
                    )

                incoming = incoming[["City", "Year", "Crime_Category", "Cases"]].copy()
                incoming["City"] = incoming["City"].astype(str).str.strip()
                incoming["Crime_Category"] = incoming["Crime_Category"].astype(str).str.strip()
                incoming["Year"] = pd.to_numeric(incoming["Year"], errors="coerce")
                incoming["Cases"] = pd.to_numeric(incoming["Cases"], errors="coerce")
                incoming = incoming.dropna(subset=["Year", "Cases"])
                incoming = incoming[incoming["City"].ne("") & incoming["Crime_Category"].ne("")]

                if incoming.empty:
                    raise ValueError("The selected file has no valid crime records.")

                # Keep optional source information if present.
                if "Source" in pd.read_csv(filename, nrows=1).columns:
                    src = pd.read_csv(filename, usecols=["Source"])
                    incoming["Source"] = src.iloc[:, 0].astype(str).values
                else:
                    incoming["Source"] = "Imported official dataset"

                existing = self.df.copy()
                if "Source" not in existing.columns:
                    existing["Source"] = "Existing dataset"

                # Merge exact duplicate observations instead of blindly duplicating them.
                combined = pd.concat([existing, incoming], ignore_index=True)
                key = ["City", "Year", "Crime_Category"]
                combined = combined.drop_duplicates(subset=key, keep="last")
                combined = combined.sort_values(["Year", "City", "Crime_Category"])

                combined.to_csv(DATA_FILE, index=False)
                self.df = combined

                cats = self.df["Crime_Category"].nunique()
                cities = self.df["City"].nunique()
                years = self.df["Year"].nunique()
                status.set(
                    f"Imported {len(incoming):,} rows • "
                    f"{cats} categories • {cities} cities • {years} years"
                )

                # Refresh the sidebar status and return to dashboard.
                for w in self.sidebar.winfo_children():
                    pass
                messagebox.showinfo(
                    "Import successful",
                    f"Added/updated {len(incoming):,} records.\\n\\n"
                    f"Categories now: {cats}\\n"
                    f"Cities now: {cities}\\n"
                    f"Years now: {years}"
                )
                self.show_dashboard()

            except Exception as e:
                messagebox.showerror("Import failed", str(e))

        tk.Button(
            controls, text="＋ Choose CSV", command=choose_file,
            bg=ACCENT, fg="#06202b", bd=0, relief="flat",
            font=("Segoe UI", 10, "bold"), padx=18, pady=10,
            cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            controls, text="Import & Merge", command=import_file,
            bg=ACCENT2, fg="#052e16", bd=0, relief="flat",
            font=("Segoe UI", 10, "bold"), padx=18, pady=10,
            cursor="hand2"
        ).pack(side="left")

        tk.Label(
            controls, textvariable=status, bg=BG, fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(side="left", padx=18)

        # Preview area
        preview = tk.Frame(outer, bg=CARD, highlightthickness=1,
                           highlightbackground=BORDER)
        preview.pack(fill="both", expand=True)

        tk.Label(preview, text="CATEGORY COVERAGE",
                 bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")
                 ).pack(anchor="w", padx=20, pady=(18, 8))

        category_text = tk.Text(
            preview, bg=CARD, fg=MUTED, insertbackground=TEXT,
            relief="flat", wrap="word", font=("Segoe UI", 10)
        )
        category_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        category_text.insert(
            "1.0",
            "Current categories in your dataset:\\n\\n" +
            "\\n".join("• " + c for c in sorted(self.df.Crime_Category.unique())) +
            "\\n\\nTo add more categories, import official CSV data using the button above."
        )
        category_text.configure(state="disabled")


    def build_city_year_report(self, city, year):
        """Create an explainable, descriptive data-science report for one city-year."""
        d = self.df[(self.df.City == city) & (self.df.Year == year)].copy()
        if d.empty:
            return f"No records found for {city} in {year}."

        d["Cases"] = pd.to_numeric(d["Cases"], errors="coerce").fillna(0)
        # Aggregate duplicate category rows before calculating shares/ranks.
        cats = d.groupby("Crime_Category")["Cases"].sum().sort_values(ascending=False)
        total = float(cats.sum())
        available_years = sorted(self.df[self.df.City == city].Year.dropna().astype(int).unique())
        previous_year = year - 1
        prev = self.df[(self.df.City == city) & (self.df.Year == previous_year)]
        prev_total = (pd.to_numeric(prev["Cases"], errors="coerce").fillna(0).sum()
                      if not prev.empty else None)

        # Compare with the most recent three earlier years that actually exist.
        earlier = [y for y in available_years if y < year][-3:]
        historical = []
        for y in earlier:
            block = self.df[(self.df.City == city) & (self.df.Year == y)]
            historical.append(float(pd.to_numeric(block["Cases"], errors="coerce").fillna(0).sum()))
        hist_avg = sum(historical) / len(historical) if historical else None

        def pct_change(current, baseline):
            if baseline is None or baseline == 0:
                return None
            return (current - baseline) / baseline * 100

        def trend_text(change):
            if change is None:
                return "Not available (missing or zero comparison baseline)"
            direction = "increased" if change > 0 else "decreased" if change < 0 else "was unchanged"
            return f"{direction} by {abs(change):.1f}%"

        yoy = pct_change(total, prev_total)
        vs_avg = pct_change(total, hist_avg)
        top_lines = []
        for category, count in cats.head(5).items():
            share = (count / total * 100) if total else 0
            top_lines.append(f"  • {category}: {count:,.0f} cases ({share:.1f}% of recorded total)")

        # Category-level largest absolute year-on-year movements, where comparable.
        category_changes = []
        if not prev.empty:
            prev_cats = prev.groupby("Crime_Category")["Cases"].sum()
            for category in sorted(set(cats.index) | set(prev_cats.index)):
                now = float(cats.get(category, 0))
                before = float(prev_cats.get(category, 0))
                category_changes.append((abs(now-before), category, now-before, now, before))
            category_changes.sort(reverse=True)
        movement_lines = [
            f"  • {name}: {'+' if delta > 0 else ''}{delta:,.0f} cases "
            f"(from {before:,.0f} to {now:,.0f})"
            for _, name, delta, now, before in category_changes[:5]
        ]

        coverage = len(cats)
        lines = [
            f"METROPOLITAN CRIME ANALYTICS — CITY-YEAR REPORT",
            f"City: {city}    |    Year: {year}",
            "=" * 68,
            "",
            "1. EXECUTIVE SUMMARY",
            f"Recorded cases represented in this dataset: {total:,.0f}",
            f"Year-on-year: {trend_text(yoy)}" +
                (f" versus {previous_year} ({prev_total:,.0f} cases)." if prev_total is not None else "."),
            f"Compared with the average of the {len(historical)} available previous year(s): "
                f"{trend_text(vs_avg)}" +
                (f" (historical average {hist_avg:,.0f})." if hist_avg is not None else "."),
            "",
            "2. CATEGORY PROFILE — TOP FIVE",
            *(top_lines or ["  No category totals available."]),
            "",
            "3. LARGEST CATEGORY MOVEMENTS VS PREVIOUS YEAR",
            *(movement_lines if movement_lines else [
                f"  Not available: no records for {previous_year}."
            ]),
            "",
            "4. DATA COVERAGE",
            f"Categories represented for {city} in {year}: {coverage}",
            f"Years available for this city: {', '.join(map(str, available_years))}",
            "",
            "5. INTERPRETATION & LIMITATIONS",
            "• These are descriptive trends in the supplied dataset, not predictions or proof of causation.",
            "• Recorded cases are not the same as actual crime incidence; reporting and registration can change.",
            "• Population is not included in this calculation, so figures are counts, not per-capita crime rates.",
            "• Missing categories/years can make comparisons incomplete. A zero may mean no recorded row, not necessarily zero incidents.",
            "• The three-year comparison uses only earlier years present in this dataset.",
            "",
            "6. METHODOLOGY",
            "Rows were grouped by crime category; duplicate category rows were summed.",
            "Totals, category shares, year-on-year percentage change, and comparison with up to three",
            "available preceding years were calculated using pandas. No predictive model was fitted.",
            "",
            "Source: crime_data.csv loaded by this application."
        ]
        return "\n".join(lines)

    def _section_banner(self, parent, eyebrow, title, description, accent=ACCENT):
        """Reusable polished page banner."""
        banner = tk.Frame(parent, bg=CARD2, highlightthickness=1,
                          highlightbackground=BORDER)
        banner.pack(fill="x", padx=30, pady=(0, 14))
        tk.Frame(banner, bg=accent, width=5).pack(side="left", fill="y")
        content = tk.Frame(banner, bg=CARD2)
        content.pack(side="left", fill="both", expand=True, padx=18, pady=14)
        tk.Label(content, text=eyebrow.upper(), bg=CARD2, fg=accent,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(content, text=title, bg=CARD2, fg=TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(3, 2))
        tk.Label(content, text=description, bg=CARD2, fg=MUTED,
                 font=("Segoe UI", 9), justify="left", wraplength=1000).pack(anchor="w")
        return banner

    def _document_view(self, parent, font_size=12):
        """A readable, scrollable report surface with hierarchy and spacing."""
        outer = tk.Frame(parent, bg=CARD, highlightthickness=1,
                         highlightbackground=BORDER)
        text = tk.Text(outer, wrap="word", bg=CARD, fg=TEXT,
                       insertbackground=TEXT, relief="flat", bd=0,
                       font=("Segoe UI", font_size), padx=28, pady=24,
                       spacing1=4, spacing3=8, selectbackground="#164e63", state="normal")
        scroll = ttk.Scrollbar(outer, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        text.tag_configure("doc_title", font=("Segoe UI", 18, "bold"), foreground=ACCENT, spacing1=4, spacing3=12)
        text.tag_configure("section", font=("Segoe UI", 13, "bold"), foreground="#7dd3fc", spacing1=16, spacing3=8)
        text.tag_configure("subhead", font=("Segoe UI", 12, "bold"), foreground="#86efac", spacing1=11, spacing3=3)
        text.tag_configure("muted", foreground=MUTED)
        text.tag_configure("bullet", lmargin1=16, lmargin2=30)
        text.tag_configure("rule", foreground=BORDER)
        return outer, text

    def _fill_document(self, widget, content):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        for line in content.splitlines():
            stripped = line.strip()
            if not stripped:
                widget.insert("end", "\n")
            elif stripped.startswith("METROPOLITAN CRIME") or stripped.startswith("AI-ASSISTED PUBLIC"):
                widget.insert("end", line + "\n", "doc_title")
            elif stripped[:1].isdigit() and ". " in stripped[:4]:
                widget.insert("end", line + "\n", "section")
            elif stripped.startswith("ACTION "):
                widget.insert("end", line + "\n", "subhead")
            elif stripped.startswith(("•", "- ")):
                widget.insert("end", line + "\n", "bullet")
            elif set(stripped) <= {"=", "-"}:
                widget.insert("end", line + "\n", "rule")
            elif stripped.startswith(("Source:", "ENGINE DESIGN:", "City:", "Success measure:")):
                widget.insert("end", line + "\n", "muted")
            else:
                widget.insert("end", line + "\n")
        widget.configure(state="disabled")
        widget.yview_moveto(0)

    def show_reports(self):
        self.clear()
        self.header("City-Year Reports", "A focused, evidence-led view of crime patterns for a selected metropolitan city and year.", "City-Year Reports")
        if self.df.empty:
            tk.Label(self.main, text="Load a valid crime_data.csv to generate reports.", bg=BG, fg=TEXT,
                     font=("Segoe UI", 12)).pack(padx=30, pady=30)
            return

        self._section_banner(self.main, "ANALYTICS STUDIO", "Understand the year. See the pattern.",
            "Choose a city and year to produce an executive summary, historical comparison, category profile and data-quality notes.")
        cities = sorted(self.df.City.dropna().unique().tolist())
        city_var = tk.StringVar(value=cities[0] if cities else "")
        city_years = sorted(self.df[self.df.City == city_var.get()].Year.dropna().astype(int).unique().tolist())
        year_var = tk.StringVar(value=str(city_years[-1]) if city_years else "")

        controls = tk.Frame(self.main, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        controls.pack(fill="x", padx=30, pady=(0, 12))
        left = tk.Frame(controls, bg=CARD); left.pack(side="left", padx=18, pady=13)
        tk.Label(left, text="REPORT PARAMETERS", bg=CARD, fg=ACCENT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 9))
        fields = tk.Frame(left, bg=CARD); fields.pack(anchor="w")
        tk.Label(fields, text="CITY", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0,column=0,sticky="w")
        tk.Label(fields, text="YEAR", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0,column=1,sticky="w",padx=(14,0))
        city_cb = ttk.Combobox(fields, textvariable=city_var, values=cities, state="readonly", width=25, font=("Segoe UI", 11))
        city_cb.grid(row=1,column=0,pady=(4,0),sticky="w")
        year_cb = ttk.Combobox(fields, textvariable=year_var, values=[str(y) for y in city_years], state="readonly", width=15, font=("Segoe UI", 11))
        year_cb.grid(row=1,column=1,padx=(14,0),pady=(4,0),sticky="w")
        actions = tk.Frame(controls, bg=CARD); actions.pack(side="right", padx=16, pady=22)
        report_state = {"text": ""}

        # Compact summary tiles make the report feel like an analytical workspace.
        stats = tk.Frame(self.main, bg=BG); stats.pack(fill="x", padx=24, pady=(0, 12))
        stat_labels = []
        for _ in range(4):
            tile = tk.Frame(stats, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
            tile.pack(side="left", fill="both", expand=True, padx=6)
            heading = tk.Label(tile, text="—", bg=CARD, fg=TEXT, font=("Segoe UI", 21, "bold"))
            heading.pack(anchor="w", padx=18, pady=(13, 2))
            caption = tk.Label(tile, text="Awaiting report", bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold"))
            caption.pack(anchor="w", padx=18, pady=(0, 13))
            stat_labels.append((heading, caption))

        report_outer, text_box = self._document_view(self.main, 12)
        report_outer.pack(fill="both", expand=True, padx=30, pady=(0, 18))

        def refresh_years(*_):
            available = sorted(self.df[self.df.City == city_var.get()].Year.dropna().astype(int).unique().tolist())
            year_cb.configure(values=[str(y) for y in available])
            year_var.set(str(available[-1]) if available else "")
        city_var.trace_add("write", refresh_years)

        def generate():
            if not city_var.get() or not year_var.get():
                return
            year = int(year_var.get())
            data = self.df[(self.df.City == city_var.get()) & (self.df.Year == year)]
            total = float(data.Cases.sum())
            category_count = data.Crime_Category.nunique()
            city_history = self.df[self.df.City == city_var.get()]
            prior_total = float(city_history[city_history.Year == year-1].Cases.sum()) if (city_history.Year == year-1).any() else None
            change = ((total-prior_total)/prior_total*100) if prior_total not in (None, 0) else None
            values = [(f"{total:,.0f}", "RECORDED CASES"), (str(category_count), "CATEGORIES COVERED"),
                      (f"{change:+.1f}%" if change is not None else "N/A", "VS PREVIOUS YEAR"),
                      (str(city_history.Year.nunique()), "YEARS IN DATASET")]
            for (value_label, caption_label), (value, caption) in zip(stat_labels, values):
                value_label.configure(text=value, fg=ACCENT if caption == "VS PREVIOUS YEAR" and change is not None and change > 0 else TEXT)
                caption_label.configure(text=caption)
            report = self.build_city_year_report(city_var.get(), year)
            report_state["text"] = report
            self._fill_document(text_box, report)

        def save_report():
            report = report_state["text"]
            if not report:
                messagebox.showinfo("Export report", "Generate a report first."); return
            from tkinter import filedialog
            safe_city = "".join(c if c.isalnum() or c in "-_" else "_" for c in city_var.get())
            path = filedialog.asksaveasfilename(title="Export city-year report", defaultextension=".txt",
                initialfile=f"{safe_city}_{year_var.get()}_crime_report.txt", filetypes=[("Text report", "*.txt")])
            if path:
                try:
                    with open(path, "w", encoding="utf-8") as f: f.write(report)
                    messagebox.showinfo("Export complete", f"Report saved to:\n{path}")
                except Exception as exc: messagebox.showerror("Export error", str(exc))

        tk.Button(actions, text="↻  Generate report", command=generate, bg=ACCENT, fg="#06202b", bd=0,
                  padx=16, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=6)
        tk.Button(actions, text="↓  Export TXT", command=save_report, bg=CARD2, fg=TEXT, bd=0,
                  padx=16, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=6)
        generate()

    def build_ai_action_plan(self, city, year):
        """Generate explainable, data-grounded policy options (not an external LLM)."""
        city_data = self.df[self.df.City == city].copy()
        current = city_data[city_data.Year == year]
        if current.empty:
            return f"No records found for {city} in {year}."

        current_totals = current.groupby("Crime_Category")["Cases"].sum()
        total = float(current_totals.sum())
        years = sorted(city_data.Year.dropna().astype(int).unique())
        prior_year = year - 1
        prior = city_data[city_data.Year == prior_year]
        prior_totals = prior.groupby("Crime_Category")["Cases"].sum() if not prior.empty else pd.Series(dtype=float)

        def change_for(category):
            now = float(current_totals.get(category, 0))
            before = float(prior_totals.get(category, 0))
            if before <= 0:
                return None
            return (now - before) / before * 100

        signals = []
        for category, count in current_totals.sort_values(ascending=False).items():
            share = (float(count) / total * 100) if total else 0
            change = change_for(category)
            signals.append((category, float(count), share, change))

        lines = [
            "AI-ASSISTED PUBLIC SAFETY ACTION PLAN",
            f"City: {city}    |    Analysis year: {year}",
            "=" * 72,
            "ENGINE DESIGN: Evidence-led recommendation engine",
            "The planner combines category concentration, year-on-year movement, and available history.",
            "It creates tailored options from transparent decision rules; it is not a live generative-AI",
            "model and does not access police databases or identify individuals.",
            "",
            "1. WHAT THE DATA SIGNALS",
            f"Recorded cases represented: {total:,.0f}",
        ]
        if prior.empty:
            lines.append(f"No {prior_year} comparison exists; change-based recommendations are withheld.")
        else:
            prior_total = float(prior_totals.sum())
            if prior_total:
                pct = (total - prior_total) / prior_total * 100
                direction = "increased" if pct > 0 else "decreased" if pct < 0 else "was unchanged"
                lines.append(f"Overall recorded cases {direction} by {abs(pct):.1f}% from {prior_year}.")
        for category, count, share, change in signals[:6]:
            movement = (f"; {change:+.1f}% vs {prior_year}" if change is not None else "; no usable prior-year baseline")
            lines.append(f"• {category}: {count:,.0f} cases ({share:.1f}% of total{movement})")

        actions = []
        for category, count, share, change in signals:
            name = category.lower()
            if any(k in name for k in ("cyber", "online")):
                actions.append(("Cyber safety and reporting", category,
                    "Create a cyber-complaint help desk with trained staff; run school, college and senior-citizen awareness sessions; publish clear evidence-preservation and reporting guidance.",
                    "Review whether local rules and platform coordination protocols adequately support timely complaint handling; any new rule needs legal and privacy review."))
            elif any(k in name for k in ("theft", "burglary", "robbery")):
                actions.append(("Target-hardening and place-based prevention", category,
                    "Use verified incident locations to conduct a time-limited safety audit with residents and businesses; improve lighting, access control and property-marking awareness where audits identify gaps.",
                    "Consider minimum safety and reporting standards for high-risk commercial premises only after consultation and an impact assessment."))
            elif any(k in name for k in ("women", "rape", "harassment", "dowry", "cruelty", "assault on")):
                actions.append(("Survivor-centred safety and support", category,
                    "Strengthen confidential complaint access, trained women-help personnel, rapid referral to medical/legal/social support, and safe public-transport or campus audits with affected communities.",
                    "Review implementation of existing protection and workplace-safety rules; propose amendments only through survivor consultation, legal review and safeguards against retaliation."))
            elif any(k in name for k in ("children", "kidnapping", "abduction")):
                actions.append(("Child safeguarding and missing-person response", category,
                    "Audit school-to-home safeguarding protocols, strengthen child-friendly reporting channels, and coordinate trained responders with schools and child-protection services.",
                    "Review institutional child-protection and missing-child notification protocols with child-rights experts; avoid public disclosure of identifying information."))
            elif any(k in name for k in ("senior citizen",)):
                actions.append(("Senior-citizen protection", category,
                    "Offer opt-in community check-ins, fraud-awareness sessions and a simple trusted-contact reporting route; evaluate accessibility for people living alone.",
                    "Consider accessibility and response-time standards for public-facing complaint services after consultation with older residents."))
            elif any(k in name for k in ("economic", "cheating", "breach of trust", "fraud")):
                actions.append(("Fraud prevention and consumer awareness", category,
                    "Publish locally relevant fraud alerts, provide bank-and-police referral guidance, and run workshops for small businesses and vulnerable groups.",
                    "Review consumer complaint and institutional reporting workflows; any new disclosure obligations should be proportionate and privacy-preserving."))
            elif any(k in name for k in ("murder", "violent", "attempt to murder")):
                actions.append(("Violence prevention and case coordination", category,
                    "Use case reviews and community consultation to identify recurring situational factors; improve conflict de-escalation training, victim support and coordination with health/social services.",
                    "Review lawful licensing, venue-safety and violence-prevention procedures with independent oversight; do not introduce blanket restrictions from counts alone."))

            # A measured increase adds a specific review action, not an automatic enforcement response.
            if change is not None and change >= 20:
                actions.append(("Investigate a marked category increase", category,
                    f"Recorded {category} cases rose {change:.1f}% against {prior_year}. Validate the increase with source records, reporting changes and local context; then run a short, evaluated prevention pilot with community input.",
                    "Do not create a new offence or expand coercive powers based only on this percentage. Commission a legal, rights and effectiveness assessment first."))

        # Deduplicate repeated action titles/category pairs while preserving order.
        seen = set()
        unique_actions = []
        for action in actions:
            key = (action[0], action[1])
            if key not in seen:
                seen.add(key)
                unique_actions.append(action)

        if not unique_actions:
            unique_actions.append(("Build a stronger local evidence base", "Overall dataset",
                "Validate category definitions and missing years, add population and neighbourhood-level context where lawfully available, and consult residents before selecting a prevention pilot.",
                "Prioritise better service standards, transparent reporting and independent evaluation over introducing new restrictions without a clear evidence base."))

        lines += ["", "2. TAILORED ACTIONS GENERATED FROM THE DETECTED SIGNALS"]
        for i, (title, category, police_action, policy_action) in enumerate(unique_actions[:12], 1):
            lines += [f"", f"ACTION {i}: {title}", f"Data trigger: {category}",
                      f"Police / civic measure: {police_action}",
                      f"Regulatory or policy option: {policy_action}",
                      "Success measure: Track comparable recorded cases, response times, service access and community feedback after a defined pilot period."]

        lines += [
            "", "3. PRIORITY IMPLEMENTATION ROADMAP",
            "Immediate (0–30 days): validate source data; consult affected communities; identify service gaps.",
            "Near term (1–3 months): launch one or two proportionate prevention pilots with named owners.",
            "Review (3–6 months): compare outcomes with a baseline; publish results and revise or stop ineffective measures.",
            "", "4. SAFEGUARDS AND LIMITATIONS",
            "• Recommendations are options for qualified local authorities, not operational orders.",
            "• No person, neighbourhood or community should be treated as suspicious based on demographic traits or aggregate statistics.",
            "• Do not use these totals alone to justify stops, surveillance, arrests, restrictions or new criminal offences.",
            "• Verify data quality, population exposure, reporting rates and category-definition changes before acting.",
            "• Any regulation requires public consultation, constitutional and legal review, proportionality, privacy safeguards and independent oversight.",
            "• Evaluate outcomes; an increase in recorded cases can also reflect improved reporting.",
            "", "This is an explainable, locally generated decision-support engine—not a substitute for domain experts,",
            "community voices, official investigation or legal advice.",
            "Source: crime_data.csv loaded by this application."
        ]
        return "\n".join(lines)

    def show_ai_planner(self):
        self.clear()
        self.header("AI Action Planner", "Turn observed crime patterns into transparent, reviewable public-safety options.", "AI Action Planner")
        if self.df.empty:
            tk.Label(self.main, text="Load a valid crime_data.csv to generate action plans.", bg=BG, fg=TEXT,
                     font=("Segoe UI", 12)).pack(padx=30, pady=30)
            return

        self._section_banner(self.main, "POLICY INTELLIGENCE", "From signals to practical action.",
            "The planner combines category concentration and year-on-year movement to propose prevention pilots, service improvements and policy options.", accent="#a78bfa")
        cities = sorted(self.df.City.dropna().unique().tolist())
        city_var = tk.StringVar(value=cities[0] if cities else "")
        available = sorted(self.df[self.df.City == city_var.get()].Year.dropna().astype(int).unique().tolist())
        year_var = tk.StringVar(value=str(available[-1]) if available else "")

        controls = tk.Frame(self.main, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        controls.pack(fill="x", padx=30, pady=(0, 12))
        left = tk.Frame(controls, bg=CARD); left.pack(side="left", padx=18, pady=13)
        tk.Label(left, text="ANALYSIS SCOPE", bg=CARD, fg="#a78bfa", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 9))
        fields = tk.Frame(left, bg=CARD); fields.pack(anchor="w")
        tk.Label(fields, text="CITY", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0,column=0,sticky="w")
        tk.Label(fields, text="YEAR", bg=CARD, fg=MUTED, font=("Segoe UI", 10, "bold")).grid(row=0,column=1,sticky="w",padx=(14,0))
        city_cb = ttk.Combobox(fields, textvariable=city_var, values=cities, state="readonly", width=25, font=("Segoe UI", 11))
        city_cb.grid(row=1,column=0,pady=(4,0),sticky="w")
        year_cb = ttk.Combobox(fields, textvariable=year_var, values=[str(y) for y in available], state="readonly", width=15, font=("Segoe UI", 11))
        year_cb.grid(row=1,column=1,padx=(14,0),pady=(4,0),sticky="w")
        buttons = tk.Frame(controls, bg=CARD); buttons.pack(side="right", padx=16, pady=22)

        # A visible three-part workflow gives the recommendations context and structure.
        workflow = tk.Frame(self.main, bg=BG); workflow.pack(fill="x", padx=24, pady=(0, 12))
        stages = [("01", "DETECT", "Find notable data signals", ACCENT),
                  ("02", "DESIGN", "Match proportionate actions", "#a78bfa"),
                  ("03", "EVALUATE", "Set outcomes and review", ACCENT2)]
        for number, title, desc, color in stages:
            tile = tk.Frame(workflow, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
            tile.pack(side="left", fill="both", expand=True, padx=6)
            tk.Label(tile, text=number, bg=CARD, fg=color, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(9,0))
            tk.Label(tile, text=title, bg=CARD, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14)
            tk.Label(tile, text=desc, bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(2,11))

        output, text_box = self._document_view(self.main, 12)
        output.pack(fill="both", expand=True, padx=30, pady=(0, 18))
        current = {"text": ""}

        def refresh_years(*_):
            years_for_city = sorted(self.df[self.df.City == city_var.get()].Year.dropna().astype(int).unique().tolist())
            year_cb.configure(values=[str(y) for y in years_for_city])
            year_var.set(str(years_for_city[-1]) if years_for_city else "")
        city_var.trace_add("write", refresh_years)

        def generate():
            if not city_var.get() or not year_var.get(): return
            plan = self.build_ai_action_plan(city_var.get(), int(year_var.get()))
            current["text"] = plan
            self._fill_document(text_box, plan)

        def export():
            if not current["text"]:
                messagebox.showinfo("Export action plan", "Generate an action plan first."); return
            from tkinter import filedialog
            safe_city = "".join(c if c.isalnum() or c in "-_" else "_" for c in city_var.get())
            path = filedialog.asksaveasfilename(title="Export AI action plan", defaultextension=".txt",
                initialfile=f"{safe_city}_{year_var.get()}_action_plan.txt", filetypes=[("Text report", "*.txt")])
            if path:
                try:
                    with open(path, "w", encoding="utf-8") as f: f.write(current["text"])
                    messagebox.showinfo("Export complete", f"Action plan saved to:\n{path}")
                except Exception as exc: messagebox.showerror("Export error", str(exc))

        tk.Button(buttons, text="✦  Generate action plan", command=generate, bg="#a78bfa", fg="#1e1b4b", bd=0,
                  padx=16, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=6)
        tk.Button(buttons, text="↓  Export TXT", command=export, bg=CARD2, fg=TEXT, bd=0,
                  padx=16, pady=10, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(side="left", padx=6)
        generate()

    def show_about(self):
        self.clear()
        self.header("About & Sources", "Project information, data notes and limitations.", "About & Sources")
        body = tk.Frame(self.main, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        body.pack(fill="both", expand=True, padx=0, pady=0)
        text = (
            "METROPOLITAN CRIME ANALYTICS\n\n"
            "A student-built Python application for exploring metropolitan crime statistics.\n\n"
            "FEATURES\n"
            "• Dashboard with filters and KPIs\n"
            "• City-to-city comparison\n"
            "• Multi-year trend analysis\n"
            "• Crime-category exploration\n"
            "• City rankings\n"
            "• Searchable data explorer\n"
            "• Official-source documentation\n\n"
            "DATA SOURCE\n"
            "National Crime Records Bureau (NCRB), Ministry of Home Affairs,\n"
            "Government of India / Open Government Data Platform.\n\n"
            "IMPORTANT LIMITATION\n"
            "Recorded crime cases are not the same thing as actual crime or personal safety.\n"
            "Reporting, registration practices, population, and category definitions can affect comparisons.\n\n"
            "CURRENT DATASET\n"
            f"Cities: {self.df.City.nunique()}    Years: {self.df.Year.nunique()}    "
            f"Categories: {self.df.Crime_Category.nunique()}\n\n"
            "TIP\n"
            "Use 'Add Crime Data' to merge additional official category datasets into the app.\n"
        )
        tk.Label(body, text=text, justify="left", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 11), padx=35, pady=30).pack(anchor="nw")

        tk.Button(body, text="Open NCRB / Government Data Portal",
                  command=lambda: os.system("start https://www.data.gov.in/catalog/crime-india-2023")
                  if os.name == "nt" else None,
                  bg=ACCENT, fg="#06202b", bd=0, relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=15, pady=9,
                  cursor="hand2").pack(anchor="w", padx=35, pady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = CrimeApp(root)
    root.mainloop()
