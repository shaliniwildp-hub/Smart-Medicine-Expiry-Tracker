import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date

from inventory_manager import InventoryManager


class MedicineForm(tk.Toplevel):

    def __init__(self, parent, title, medicine=None):

        super().__init__(parent)

        self.title(title)
        self.geometry("430x300")
        self.resizable(False, False)
        self.configure(bg="#f3f6fa")

        self.transient(parent)
        self.grab_set()

        self.result = None

        self.name_var = tk.StringVar(
            value=medicine.name if medicine else ""
        )

        self.uses_var = tk.StringVar(
            value=medicine.uses if medicine else ""
        )

        self.quantity_var = tk.StringVar(
            value=str(medicine.quantity) if medicine else ""
        )

        self.expiry_var = tk.StringVar(
            value=medicine.expiry_date.isoformat() if medicine else ""
        )

        fields = [
            ("Tablet Name", self.name_var),
            ("Uses", self.uses_var),
            ("Quantity", self.quantity_var),
            ("Expiry Date (YYYY-MM-DD)", self.expiry_var)
        ]

        for row, (label, variable) in enumerate(fields):

            tk.Label(
                self,
                text=label,
                bg="#f3f6fa",
                font=("Arial", 10, "bold")
            ).place(x=25, y=25 + row * 48)

            tk.Entry(
                self,
                textvariable=variable,
                width=27,
                font=("Arial", 10)
            ).place(x=190, y=25 + row * 48, height=27)

        tk.Button(
            self,
            text="Save",
            command=self.save,
            bg="#2878bd",
            fg="white",
            width=12
        ).place(x=100, y=235)

        tk.Button(
            self,
            text="Cancel",
            command=self.destroy,
            width=12
        ).place(x=235, y=235)

    def save(self):

        name = self.name_var.get().strip()
        uses = self.uses_var.get().strip()
        quantity_text = self.quantity_var.get().strip()
        expiry = self.expiry_var.get().strip()

        if not all([name, uses, quantity_text, expiry]):
            messagebox.showwarning(
                "Missing Details",
                "Please fill in all fields.",
                parent=self
            )
            return

        try:
            quantity = int(quantity_text)

            if quantity < 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Quantity",
                "Enter a valid whole number.",
                parent=self
            )
            return

        try:
            date.fromisoformat(expiry)

        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Enter date in YYYY-MM-DD format.",
                parent=self
            )
            return

        self.result = {
            "name": name,
            "uses": uses,
            "quantity": quantity,
            "expiry_date": expiry
        }

        self.destroy()


