import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
from datetime import datetime

class QuoteGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # Файлы для хранения данных
        self.quotes_file = "quotes.json"
        self.history_file = "history.json"
        
        # Загрузка данных
        self.quotes = self.load_quotes()
        self.history = self.load_history()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление списка авторов и тем для фильтров
        self.update_filters()
        
    def load_quotes(self):
        """Загрузка цитат из JSON файла"""
        default_quotes = [
            {"text": "Будь изменением, которое ты хочешь видеть в мире.", "author": "Махатма Ганди", "topic": "Мотивация"},
            {"text": "Жизнь — это то, что с тобой происходит, пока ты строишь планы.", "author": "Джон Леннон", "topic": "Жизнь"},
            {"text": "Тьма не может изгнать тьму: только свет может это сделать. Ненависть не может изгнать ненависть: только любовь может это сделать.", "author": "Мартин Лютер Кинг", "topic": "Мудрость"},
            {"text": "Единственный способ делать великую работу — любить то, что ты делаешь.", "author": "Стив Джобс", "topic": "Работа"},
            {"text": "Не жди. Время никогда не будет идеальным.", "author": "Наполеон Хилл", "topic": "Мотивация"},
            {"text": "Знание — сила.", "author": "Фрэнсис Бэкон", "topic": "Знание"},
            {"text": "Всё, что нас не убивает, делает нас сильнее.", "author": "Фридрих Ницше", "topic": "Сила"},
            {"text": "Сомневайся во всём хотя бы раз в жизни.", "author": "Рене Декарт", "topic": "Философия"}
        ]
        
        if os.path.exists(self.quotes_file):
            try:
                with open(self.quotes_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_quotes
        else:
            self.save_quotes(default_quotes)
            return default_quotes
    
    def save_quotes(self, quotes=None):
        """Сохранение цитат в JSON файл"""
        if quotes is None:
            quotes = self.quotes
        with open(self.quotes_file, 'w', encoding='utf-8') as f:
            json.dump(quotes, f, ensure_ascii=False, indent=2)
    
    def load_history(self):
        """Загрузка истории из JSON файла"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_history(self):
        """Сохранение истории в JSON файл"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def create_widgets(self):
        # Стили
        style = ttk.Style()
        style.theme_use('clam')
        
        # Рамка для отображения цитаты
        quote_frame = ttk.LabelFrame(self.root, text="Случайная цитата", padding=10)
        quote_frame.pack(fill=tk.BOTH, expand=False, padx=10, pady=5)
        
        self.quote_text = tk.Text(quote_frame, height=4, wrap=tk.WORD, font=("Arial", 12), relief=tk.FLAT, bg="#f0f0f0")
        self.quote_text.pack(fill=tk.BOTH, expand=True)
        
        self.quote_author = ttk.Label(quote_frame, text="", font=("Arial", 10, "italic"))
        self.quote_author.pack(anchor=tk.E, pady=5)
        
        # Кнопка генерации
        self.generate_btn = ttk.Button(self.root, text="🎲 Сгенерировать цитату", command=self.generate_quote)
        self.generate_btn.pack(pady=10)
        
        # Панель фильтров
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # По автору
        ttk.Label(filter_frame, text="Фильтр по автору:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.author_filter = ttk.Combobox(filter_frame, width=30, state="readonly")
        self.author_filter.grid(row=0, column=1, padx=5, pady=5)
        self.author_filter.bind('<<ComboboxSelected>>', self.on_filter_change)
        
        # По теме
        ttk.Label(filter_frame, text="Фильтр по теме:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.topic_filter = ttk.Combobox(filter_frame, width=30, state="readonly")
        self.topic_filter.grid(row=1, column=1, padx=5, pady=5)
        self.topic_filter.bind('<<ComboboxSelected>>', self.on_filter_change)
        
        # Кнопка сброса фильтров
        self.reset_btn = ttk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters)
        self.reset_btn.grid(row=2, column=0, columnspan=2, pady=5)
        
        # Панель добавления новой цитаты
        add_frame = ttk.LabelFrame(self.root, text="Добавить новую цитату", padding=10)
        add_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(add_frame, text="Цитата:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.new_quote_text = tk.Text(add_frame, height=3, width=50, wrap=tk.WORD)
        self.new_quote_text.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.new_author_entry = ttk.Entry(add_frame, width=47)
        self.new_author_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Тема:").grid(row=2, column=0, sticky=tk.W, padx=5)
        self.new_topic_entry = ttk.Entry(add_frame, width=47)
        self.new_topic_entry.grid(row=2, column=1, padx=5, pady=5)
        
        self.add_btn = ttk.Button(add_frame, text="➕ Добавить цитату", command=self.add_quote)
        self.add_btn.grid(row=3, column=0, columnspan=2, pady=5)
        
        # История цитат
        history_frame = ttk.LabelFrame(self.root, text="История сгенерированных цитат", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Скроллбар для истории
        scrollbar = ttk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_listbox = tk.Listbox(history_frame, yscrollcommand=scrollbar.set, font=("Arial", 9), height=8)
        self.history_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_listbox.yview)
        
        # Обновление отображения истории
        self.update_history_display()
    
    def update_filters(self):
        """Обновление списков фильтров"""
        authors = sorted(set(quote["author"] for quote in self.quotes))
        topics = sorted(set(quote["topic"] for quote in self.quotes))
        
        self.author_filter['values'] = ["Все"] + authors
        self.topic_filter['values'] = ["Все"] + topics
        
        # По умолчанию
        if not self.author_filter.get():
            self.author_filter.set("Все")
        if not self.topic_filter.get():
            self.topic_filter.set("Все")
    
    def on_filter_change(self, event=None):
        """Обработка изменения фильтров"""
        self.generate_quote()
    
    def reset_filters(self):
        """Сброс фильтров"""
        self.author_filter.set("Все")
        self.topic_filter.set("Все")
        self.generate_quote()
    
    def get_filtered_quotes(self):
        """Получение цитат с учётом фильтров"""
        filtered = self.quotes.copy()
        
        author = self.author_filter.get()
        if author != "Все":
            filtered = [q for q in filtered if q["author"] == author]
        
        topic = self.topic_filter.get()
        if topic != "Все":
            filtered = [q for q in filtered if q["topic"] == topic]
        
        return filtered
    
    def generate_quote(self):
        """Генерация случайной цитаты"""
        filtered_quotes = self.get_filtered_quotes()
        
        if not filtered_quotes:
            self.quote_text.delete(1.0, tk.END)
            self.quote_text.insert(1.0, "Нет цитат, соответствующих фильтрам")
            self.quote_author.config(text="")
            return
        
        quote = random.choice(filtered_quotes)
        
        self.quote_text.delete(1.0, tk.END)
        self.quote_text.insert(1.0, f"«{quote['text']}»")
        self.quote_author.config(text=f"— {quote['author']}" + (f" (тема: {quote['topic']})" if quote['topic'] else ""))
        
        # Сохранение в историю
        history_entry = {
            "text": quote['text'],
            "author": quote['author'],
            "topic": quote['topic'],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.append(history_entry)
        self.save_history()
        self.update_history_display()
    
    def add_quote(self):
        """Добавление новой цитаты"""
        text = self.new_quote_text.get(1.0, tk.END).strip()
        author = self.new_author_entry.get().strip()
        topic = self.new_topic_entry.get().strip()
        
        # Проверка корректности ввода
        if not text:
            messagebox.showerror("Ошибка", "Поле 'Цитата' не может быть пустым!")
            return
        if not author:
            messagebox.showerror("Ошибка", "Поле 'Автор' не может быть пустым!")
            return
        if not topic:
            messagebox.showerror("Ошибка", "Поле 'Тема' не может быть пустым!")
            return
        
        new_quote = {
            "text": text,
            "author": author,
            "topic": topic
        }
        
        self.quotes.append(new_quote)
        self.save_quotes()
        self.update_filters()
        
        # Очистка полей
        self.new_quote_text.delete(1.0, tk.END)
        self.new_author_entry.delete(0, tk.END)
        self.new_topic_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", f"Цитата '{text[:50]}...' успешно добавлена!")
    
    def update_history_display(self):
        """Обновление отображения истории"""
        self.history_listbox.delete(0, tk.END)
        
        for entry in reversed(self.history):
            display_text = f"[{entry['timestamp']}] {entry['text'][:60]}... — {entry['author']}"
            self.history_listbox.insert(tk.END, display_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteGenerator(root)
    root.mainloop()
