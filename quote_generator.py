import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
from datetime import datetime

class QuoteGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных цитат")
        self.root.geometry("600x550")
        
        # Загрузка данных
        self.quotes = self.load_quotes()
        self.history = self.load_history()
        
        # Создание интерфейса
        self.create_widgets()
        self.update_filters()
        
        # Первая цитата
        self.generate_quote()
    
    def load_quotes(self):
        """Загрузка цитат из файла"""
        default_quotes = [
            {"text": "Будь изменением, которое ты хочешь видеть в мире.", "author": "Махатма Ганди", "topic": "Мотивация"},
            {"text": "Жизнь — это то, что с тобой происходит, пока ты строишь планы.", "author": "Джон Леннон", "topic": "Жизнь"},
            {"text": "Единственный способ делать великую работу — любить то, что ты делаешь.", "author": "Стив Джобс", "topic": "Работа"},
            {"text": "Не жди. Время никогда не будет идеальным.", "author": "Наполеон Хилл", "topic": "Мотивация"},
            {"text": "Знание — сила.", "author": "Фрэнсис Бэкон", "topic": "Знание"}
        ]
        
        if os.path.exists("quotes.json"):
            with open("quotes.json", "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            self.save_quotes(default_quotes)
            return default_quotes
    
    def save_quotes(self, quotes):
        with open("quotes.json", "w", encoding="utf-8") as f:
            json.dump(quotes, f, ensure_ascii=False, indent=2)
    
    def load_history(self):
        if os.path.exists("history.json"):
            with open("history.json", "r", encoding="utf-8") as f:
                return json.load(f)
        return []
    
    def save_history(self):
        with open("history.json", "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def create_widgets(self):
        # Рамка для цитаты
        quote_frame = ttk.LabelFrame(self.root, text="Случайная цитата", padding=10)
        quote_frame.pack(fill=tk.BOTH, expand=False, padx=10, pady=5)
        
        self.quote_label = tk.Label(quote_frame, text="", wraplength=550, font=("Arial", 12), justify="center")
        self.quote_label.pack(pady=10)
        
        self.author_label = tk.Label(quote_frame, text="", font=("Arial", 10, "italic"), fg="gray")
        self.author_label.pack()
        
        # Кнопка генерации
        self.generate_btn = tk.Button(self.root, text="🎲 Сгенерировать цитату", command=self.generate_quote, 
                                      bg="#4CAF50", fg="white", font=("Arial", 11), padx=20, pady=5)
        self.generate_btn.pack(pady=10)
        
        # Фильтры
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(filter_frame, text="Автор:").grid(row=0, column=0, padx=5)
        self.author_filter = ttk.Combobox(filter_frame, width=30)
        self.author_filter.grid(row=0, column=1, padx=5)
        self.author_filter.bind("<<ComboboxSelected>>", lambda e: self.generate_quote())
        
        tk.Label(filter_frame, text="Тема:").grid(row=1, column=0, padx=5)
        self.topic_filter = ttk.Combobox(filter_frame, width=30)
        self.topic_filter.grid(row=1, column=1, padx=5)
        self.topic_filter.bind("<<ComboboxSelected>>", lambda e: self.generate_quote())
        
        tk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters).grid(row=2, column=0, columnspan=2, pady=5)
        
        # Добавление цитаты
        add_frame = ttk.LabelFrame(self.root, text="Добавить новую цитату", padding=10)
        add_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(add_frame, text="Цитата:").grid(row=0, column=0, sticky="nw", padx=5)
        self.new_quote = tk.Text(add_frame, height=3, width=50)
        self.new_quote.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Автор:").grid(row=1, column=0, padx=5)
        self.new_author = tk.Entry(add_frame, width=47)
        self.new_author.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Тема:").grid(row=2, column=0, padx=5)
        self.new_topic = tk.Entry(add_frame, width=47)
        self.new_topic.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Button(add_frame, text="➕ Добавить цитату", command=self.add_quote, bg="#2196F3", fg="white").grid(row=3, column=0, columnspan=2, pady=5)
        
        # История
        history_frame = ttk.LabelFrame(self.root, text="История", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = tk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_list = tk.Listbox(history_frame, yscrollcommand=scrollbar.set, height=6)
        self.history_list.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.history_list.yview)
    
    def update_filters(self):
        authors = sorted(set(q["author"] for q in self.quotes))
        topics = sorted(set(q["topic"] for q in self.quotes))
        
        self.author_filter["values"] = ["Все"] + authors
        self.topic_filter["values"] = ["Все"] + topics
        
        if not self.author_filter.get():
            self.author_filter.set("Все")
        if not self.topic_filter.get():
            self.topic_filter.set("Все")
    
    def reset_filters(self):
        self.author_filter.set("Все")
        self.topic_filter.set("Все")
        self.generate_quote()
    
    def get_filtered_quotes(self):
        filtered = self.quotes.copy()
        
        author = self.author_filter.get()
        if author != "Все":
            filtered = [q for q in filtered if q["author"] == author]
        
        topic = self.topic_filter.get()
        if topic != "Все":
            filtered = [q for q in filtered if q["topic"] == topic]
        
        return filtered
    
    def generate_quote(self):
        filtered = self.get_filtered_quotes()
        
        if not filtered:
            self.quote_label.config(text="Нет цитат по выбранным фильтрам")
            self.author_label.config(text="")
            return
        
        quote = random.choice(filtered)
        
        self.quote_label.config(text=f"«{quote['text']}»")
        self.author_label.config(text=f"— {quote['author']} (тема: {quote['topic']})")
        
        # Сохраняем в историю
        self.history.append({
            "text": quote['text'],
            "author": quote['author'],
            "topic": quote['topic'],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.save_history()
        self.update_history()
    
    def add_quote(self):
        text = self.new_quote.get("1.0", tk.END).strip()
        author = self.new_author.get().strip()
        topic = self.new_topic.get().strip()
        
        # Проверка на пустые поля
        if not text:
            messagebox.showerror("Ошибка", "Поле 'Цитата' не может быть пустым!")
            return
        if not author:
            messagebox.showerror("Ошибка", "Поле 'Автор' не может быть пустым!")
            return
        if not topic:
            messagebox.showerror("Ошибка", "Поле 'Тема' не может быть пустым!")
            return
        
        # Добавляем
        self.quotes.append({"text": text, "author": author, "topic": topic})
        self.save_quotes(self.quotes)
        
        # Очищаем поля
        self.new_quote.delete("1.0", tk.END)
        self.new_author.delete(0, tk.END)
        self.new_topic.delete(0, tk.END)
        
        # Обновляем фильтры
        self.update_filters()
        
        messagebox.showinfo("Успех", "Цитата добавлена!")
        self.generate_quote()
    
    def update_history(self):
        self.history_list.delete(0, tk.END)
        for entry in reversed(self.history):
            self.history_list.insert(tk.END, f"[{entry['timestamp']}] {entry['text'][:50]}... — {entry['author']}")

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteGenerator(root)
    root.mainloop()
