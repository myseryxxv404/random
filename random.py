import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
import string
import datetime

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных паролей")
        self.history_file = "password_history.json"

        # Настройки длины
        self.min_length = 8
        self.max_length = 32
        self.default_length = 12

        # Переменные для опций
        self.include_digits = tk.BooleanVar(value=True)
        self.include_letters = tk.BooleanVar(value=True)
        self.include_special = tk.BooleanVar(value=False)
        self.password_length = tk.IntVar(value=self.default_length)

        self.create_widgets()
        self.load_history()

    def create_widgets(self):
        # Ползунок длины пароля
        ttk.Label(self.root, text="Длина пароля:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.length_scale = ttk.Scale(self.root, from_=self.min_length, to=self.max_length,
                                      orient='horizontal', command=self.update_length_label)
        self.length_scale.set(self.default_length)
        self.length_scale.grid(row=0, column=1, padx=5, pady=5, sticky='we')
        self.length_label = ttk.Label(self.root, text=str(self.default_length))
        self.length_label.grid(row=0, column=2, padx=5, pady=5)

        # Чекбоксы
        self.cb_digits = ttk.Checkbutton(self.root, text='Цифры (0-9)', variable=self.include_digits)
        self.cb_letters = ttk.Checkbutton(self.root, text='Буквы (A-Z, a-z)', variable=self.include_letters)
        self.cb_special = ttk.Checkbutton(self.root, text='Спецсимволы (!@#$%)', variable=self.include_special)

        self.cb_digits.grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.cb_letters.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        self.cb_special.grid(row=1, column=2, padx=5, pady=2, sticky='w')

        # Кнопка генерации
        self.btn_generate = ttk.Button(self.root, text="Генерировать", command=self.generate_password)
        self.btn_generate.grid(row=2, column=0, columnspan=3, padx=5, pady=10)

        # Таблица истории
        self.tree = ttk.Treeview(self.root, columns=("password", "length", "symbols", "date"), show='headings')
        self.tree.heading("password", text="Пароль")
        self.tree.heading("length", text="Длина")
        self.tree.heading("symbols", text="Используемые символы")
        self.tree.heading("date", text="Дата")
        self.tree.column("password", width=150)
        self.tree.column("length", width=50)
        self.tree.column("symbols", width=150)
        self.tree.column("date", width=150)
        self.tree.grid(row=3, column=0, columnspan=3, padx=5, pady=10, sticky='nsew')

        # Настраиваем растяжение
        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        # Обновление метки при движении ползунка
        self.length_scale.bind("<Motion>", self.update_length_label_event)

    def update_length_label_event(self, event):
        self.update_length_label()

    def update_length_label(self):
        length = int(float(self.length_scale.get()))
        self.length_label.config(text=str(length))

    def load_history(self):
        self.history = []
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding='utf-8') as f:
                    self.history = json.load(f)
                for rec in self.history:
                    self.tree.insert('', 'end', values=(
                        rec["password"],
                        rec["length"],
                        rec["symbols"],
                        rec["date"]
                    ))
            except Exception:
                pass

    def save_history(self):
        with open(self.history_file, "w", encoding='utf-8') as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def generate_password(self):
        length = int(float(self.length_scale.get()))

        # Проверка границ
        if length < self.min_length or length > self.max_length:
            messagebox.showerror("Ошибка", f"Длина должна быть от {self.min_length} до {self.max_length}")
            return

        symbols = ""
        symbols_list = []

        if self.include_digits.get():
            symbols += string.digits
            symbols_list.append("Digits")
        if self.include_letters.get():
            symbols += string.ascii_letters
            symbols_list.append("Letters")
        if self.include_special.get():
            symbols += "!@#$%&*()-_=+[]{}|;:,.<>/?"
            symbols_list.append("Special")

        if not symbols:
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов.")
            return

        password = ''.join(random.choice(symbols) for _ in range(length))
        symbols_desc = ", ".join(symbols_list)
        date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Добавляем в историю
        record = {
            "password": password,
            "length": length,
            "symbols": symbols_desc,
            "date": date_str
        }
        self.history.append(record)
        self.tree.insert('', 'end', values=(password, length, symbols_desc, date_str))
        self.save_history()

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
