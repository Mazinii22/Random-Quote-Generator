import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "books.json"


class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker — Трекер прочитанных книг")
        self.root.geometry("800x500")

        # Данные
        self.books = []
        self.load_data()

        # Виджеты ввода
        self.create_input_frame()

        # Таблица
        self.create_treeview()

        # Кнопки управления
        self.create_buttons()

        # Фильтры
        self.create_filters()

        # Отображаем данные
        self.refresh_table()

    # ---------- Ввод данных ----------
    def create_input_frame(self):
        frame = tk.LabelFrame(self.root, text="Добавить книгу", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        tk.Label(frame, text="Название:").grid(row=0, column=0, sticky="e")
        self.title_entry = tk.Entry(frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(frame, text="Автор:").grid(row=1, column=0, sticky="e")
        self.author_entry = tk.Entry(frame, width=30)
        self.author_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(frame, text="Жанр:").grid(row=2, column=0, sticky="e")
        self.genre_entry = tk.Entry(frame, width=30)
        self.genre_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Label(frame, text="Страниц:").grid(row=3, column=0, sticky="e")
        self.pages_entry = tk.Entry(frame, width=30)
        self.pages_entry.grid(row=3, column=1, padx=5, pady=2)

        btn_add = tk.Button(frame, text="Добавить книгу", command=self.add_book, bg="#4CAF50", fg="white")
        btn_add.grid(row=4, column=0, columnspan=2, pady=10)

    # ---------- Таблица ----------
    def create_treeview(self):
        columns = ("Название", "Автор", "Жанр", "Страницы")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)

        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

    # ---------- Кнопки ----------
    def create_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=5)

        tk.Button(frame, text="💾 Сохранить в JSON", command=self.save_to_json, bg="#2196F3", fg="white").pack(side="left", padx=5)
        tk.Button(frame, text="📂 Загрузить из JSON", command=self.load_from_json, bg="#FF9800", fg="white").pack(side="left", padx=5)
        tk.Button(frame, text="❌ Удалить выбранное", command=self.delete_selected, bg="#f44336", fg="white").pack(side="left", padx=5)

    # ---------- Фильтры ----------
    def create_filters(self):
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(filter_frame, text="Фильтр по жанру:").grid(row=0, column=0, sticky="e")
        self.genre_filter_entry = tk.Entry(filter_frame, width=20)
        self.genre_filter_entry.grid(row=0, column=1, padx=5)
        tk.Button(filter_frame, text="Применить", command=self.apply_filters).grid(row=0, column=2, padx=5)

        tk.Label(filter_frame, text="Страниц >:").grid(row=1, column=0, sticky="e")
        self.pages_filter_entry = tk.Entry(filter_frame, width=10)
        self.pages_filter_entry.grid(row=1, column=1, sticky="w", padx=5)
        tk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters).grid(row=1, column=2, padx=5)

    # ---------- Логика ----------
    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_entry.get().strip()
        pages_str = self.pages_entry.get().strip()

        # Проверка пустых полей
        if not title or not author or not genre or not pages_str:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        # Проверка числа страниц
        try:
            pages = int(pages_str)
            if pages <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Количество страниц должно быть положительным целым числом!")
            return

        book = {
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }

        self.books.append(book)
        self.refresh_table()
        self.clear_entries()

        # Автоматически сохраняем после добавления (опционально)
        self.save_to_json(quiet=True)

    def refresh_table(self, filtered_books=None):
        # Очистить таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)

        data = filtered_books if filtered_books is not None else self.books
        for book in data:
            self.tree.insert("", "end", values=(book["title"], book["author"], book["genre"], book["pages"]))

    def clear_entries(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления")
            return

        for item in selected:
            values = self.tree.item(item, "values")
            # Удаляем из self.books
            for book in self.books:
                if book["title"] == values[0] and book["author"] == values[1]:
                    self.books.remove(book)
                    break
        self.refresh_table()
        self.save_to_json(quiet=True)

    # ---------- Фильтрация ----------
    def apply_filters(self):
        genre_filter = self.genre_filter_entry.get().strip().lower()
        pages_filter = self.pages_filter_entry.get().strip()

        filtered = self.books[:]

        if genre_filter:
            filtered = [b for b in filtered if genre_filter in b["genre"].lower()]

        if pages_filter:
            try:
                pages_threshold = int(pages_filter)
                filtered = [b for b in filtered if b["pages"] > pages_threshold]
            except ValueError:
                messagebox.showerror("Ошибка", "Фильтр по страницам должен быть числом")
                return

        self.refresh_table(filtered)

    def reset_filters(self):
        self.genre_filter_entry.delete(0, tk.END)
        self.pages_filter_entry.delete(0, tk.END)
        self.refresh_table()

    # ---------- Работа с JSON ----------
    def save_to_json(self, quiet=False):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=4)
            if not quiet:
                messagebox.showinfo("Сохранено", f"Данные сохранены в {DATA_FILE}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    def load_from_json(self):
        if not os.path.exists(DATA_FILE):
            messagebox.showwarning("Файл не найден", f"{DATA_FILE} отсутствует, создан новый список")
            self.books = []
            self.refresh_table()
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.books = json.load(f)
            self.refresh_table()
            messagebox.showinfo("Загружено", f"Загружено {len(self.books)} книг")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка загрузки: {e}")

    def load_data(self):
        """Автозагрузка при старте"""
        if os.path.exists(DATA_FILE):
            self.load_from_json()
        else:
            self.books = []


if __name__ == "__main__":
    root = tk.Tk()
    app = BookTracker(root)
    root.mainloop()
