-import flet as ft
import sqlite3
from datetime import datetime

# Offline SQLite Database Setup
def init_db():
    conn = sqlite3.connect("tally_prime_mobile.db", check_same_thread=False)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS vouchers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    v_type TEXT,
                    v_date TEXT,
                    party_name TEXT,
                    item_name TEXT,
                    qty REAL,
                    rate REAL,
                    amount REAL,
                    narration TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS ledgers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE,
                    under_group TEXT,
                    opening_bal REAL
                )''')
    # Default Ledgers
    c.execute("INSERT OR IGNORE INTO ledgers (name, under_group, opening_bal) VALUES ('Cash', 'Cash-in-Hand', 50000)")
    c.execute("INSERT OR IGNORE INTO ledgers (name, under_group, opening_bal) VALUES ('Sales Account', 'Sales Accounts', 0)")
    conn.commit()
    return conn

def main(page: ft.Page):
    conn = init_db()
    page.title = "TallyPrime Mobile"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = "#F2F4F4"
    page.window_width = 400
    page.window_height = 800

    # Tally Prime Official Color Palette
    TALLY_DARK_TEAL = "#004D40"
    TALLY_HEADER_BG = "#2C3E50"
    TALLY_YELLOW = "#FFCC00"
    TALLY_LIGHT_BLUE = "#EBF5FB"
    TALLY_BORDER = "#BDC3C7"
    TALLY_TEXT = "#1C2833"

    current_voucher_type = ft.Text("Sales", weight=ft.FontWeight.BOLD, color="white", size=14)
    status_msg = ft.Text("", color="green", size=12, weight=ft.FontWeight.BOLD)

    # Top Header (TallyPrime Style)
    def build_top_bar(title_text):
        return ft.Container(
            bgcolor=TALLY_DARK_TEAL,
            padding=ft.padding.symmetric(horizontal=10, vertical=8),
            content=ft.Column([
                ft.Row([
                    ft.Row([
                        ft.Text("Tally", color=TALLY_YELLOW, weight=ft.FontWeight.BOLD, size=18),
                        ft.Text("Prime", color="white", weight=ft.FontWeight.BOLD, size=18),
                    ], spacing=0),
                    ft.Text("EDU / OFFLINE", color=TALLY_YELLOW, size=11, weight=ft.FontWeight.BOLD),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Divider(height=4, color="#00695C"),
                ft.Row([
                    ft.Text("Ellora Enterprises", color="white", size=12, weight=ft.FontWeight.W_600),
                    ft.Text(f"Date: {datetime.now().strftime('%d-%b-%Y')}", color="#A3E4D7", size=11),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Container(
                    bgcolor=TALLY_YELLOW,
                    padding=ft.padding.symmetric(horizontal=8, vertical=2),
                    margin=ft.margin.only(top=4),
                    content=ft.Row([
                        ft.Text(title_text, color=TALLY_TEXT, weight=ft.FontWeight.BOLD, size=13),
                    ])
                )
            ], spacing=2)
        )

    # Main Content Area
    content_area = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=0)

    # 1. GATEWAY OF TALLY SCREEN
    def show_gateway(e=None):
        content_area.controls.clear()
        content_area.controls.append(build_top_bar("Gateway of Tally"))

        def menu_section(header):
            return ft.Container(
                bgcolor="#D5DBDB",
                padding=ft.padding.symmetric(horizontal=12, vertical=4),
                width=float("inf"),
                content=ft.Text(header, size=11, weight=ft.FontWeight.BOLD, color="#566573")
            )

        def menu_item(shortcut_char, rest_text, on_click_fn):
            return ft.Container(
                bgcolor="white",
                padding=ft.padding.symmetric(horizontal=16, vertical=10),
                border=ft.border.only(bottom=ft.BorderSide(0.5, TALLY_BORDER)),
                on_click=on_click_fn,
                ink=True,
                content=ft.Row([
                    ft.Text(
                        spans=[
                            ft.TextSpan(shortcut_char, ft.TextStyle(color="#C0392B", weight=ft.FontWeight.BOLD, size=14)),
                            ft.TextSpan(rest_text, ft.TextStyle(color=TALLY_TEXT, size=14)),
                        ]
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, size=16, color="#7F8C8D")
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            )

        menu_box = ft.Container(
            margin=10,
            border=ft.border.all(1, TALLY_DARK_TEAL),
            bgcolor="white",
            content=ft.Column([
                menu_section("MASTERS"),
                menu_item("C", "reate (Ledger / Stock)", show_create_ledger),
                menu_item("A", "lter", show_daybook),
                menu_section("TRANSACTIONS"),
                menu_item("V", "ouchers (F8 Sales / F9 Purchase)", lambda e: show_voucher("Sales")),
                menu_item("K", " Day Book", show_daybook),
                menu_section("REPORTS"),
                menu_item("B", "alance Sheet", show_reports),
                menu_item("P", "rofit & Loss A/c", show_reports),
                menu_item("S", "tock Summary", show_reports),
                menu_item("D", "isplay More Reports", show_daybook),
            ], spacing=0)
        )
        content_area.controls.append(menu_box)
        page.update()

    # 2. VOUCHER ENTRY SCREEN (Tally Exact Fields)
    def show_voucher(v_type="Sales"):
        content_area.controls.clear()
        content_area.controls.append(build_top_bar(f"Accounting Voucher Creation - {v_type}"))

        party_field = ft.TextField(label="Party A/c Name", value="Cash", height=45, text_size=13, bgcolor="white")
        ledger_field = ft.TextField(label="Sales / Purchase Ledger", value=f"{v_type} Account", height=45, text_size=13, bgcolor="white")
        item_field = ft.TextField(label="Name of Item", hint_text="e.g. Hybrid Seeds 1kg", height=45, text_size=13, bgcolor="white")
        qty_field = ft.TextField(label="Quantity", value="1", keyboard_type=ft.KeyboardType.NUMBER, height=45, text_size=13, bgcolor="white", expand=True)
        rate_field = ft.TextField(label="Rate (₹)", value="0", keyboard_type=ft.KeyboardType.NUMBER, height=45, text_size=13, bgcolor="white", expand=True)
        total_text = ft.Text("Total Amount: ₹ 0.00", weight=ft.FontWeight.BOLD, size=15, color=TALLY_DARK_TEAL)
        narration_field = ft.TextField(label="Narration", multiline=True, min_lines=2, text_size=13, bgcolor="white")

        def calc_total(e):
            try:
                q = float(qty_field.value or 0)
                r = float(rate_field.value or 0)
                total_text.value = f"Total Amount: ₹ {q * r:,.2f}"
            except ValueError:
                total_text.value = "Total Amount: ₹ 0.00"
            page.update()

        qty_field.on_change = calc_total
        rate_field.on_change = calc_total

        def save_voucher(e):
            try:
                q = float(qty_field.value or 0)
                r = float(rate_field.value or 0)
                amt = q * r
                c = conn.cursor()
                c.execute(
                    "INSERT INTO vouchers (v_type, v_date, party_name, item_name, qty, rate, amount, narration) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (v_type, datetime.now().strftime("%d-%b-%Y"), party_field.value, item_field.value, q, r, amt, narration_field.value)
                )
                conn.commit()
                page.snack_bar = ft.SnackBar(ft.Text(f"{v_type} Voucher Saved Successfully!"), bgcolor=TALLY_DARK_TEAL)
                page.snack_bar.open = True
                show_daybook()
            except Exception as ex:
                page.snack_bar = ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="red")
                page.snack_bar.open = True
                page.update()

        # Voucher Type Switcher Bar (F4-F9 Style)
        v_buttons = ft.Row([
            ft.ElevatedButton("F5:Payment", bgcolor="#E8F8F5", color=TALLY_TEXT, on_click=lambda e: show_voucher("Payment"), style=ft.ButtonStyle(padding=5)),
            ft.ElevatedButton("F6:Receipt", bgcolor="#E8F8F5", color=TALLY_TEXT, on_click=lambda e: show_voucher("Receipt"), style=ft.ButtonStyle(padding=5)),
            ft.ElevatedButton("F8:Sales", bgcolor=TALLY_YELLOW, color=TALLY_TEXT, on_click=lambda e: show_voucher("Sales"), style=ft.ButtonStyle(padding=5)),
            ft.ElevatedButton("F9:Purchase", bgcolor="#E8F8F5", color=TALLY_TEXT, on_click=lambda e: show_voucher("Purchase"), style=ft.ButtonStyle(padding=5)),
        ], scroll=ft.ScrollMode.AUTO)

        form = ft.Container(
            padding=12,
            content=ft.Column([
                v_buttons,
                ft.Divider(),
                party_field,
                ledger_field,
                ft.Container(
                    bgcolor=TALLY_LIGHT_BLUE,
                    padding=8,
                    border=ft.border.all(1, TALLY_BORDER),
                    content=ft.Column([
                        ft.Text("Item Allocation", weight=ft.FontWeight.BOLD, size=12, color=TALLY_DARK_TEAL),
                        item_field,
                        ft.Row([qty_field, rate_field], spacing=10),
                        total_text
                    ], spacing=8)
                ),
                narration_field,
                ft.Row([
                    ft.ElevatedButton("Accept (Ctrl+A)", bgcolor=TALLY_DARK_TEAL, color="white", expand=True, on_click=save_voucher),
                    ft.OutlinedButton("Esc: Quit", on_click=show_gateway),
                ], spacing=10)
            ], spacing=10)
        )
        content_area.controls.append(form)
        page.update()

    # 3. CREATE LEDGER SCREEN
    def show_create_ledger(e=None):
        content_area.controls.clear()
        content_area.controls.append(build_top_bar("Ledger Creation"))

        name_tf = ft.TextField(label="Name", bgcolor="white", text_size=13)
        under_dd = ft.Dropdown(
            label="Under",
            value="Sundry Debtors",
            bgcolor="white",
            options=[
                ft.dropdown.Option("Sundry Debtors"),
                ft.dropdown.Option("Sundry Creditors"),
                ft.dropdown.Option("Bank Accounts"),
                ft.dropdown.Option("Sales Accounts"),
                ft.dropdown.Option("Purchase Accounts"),
                ft.dropdown.Option("Indirect Expenses"),
            ]
        )
        op_bal = ft.TextField(label="Opening Balance (₹)", value="0", keyboard_type=ft.KeyboardType.NUMBER, bgcolor="white", text_size=13)

        def save_ledger(e):
            if name_tf.value:
                c = conn.cursor()
                c.execute("INSERT OR REPLACE INTO ledgers (name, under_group, opening_bal) VALUES (?, ?, ?)",
                          (name_tf.value, under_dd.value, float(op_bal.value or 0)))
                conn.commit()
                page.snack_bar = ft.SnackBar(ft.Text("Ledger Created!"), bgcolor=TALLY_DARK_TEAL)
                page.snack_bar.open = True
                show_gateway()

        content_area.controls.append(
            ft.Container(
                padding=12,
                content=ft.Column([
                    name_tf,
                    under_dd,
                    op_bal,
                    ft.Row([
                        ft.ElevatedButton("Accept (Yes)", bgcolor=TALLY_DARK_TEAL, color="white", expand=True, on_click=save_ledger),
                        ft.OutlinedButton("Back", on_click=show_gateway),
                    ])
                ], spacing=12)
            )
        )
        page.update()

    # 4. DAY BOOK SCREEN
    def show_daybook(e=None):
        content_area.controls.clear()
        content_area.controls.append(build_top_bar("Day Book (All Vouchers)"))

        c = conn.cursor()
        rows = c.execute("SELECT id, v_date, party_name, v_type, amount, item_name FROM vouchers ORDER BY id DESC").fetchall()

        table_rows = []
        for r in rows:
            table_rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(r[1]), size=11)),
                    ft.DataCell(ft.Text(f"{r[2]}\n({r[5]})", size=11, weight=ft.FontWeight.BOLD)),
                    ft.DataCell(ft.Text(str(r[3]), size=11)),
                    ft.DataCell(ft.Text(f"₹{r[4]:,.0f}", size=11, weight=ft.FontWeight.BOLD)),
                ])
            )

        if not table_rows:
            content_area.controls.append(ft.Container(padding=20, content=ft.Text("No Vouchers Entered Yet. Go to Vouchers (V) to add.", color="grey")))
        else:
            dt = ft.DataTable(
                column_spacing=12,
                heading_row_color=TALLY_LIGHT_BLUE,
                columns=[
                    ft.DataColumn(ft.Text("Date", size=11, weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Particulars", size=11, weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Vch Type", size=11, weight=ft.FontWeight.BOLD)),
                    ft.DataColumn(ft.Text("Amount", size=11, weight=ft.FontWeight.BOLD)),
                ],
                rows=table_rows
            )
            content_area.controls.append(ft.Container(padding=5, content=dt))

        content_area.controls.append(
            ft.Container(padding=12, content=ft.ElevatedButton("Back to Gateway", bgcolor=TALLY_DARK_TEAL, color="white", on_click=show_gateway))
        )
        page.update()

    # 5. REPORTS SUMMARY
    def show_reports(e=None):
        content_area.controls.clear()
        content_area.controls.append(build_top_bar("Financial Summary"))
        c = conn.cursor()
        sales_total = c.execute("SELECT COALESCE(SUM(amount), 0) FROM vouchers WHERE v_type='Sales'").fetchone()[0]
        purch_total = c.execute("SELECT COALESCE(SUM(amount), 0) FROM vouchers WHERE v_type='Purchase'").fetchone()[0]

        content_area.controls.append(
            ft.Container(
                padding=15,
                margin=10,
                bgcolor="white",
                border=ft.border.all(1, TALLY_BORDER),
                content=ft.Column([
                    ft.Text("Trading Summary", weight=ft.FontWeight.BOLD, size=15, color=TALLY_DARK_TEAL),
                    ft.Divider(),
                    ft.Row([ft.Text("Total Sales Accounts:"), ft.Text(f"₹ {sales_total:,.2f}", weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Row([ft.Text("Total Purchase Accounts:"), ft.Text(f"₹ {purch_total:,.2f}", weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Divider(),
                    ft.Row([ft.Text("Gross Profit:"), ft.Text(f"₹ {sales_total - purch_total:,.2f}", weight=ft.FontWeight.BOLD, color="green")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ], spacing=10)
            )
        )
        content_area.controls.append(
            ft.Container(padding=12, content=ft.ElevatedButton("Back to Gateway", bgcolor=TALLY_DARK_TEAL, color="white", on_click=show_gateway))
        )
        page.update()

    # Bottom Tally Function Key Bar
    bottom_bar = ft.Container(
        bgcolor="#D5DBDB",
        padding=6,
        content=ft.Row([
            ft.TextButton("G: Gateway", on_click=show_gateway),
            ft.TextButton("V: Vouchers", on_click=lambda e: show_voucher("Sales")),
            ft.TextButton("K: DayBook", on_click=show_daybook),
        ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
    )

    page.add(content_area, bottom_bar)
    show_gateway()

ft.app(target=main)