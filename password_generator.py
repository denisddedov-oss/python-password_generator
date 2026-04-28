import random
import string
import json
import os
from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime

class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("700x500")
        self.root.resizable(True, True)
        
        # Файл для истории
        self.history_file = "password_history.json"
        self.history = self.load_history()
        
        # Переменные
        self.password_length = IntVar(value=12)
        self.use_digits = BooleanVar(value=True)
        self.use_letters = BooleanVar(value=True)
        self.use_special = BooleanVar(value=True)
        
        self.create_widgets()
        self.update_history_table()
    
    def create_widgets(self):
        # Рамка настроек
        settings_frame = LabelFrame(self.root, text="Настройки пароля", padx=10, pady=10)
        settings_frame.pack(fill="x", padx=10, pady=5)
        
        # Ползунок длины пароля
        Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky="w")
        self.length_label = Label(settings_frame, text="12")
        self.length_label.grid(row=0, column=2, padx=5)
        
        self.length_slider = Scale(settings_frame, from_=4, to=50, orient=HORIZONTAL,
                                   variable=self.password_length, command=self.update_length_label)
        self.length_slider.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # Чекбоксы
        Checkbutton(settings_frame, text="Цифры (0-9)", variable=self.use_digits).grid(row=1, column=0, sticky="w")
        Checkbutton(settings_frame, text="Буквы (A-Z, a-z)", variable=self.use_letters).grid(row=1, column=1, sticky="w")
        Checkbutton(settings_frame, text="Спецсимволы (!@#$%^&*)", variable=self.use_special).grid(row=1, column=2, sticky="w")
        
        # Кнопка генерации
        self.generate_btn = Button(self.root, text="Сгенерировать пароль", command=self.generate_password,
                                   bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.generate_btn.pack(pady=10)
        
        # Поле для отображения пароля
        self.password_display = Entry(self.root, font=("Courier", 14), justify="center", state="readonly")
        self.password_display.pack(fill="x", padx=10, pady=5)
        
        # Кнопка копирования
        self.copy_btn = Button(self.root, text="Копировать в буфер", command=self.copy_to_clipboard)
        self.copy_btn.pack(pady=5)
        
        # Таблица истории
        history_frame = LabelFrame(self.root, text="История паролей", padx=10, pady=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создание таблицы
        columns = ("Дата", "Пароль", "Длина", "Цифры", "Буквы", "Спецсимволы")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        self.tree.column("Пароль", width=200)
        self.tree.column("Дата", width=130)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(history_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill="both", expand=True)
        scrollbar.pack(side=RIGHT, fill="y")
        
        # Кнопки управления историей
        btn_frame = Frame(self.root)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        Button(btn_frame, text="Очистить историю", command=self.clear_history, bg="#f44336", fg="white").pack(side=LEFT, padx=5)
        Button(btn_frame, text="Сохранить историю в JSON", command=self.save_history_to_file, bg="#2196F3", fg="white").pack(side=LEFT, padx=5)
    
    def update_length_label(self, value):
        self.length_label.config(text=str(int(float(value))))
    
    def generate_password(self):
        # Проверка корректности
        length = self.password_length.get()
        
        if length < 4:
            messagebox.showwarning("Ошибка", "Минимальная длина пароля - 4 символа")
            return
        if length > 50:
            messagebox.showwarning("Ошибка", "Максимальная длина пароля - 50 символов")
            return
        
        if not (self.use_digits.get() or self.use_letters.get() or self.use_special.get()):
            messagebox.showwarning("Ошибка", "Выберите хотя бы один тип символов")
            return
        
        # Генерация пароля
        characters = ""
        if self.use_digits.get():
            characters += string.digits
        if self.use_letters.get():
            characters += string.ascii_letters
        if self.use_special.get():
            characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        password = ''.join(random.choice(characters) for _ in range(length))
        
        # Отображение пароля
        self.password_display.config(state="normal")
        self.password_display.delete(0, END)
        self.password_display.insert(0, password)
        self.password_display.config(state="readonly")
        
        # Сохранение в историю
        self.add_to_history(password)
    
    def add_to_history(self, password):
        entry = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "password": password,
            "length": self.password_length.get(),
            "digits": self.use_digits.get(),
            "letters": self.use_letters.get(),
            "special": self.use_special.get()
        }
        self.history.append(entry)
        self.save_history_to_file()
        self.update_history_table()
    
    def update_history_table(self):
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Заполнение таблицы
        for entry in self.history[-50:]:  # Показываем последние 50 записей
            self.tree.insert("", END, values=(
                entry["date"],
                entry["password"][:30] + "..." if len(entry["password"]) > 30 else entry["password"],
                entry["length"],
                "Да" if entry["digits"] else "Нет",
                "Да" if entry["letters"] else "Нет",
                "Да" if entry["special"] else "Нет"
            ))
    
    def copy_to_clipboard(self):
        password = self.password_display.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена")
        else:
            messagebox.showwarning("Ошибка", "Нет пароля для копирования")
    
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_history_to_file(self):
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history_to_file()
            self.update_history_table()
            messagebox.showinfo("Успех", "История очищена")

if __name__ == "__main__":
    root = Tk()
    app = PasswordGenerator(root)
    root.mainloop()