class MedicineTrackerGUI:

    def __init__(self, root):

        self.root = root
        self.inventory = InventoryManager()

        self.root.title("SMART MEDICINE EXPIRY TRACKER")
        self.root.geometry("1250x760")
        self.root.minsize(1050, 650)
        self.root.configure(bg="#f2f5f8")

        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        self.build_interface()
        self.refresh_table()

        self.root.after(600, self.show_startup_alerts)

    def build_interface(self):

        header = tk.Frame(
            self.root,
            bg="#142b45",
            height=70
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="SMART MEDICINE EXPIRY TRACKER",
            bg="#142b45",
            fg="white",
            font=("Arial", 21, "bold")
        ).pack(expand=True)

        # Dashboard cards
        cards = tk.Frame(
            self.root,
            bg="#f2f5f8",
            pady=14
        )

        cards.pack(fill="x")

        self.total_value = self.make_card(
            cards, "TOTAL ENTRIES", "#dceaf7"
        )

        self.stock_value = self.make_card(
            cards, "TOTAL STOCK", "#dcefe0"
        )

        self.expired_value = self.make_card(
            cards, "EXPIRED", "#f5dddd"
        )

        self.soon_value = self.make_card(
            cards, "EXPIRING SOON", "#f8ebd4"
        )

        # Search panel
        search_panel = tk.Frame(
            self.root,
            bg="#f2f5f8",
            padx=20,
            pady=5
        )

        search_panel.pack(fill="x")

        tk.Label(
            search_panel,
            text="Search Medicine (BFS):",
            bg="#f2f5f8",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=5)

        search_entry = tk.Entry(
            search_panel,
            textvariable=self.search_var,
            width=30,
            font=("Arial", 11)
        )

        search_entry.pack(side="left", ipady=5)

        search_entry.bind(
            "<Return>",
            lambda event: self.search_medicine()
        )

        self.make_button(
            search_panel,
            "BFS Search",
            self.search_medicine,
            "#2878bd"
        ).pack(side="left", padx=8)

        self.make_button(
            search_panel,
            "Refresh",
            self.clear_search,
            "#dce3eb",
            "#24364b"
        ).pack(side="left")

        self.bfs_label = tk.Label(
            search_panel,
            text="BFS searches medicine batches level by level.",
            bg="#f2f5f8",
            fg="#68788a",
            font=("Arial", 9, "italic")
        )

        self.bfs_label.pack(side="right", padx=8)

        # Medicine table
        table_panel = tk.Frame(
            self.root,
            bg="white",
            padx=12,
            pady=12
        )

        table_panel.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=12
        )

        columns = (
            "id",
            "name",
            "uses",
            "quantity",
            "expiry",
            "remaining",
            "status"
        )

        self.table = ttk.Treeview(
            table_panel,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = {
            "id": ("ID", 55),
            "name": ("Tablet Name", 190),
            "uses": ("Uses", 140),
            "quantity": ("Quantity", 90),
            "expiry": ("Expiry Date", 125),
            "remaining": ("Remaining Days", 150),
            "status": ("Status", 140)
        }

        for column, (heading, width) in headings.items():

            self.table.heading(column, text=heading)

            self.table.column(
                column,
                width=width,
                anchor="center"
            )

        y_scroll = ttk.Scrollbar(
            table_panel,
            orient="vertical",
            command=self.table.yview
        )

        x_scroll = ttk.Scrollbar(
            table_panel,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=y_scroll.set,
            xscrollcommand=x_scroll.set
        )

        self.table.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        table_panel.rowconfigure(0, weight=1)
        table_panel.columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            font=("Arial", 10),
            rowheight=31
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold"),
            background="#e5eaf0",
            padding=8
        )

        self.table.tag_configure(
            "expired",
            background="#f3cccc",
            foreground="#7b1717"
        )

        self.table.tag_configure(
            "soon",
            background="#f7e3c4",
            foreground="#70430b"
        )

        self.table.tag_configure(
            "safe",
            background="#dcefdc",
            foreground="#174d27"
        )

        self.table.tag_configure(
            "low",
            font=("Arial", 10, "bold")
        )

        # Action buttons
        actions = tk.Frame(
            self.root,
            bg="#f2f5f8",
            pady=9
        )

        actions.pack(fill="x", padx=18)

        buttons = [
            ("Add Medicine", self.add_medicine, "#2595c9"),
            ("Sell Tablets", self.sell_medicine, "#49a96a"),
            ("Delete Medicine", self.delete_medicine, "#c95353"),
            ("Edit Medicine", self.edit_medicine, "#9873bd"),
            ("Exit", self.root.destroy, "#df6b55")
        ]

        for text, command, color in buttons:

            self.make_button(
                actions,
                text,
                command,
                color
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=5
            )

        footer = tk.Frame(
            self.root,
            bg="#e5eaf0",
            padx=18,
            pady=7
        )

        footer.pack(fill="x", side="bottom")

        self.stock_footer = tk.Label(
            footer,
            text="Remaining Tablets: 0",
            bg="#e5eaf0",
            font=("Arial", 9, "bold")
        )

        self.stock_footer.pack(side="left")

        tk.Label(
            footer,
            textvariable=self.status_var,
            bg="#e5eaf0",
            fg="#526273"
        ).pack(side="right")

    @staticmethod
    def make_card(parent, title, color):

        card = tk.Frame(
            parent,
            bg=color,
            padx=10,
            pady=9
        )

        card.pack(
            side="left",
            expand=True,
            fill="x",
            padx=6
        )

        tk.Label(
            card,
            text=title,
            bg=color,
            font=("Arial", 9, "bold")
        ).pack()

        value = tk.Label(
            card,
            text="0",
            bg=color,
            font=("Arial", 18, "bold")
        )

        value.pack(pady=4)

        return value

    @staticmethod
    def make_button(
        parent, text, command, color, foreground="white"
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=foreground,
            activebackground=color,
            relief="flat",
            cursor="hand2",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=10
        )

    def selected_medicine(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a medicine from the table."
            )
            return None

        values = self.table.item(
            selected[0], "values"
        )

        return self.inventory.find_by_id(int(values[0]))

    def update_dashboard(self):

        self.total_value.config(
            text=str(len(self.inventory.medicines))
        )

        self.stock_value.config(
            text=str(self.inventory.total_stock())
        )

        self.expired_value.config(
            text=str(self.inventory.expired_count())
        )

        self.soon_value.config(
            text=str(self.inventory.expiring_soon_count())
        )

        self.stock_footer.config(
            text=f"Remaining Tablets: {self.inventory.total_stock()}"
        )

    def refresh_table(self, medicines=None):

        for item in self.table.get_children():
            self.table.delete(item)

        displayed = self.inventory.get_sorted_medicines(medicines)

        for medicine in displayed:

            days = medicine.remaining_days()

            if days < 0:
                remaining = f"Expired ({abs(days)} days ago)"
                tag = "expired"

            elif days == 0:
                remaining = "Expires today"
                tag = "soon"

            else:
                remaining = f"{days} days"

                tag = "soon" if days <= 7 else "safe"

            tags = [tag]

            if medicine.quantity <= 10:
                tags.append("low")

            self.table.insert(
                "",
                "end",
                values=(
                    medicine.id,
                    medicine.name,
                    medicine.uses,
                    medicine.quantity,
                    medicine.expiry_date.isoformat(),
                    remaining,
                    medicine.get_status()
                ),
                tags=tuple(tags)
            )

        self.update_dashboard()

        self.status_var.set(
            f"Showing {len(displayed)} stock entries"
        )

    def search_medicine(self):

        text = self.search_var.get().strip()

        if not text:
            self.refresh_table()
            return

        matches = self.inventory.search_medicines_bfs(text)

        self.refresh_table(matches)

        self.bfs_label.config(
            text=f"BFS complete: {len(matches)} matching batch(es)."
        )

        if not matches:
            messagebox.showinfo(
                "No Results",
                f"No medicine found matching '{text}'."
            )

    def clear_search(self):

        self.search_var.set("")

        self.bfs_label.config(
            text="BFS searches medicine batches level by level."
        )

        self.refresh_table()

    def add_medicine(self):

        form = MedicineForm(
            self.root,
            "Add Medicine"
        )

        self.root.wait_window(form)

        if form.result is None:
            return

        try:
            data = form.result

            self.inventory.add_medicine(
                data["name"],
                data["uses"],
                data["quantity"],
                data["expiry_date"]
            )

            self.clear_search()

            messagebox.showinfo(
                "Success",
                "Medicine added successfully!"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror("Error", str(error))

    def edit_medicine(self):

        medicine = self.selected_medicine()

        if medicine is None:
            return

        form = MedicineForm(
            self.root,
            "Edit Medicine",
            medicine
        )

        self.root.wait_window(form)

        if form.result is None:
            return

        try:
            data = form.result

            self.inventory.update_medicine(
                medicine.id,
                data["name"],
                data["uses"],
                data["quantity"],
                data["expiry_date"]
            )

            self.clear_search()

            messagebox.showinfo(
                "Success",
                "Medicine updated successfully!"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror("Error", str(error))

    def delete_medicine(self):

        medicine = self.selected_medicine()

        if medicine is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete this entry?\n\n"
            f"{medicine.name} (ID: {medicine.id})"
        )

        if not confirm:
            return

        try:
            self.inventory.delete_medicine(medicine.id)

            self.clear_search()

            messagebox.showinfo(
                "Success",
                "Medicine deleted successfully!"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror("Error", str(error))

    def sell_medicine(self):

        medicine = self.selected_medicine()

        if medicine is None:
            return

        if medicine.remaining_days() < 0:

            messagebox.showerror(
                "Expired Medicine",
                "Cannot sell expired medicine."
            )

            return

        if medicine.quantity == 0:

            messagebox.showwarning(
                "Out of Stock",
                "No tablets available in this entry."
            )

            return

        count = simpledialog.askinteger(
            "Sell Tablets",
            f"{medicine.name} (ID: {medicine.id})\n"
            f"Available: {medicine.quantity}\n"
            "Enter quantity to sell:",
            parent=self.root,
            minvalue=1,
            maxvalue=medicine.quantity
        )

        if count is None:
            return

        try:
            updated = self.inventory.sell_medicine(
                medicine.id,
                count
            )

            self.clear_search()

            if updated.quantity <= 10:

                messagebox.showwarning(
                    "Low Stock Warning",
                    f"Sale successful!\n"
                    f"Remaining quantity: {updated.quantity}\n"
                    "Please restock this medicine."
                )

            else:

                messagebox.showinfo(
                    "Sale Successful",
                    f"{count} tablets sold successfully.\n"
                    f"Remaining quantity: {updated.quantity}"
                )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Cannot Sell",
                str(error)
            )

    def show_startup_alerts(self):

        expired = [
            m for m in self.inventory.get_sorted_medicines()
            if m.remaining_days() < 0
        ]

        expiring = [
            m for m in self.inventory.get_sorted_medicines()
            if 0 <= m.remaining_days() <= 7
        ]

        alerts = []

        if expired:

            alerts.append(
                "EXPIRED MEDICINES:\n" +
                "\n".join(
                    f"- {m.name} (ID {m.id}), quantity {m.quantity}"
                    for m in expired[:10]
                )
            )

        if expiring:

            alerts.append(
                "EXPIRING WITHIN 7 DAYS:\n" +
                "\n".join(
                    f"- {m.name} (ID {m.id}), "
                    f"expiry {m.expiry_date.isoformat()}"
                    for m in expiring[:10]
                )
            )

        if alerts:

            messagebox.showwarning(
                "Medicine Expiry Alerts",
                "\n\n".join(alerts),
                parent=self.root
            )


def run_app():

    root = tk.Tk()

    try:
        MedicineTrackerGUI(root)

    except (RuntimeError, OSError, ValueError) as error:

        messagebox.showerror(
            "Inventory Error",
            str(error),
            parent=root
        )

        root.destroy()
        return

    root.mainloop()