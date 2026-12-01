
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

DB_NAME = Path(__file__).resolve().parent / "law_firm.db"


class LawFirmApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Юридическая фирма - Баянғазина Мадина")
        self.root.geometry("1150x700")
        self.root.minsize(900, 550)
        self.root.configure(bg="#F1F4F9")

        self.tables = {
            "Клиенты": (
                "Clients",
                ["client_id", "full_name", "phone",
                 "email", "address", "client_type"]
            ),
            "Адвокаты": (
                "Lawyers",
                ["lawyer_id", "full_name", "specialization",
                 "category", "experience_years", "phone"]
            ),
            "Дела": (
                "Cases",
                ["case_id", "client_id", "lawyer_id",
                 "case_title", "case_type", "start_date", "status"]
            ),
            "Платежи": (
                "Payments",
                ["payment_id", "case_id", "amount",
                 "payment_date", "payment_method", "payment_status"]
            )
        }

        self.current_table = None
        self.create_interface()

    def connect_db(self):
        conn = sqlite3.connect(DB_NAME)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # Создание интерфейса
    def create_interface(self):

        header = tk.Frame(self.root, bg="#101D3A", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="⚖ LAW FIRM",
            font=("Arial", 23, "bold"),
            fg="white",
            bg="#101D3A"
        ).pack(side="left", padx=30, pady=20)

        tk.Label(
            header,
            text="MANAGEMENT SYSTEM",
            font=("Arial", 11),
            fg="#AFC2E8",
            bg="#101D3A"
        ).pack(side="left", padx=5, pady=25)

        sidebar = tk.Frame(self.root, bg="#192A4A", width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="ГЛАВНОЕ МЕНЮ",
            font=("Arial", 11, "bold"),
            fg="#9EB4DB",
            bg="#192A4A"
        ).pack(pady=25)

        for name in self.tables:
            tk.Button(
                sidebar,
                text="   " + name,
                font=("Arial", 12),
                bg="#192A4A",
                fg="white",
                activebackground="#294574",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=20,
                pady=14,
                cursor="hand2",
                command=lambda n=name: self.show_table(n)
            ).pack(fill="x", padx=8, pady=3)

        self.main = tk.Frame(self.root, bg="#F1F4F9")
        self.main.pack(side="left", fill="both", expand=True)

        self.show_home()

    # Главная страница
    def show_home(self):

        for widget in self.main.winfo_children():
            widget.destroy()

        tk.Label(
            self.main,
            text="Панель управления",
            font=("Arial", 25, "bold"),
            bg="#F1F4F9",
            fg="#101D3A"
        ).pack(anchor="w", padx=30, pady=(35, 10))

        tk.Label(
            self.main,
            text="Добро пожаловать в систему управления юридической фирмой",
            font=("Arial", 12),
            bg="#F1F4F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30, pady=5)

        cards = tk.Frame(self.main, bg="#F1F4F9")
        cards.pack(fill="x", padx=20, pady=35)

        try:
            conn = self.connect_db()

            for name, (table, columns) in self.tables.items():

                count = conn.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                card = tk.Frame(
                    cards,
                    bg="white",
                    padx=20,
                    pady=25,
                    highlightbackground="#DCE3EF",
                    highlightthickness=1
                )
                card.pack(
                    side="left",
                    expand=True,
                    fill="both",
                    padx=8
                )

                tk.Label(
                    card,
                    text=name,
                    font=("Arial", 13),
                    bg="white",
                    fg="#64748B"
                ).pack()

                tk.Label(
                    card,
                    text=str(count),
                    font=("Arial", 28, "bold"),
                    bg="white",
                    fg="#172C55"
                ).pack(pady=10)

                tk.Label(
                    card,
                    text="Записей в базе",
                    font=("Arial", 10),
                    bg="white",
                    fg="#94A3B8"
                ).pack()

            conn.close()

        except sqlite3.Error as error:
            messagebox.showerror("Ошибка базы данных", str(error))
            return

        tk.Label(
            self.main,
            text="Выберите нужный раздел в меню слева.",
            font=("Arial", 13),
            bg="#F1F4F9",
            fg="#475569"
        ).pack(anchor="w", padx=30, pady=20)

    # Отображение таблицы
    def show_table(self, name):

        self.current_table = name
        table, columns = self.tables[name]

        for widget in self.main.winfo_children():
            widget.destroy()

        tk.Label(
            self.main,
            text=name,
            font=("Arial", 24, "bold"),
            bg="#F1F4F9",
            fg="#101D3A"
        ).pack(anchor="w", padx=25, pady=20)

        search_frame = tk.Frame(self.main, bg="#F1F4F9")
        search_frame.pack(fill="x", padx=25, pady=5)

        self.search_entry = tk.Entry(
            search_frame,
            font=("Arial", 12),
            width=35
        )
        self.search_entry.pack(side="left", ipady=7)

        tk.Button(
            search_frame,
            text="Поиск",
            bg="#244579",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            command=self.search
        ).pack(side="left", padx=10)

        tk.Button(
            search_frame,
            text="Сбросить",
            command=self.load_data,
            font=("Arial", 10),
            padx=12,
            pady=7
        ).pack(side="left")

        frame = tk.Frame(self.main, bg="white")
        frame.pack(fill="both", expand=True, padx=25, pady=15)

        self.tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=140, anchor="center")

        scrollbar_y = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.tree.yview
        )

        scrollbar_x = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.tree.pack(side="top", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        buttons = tk.Frame(self.main, bg="#F1F4F9")
        buttons.pack(fill="x", padx=25, pady=15)

        actions = [
            ("Добавить", self.add_record),
            ("Изменить", self.edit_record),
            ("Удалить", self.delete_record),
            ("Обновить", self.load_data)
        ]

        for text, command in actions:
            tk.Button(
                buttons,
                text=text,
                command=command,
                font=("Arial", 10, "bold"),
                bg="#B83D4A" if text == "Удалить" else "#244579",
                fg="white",
                relief="flat",
                padx=18,
                pady=10
            ).pack(side="left", padx=5)

        self.load_data()

    # Загрузка данных
    def load_data(self):

        if self.current_table is None:
            return

        table, columns = self.tables[self.current_table]

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.connect_db()

            rows = conn.execute(
                f"SELECT * FROM {table}"
            ).fetchall()

            conn.close()

            for row in rows:
                self.tree.insert("", "end", values=row)

        except sqlite3.Error as error:
            messagebox.showerror("Ошибка", str(error))

    # Поиск
    def search(self):

        query = self.search_entry.get().strip()
        table, columns = self.tables[self.current_table]

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = self.connect_db()

            conditions = " OR ".join(
                f"CAST({col} AS TEXT) LIKE ?"
                for col in columns
            )

            params = [f"%{query}%"] * len(columns)

            rows = conn.execute(
                f"SELECT * FROM {table} WHERE {conditions}",
                params
            ).fetchall()

            conn.close()

            for row in rows:
                self.tree.insert("", "end", values=row)

        except sqlite3.Error as error:
            messagebox.showerror("Ошибка", str(error))

    # Добавление записи
    def add_record(self):
        self.record_form("Добавить запись")

    # Изменение записи
    def edit_record(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Внимание",
                "Выберите запись!"
            )
            return

        values = self.tree.item(selected[0])["values"]
        self.record_form("Изменить запись", values)

    # Форма добавления и изменения
    def record_form(self, title, values=None):

        table, columns = self.tables[self.current_table]

        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry("450x600")
        window.configure(bg="white")
        window.grab_set()

        entries = []

        tk.Label(
            window,
            text=title,
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#101D3A"
        ).pack(pady=15)

        for i, col in enumerate(columns):

            tk.Label(
                window,
                text=col,
                font=("Arial", 10, "bold"),
                bg="white"
            ).pack(anchor="w", padx=35, pady=(5, 2))

            entry = tk.Entry(window, font=("Arial", 11))
            entry.pack(fill="x", padx=35, ipady=5)

            if values is not None:
                entry.insert(0, str(values[i]))

            if i == 0:
                entry.configure(state="disabled")

            entries.append(entry)

        def save():

            data = [entry.get().strip() for entry in entries]

            if not data[1].strip():
                messagebox.showwarning(
                    "Внимание",
                    "Заполните обязательное поле!"
                )
                return

            try:
                conn = self.connect_db()
                cursor = conn.cursor()

                if values is None:

                    fields = columns[1:]
                    placeholders = ", ".join("?" for _ in fields)

                    cursor.execute(
                        f"INSERT INTO {table} "
                        f"({', '.join(fields)}) "
                        f"VALUES ({placeholders})",
                        data[1:]
                    )

                else:

                    fields = columns[1:]

                    updates = ", ".join(
                        f"{field} = ?" for field in fields
                    )

                    cursor.execute(
                        f"UPDATE {table} "
                        f"SET {updates} "
                        f"WHERE {columns[0]} = ?",
                        data[1:] + [values[0]]
                    )

                conn.commit()
                conn.close()

                window.destroy()
                self.load_data()

                messagebox.showinfo(
                    "Успешно",
                    "Данные сохранены!"
                )

            except (sqlite3.Error, ValueError) as error:
                messagebox.showerror(
                    "Ошибка базы данных",
                    str(error)
                )

        tk.Button(
            window,
            text="Сохранить",
            command=save,
            bg="#244579",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            pady=10
        ).pack(fill="x", padx=35, pady=20)

    # Удаление записи
    def delete_record(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Внимание",
                "Выберите запись!"
            )
            return

        values = self.tree.item(selected[0])["values"]
        table, columns = self.tables[self.current_table]

        confirm = messagebox.askyesno(
            "Подтверждение",
            "Вы действительно хотите удалить запись?"
        )

        if confirm:

            try:
                conn = self.connect_db()

                conn.execute(
                    f"DELETE FROM {table} "
                    f"WHERE {columns[0]} = ?",
                    (values[0],)
                )

                conn.commit()
                conn.close()

                self.load_data()

                messagebox.showinfo(
                    "Успешно",
                    "Запись удалена!"
                )

            except sqlite3.Error as error:
                messagebox.showerror("Ошибка", str(error))


# Запуск программы
if __name__ == "__main__":

    root = tk.Tk()
    app = LawFirmApp(root)
    root.mainloop()
    