import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime
from typing import List, Dict
import csv

class Book:
    """Класс для представления книги"""
    def __init__(self, book_id: int, title: str, author: str, year: int, 
                 genre: str, isbn: str, available: bool = True):
        self.id = book_id
        self.title = title
        self.author = author
        self.year = year
        self.genre = genre
        self.isbn = isbn
        self.available = available
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'year': self.year,
            'genre': self.genre,
            'isbn': self.isbn,
            'available': self.available
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Book':
        return Book(
            data['id'], data['title'], data['author'],
            data['year'], data['genre'], data['isbn'], data['available']
        )

class LibraryCatalog:
    """Класс для управления каталогом библиотеки"""
    def __init__(self, data_file: str = 'library_data.json'):
        self.data_file = data_file
        self.books: List[Book] = []
        self.load_data()
        self.search_cache = {}
    
    def load_data(self):
        """Загрузка данных из файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.books = [Book.from_dict(book) for book in data]
            except Exception as e:
                print(f"Ошибка загрузки данных: {e}")
                self.create_sample_data()
        else:
            self.create_sample_data()
    
    def save_data(self):
        """Сохранение данных в файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump([book.to_dict() for book in self.books], f, 
                         ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения данных: {e}")
            return False
    
    def create_sample_data(self):
        """Создание тестовых данных"""
        sample_books = [
            Book(1, "Война и мир", "Лев Толстой", 1869, "Роман", "978-5-17-123456-7"),
            Book(2, "Преступление и наказание", "Федор Достоевский", 1866, "Роман", "978-5-17-123456-8"),
            Book(3, "Мастер и Маргарита", "Михаил Булгаков", 1967, "Роман", "978-5-17-123456-9"),
            Book(4, "Евгений Онегин", "Александр Пушкин", 1833, "Поэма", "978-5-17-123457-0"),
            Book(5, "Анна Каренина", "Лев Толстой", 1877, "Роман", "978-5-17-123457-1"),
            Book(6, "Идиот", "Федор Достоевский", 1869, "Роман", "978-5-17-123457-2"),
            Book(7, "Мертвые души", "Николай Гоголь", 1842, "Поэма", "978-5-17-123457-3"),
            Book(8, "Отцы и дети", "Иван Тургенев", 1862, "Роман", "978-5-17-123457-4"),
            Book(9, "Белая гвардия", "Михаил Булгаков", 1924, "Роман", "978-5-17-123457-5"),
            Book(10, "Капитанская дочка", "Александр Пушкин", 1836, "Повесть", "978-5-17-123457-6"),
        ]
        self.books = sample_books
        self.save_data()
    
    def add_book(self, book: Book) -> bool:
        """Добавление книги в каталог"""
        self.books.append(book)
        self.search_cache.clear()
        return self.save_data()
    
    def update_book(self, book_id: int, updated_book: Book) -> bool:
        """Обновление информации о книге"""
        for i, book in enumerate(self.books):
            if book.id == book_id:
                self.books[i] = updated_book
                self.search_cache.clear()
                return self.save_data()
        return False
    
    def delete_book(self, book_id: int) -> bool:
        """Удаление книги из каталога"""
        self.books = [book for book in self.books if book.id != book_id]
        self.search_cache.clear()
        return self.save_data()
    
    def search(self, query: str, field: str = 'all') -> List[Book]:
        """Поиск книг с кешированием результатов"""
        cache_key = f"{query}_{field}"
        if cache_key in self.search_cache:
            return self.search_cache[cache_key]
        
        query = query.lower().strip()
        if not query:
            return self.books
        
        results = []
        for book in self.books:
            if field == 'all':
                if (query in book.title.lower() or 
                    query in book.author.lower() or 
                    query in book.genre.lower() or 
                    query in book.isbn.lower()):
                    results.append(book)
            elif field == 'title' and query in book.title.lower():
                results.append(book)
            elif field == 'author' and query in book.author.lower():
                results.append(book)
            elif field == 'genre' and query in book.genre.lower():
                results.append(book)
            elif field == 'isbn' and query in book.isbn.lower():
                results.append(book)
        
        self.search_cache[cache_key] = results
        return results
    
    def filter_books(self, year_from: int = None, year_to: int = None, 
                    available_only: bool = False) -> List[Book]:
        """Фильтрация книг по параметрам"""
        filtered = self.books
        
        if year_from:
            filtered = [book for book in filtered if book.year >= year_from]
        if year_to:
            filtered = [book for book in filtered if book.year <= year_to]
        if available_only:
            filtered = [book for book in filtered if book.available]
        
        return filtered
    
    def get_statistics(self) -> Dict:
        """Получение статистики по каталогу"""
        total = len(self.books)
        available = sum(1 for book in self.books if book.available)
        genres = {}
        authors = {}
        
        for book in self.books:
            genres[book.genre] = genres.get(book.genre, 0) + 1
            authors[book.author] = authors.get(book.author, 0) + 1
        
        return {
            'total': total,
            'available': available,
            'borrowed': total - available,
            'genres': genres,
            'authors': authors
        }
    
    def get_next_id(self) -> int:
        """Получение следующего доступного ID"""
        if not self.books:
            return 1
        return max(book.id for book in self.books) + 1
    
    def export_to_csv(self, filename: str) -> bool:
        """Экспорт данных в CSV"""
        try:
            # Добавляем BOM (Byte Order Mark) для корректного отображения в Excel
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f, delimiter=';')  # Используем ; как разделитель для Excel
                writer.writerow(['ID', 'Название', 'Автор', 'Год', 'Жанр', 'ISBN', 'Доступна'])
                for book in self.books:
                    writer.writerow([
                        book.id, book.title, book.author, book.year,
                        book.genre, book.isbn, 'Да' if book.available else 'Нет'
                    ])
            return True
        except Exception as e:
            print(f"Ошибка экспорта: {e}")
            return False

class LibraryGUI:
    """Графический интерфейс для библиотечного каталога"""
    def __init__(self, root):
        self.root = root
        self.root.title("📚 Электронный каталог библиотеки")
        self.root.geometry("1200x700")
        self.root.minsize(900, 600)
        
        # Настройка стиля
        self.setup_styles()
        
        # Установка иконки и цветовой схемы
        self.root.configure(bg='#f0f0f0')
        
        self.catalog = LibraryCatalog()
        self.current_filter = None
        
        self.setup_ui()
        self.refresh_table()
    
    def setup_styles(self):
        """Настройка стилей интерфейса"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Цветовая палитра
        bg_color = '#ffffff'
        fg_color = '#2c3e50'
        accent_color = '#3498db'
        hover_color = '#2980b9'
        
        # Стиль для фреймов
        style.configure('Card.TFrame', background='#ffffff', relief='flat')
        
        # Стиль для кнопок
        style.configure('Accent.TButton',
                       background=accent_color,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       padding=(15, 8))
        style.map('Accent.TButton',
                 background=[('active', hover_color)])
        
        # Стиль для Entry
        style.configure('Custom.TEntry',
                       fieldbackground='white',
                       borderwidth=1,
                       relief='solid')
        
        # Стиль для Treeview
        style.configure('Custom.Treeview',
                       background='white',
                       foreground=fg_color,
                       rowheight=30,
                       fieldbackground='white',
                       borderwidth=0)
        style.configure('Custom.Treeview.Heading',
                       background='#34495e',
                       foreground='white',
                       relief='flat',
                       borderwidth=0,
                       font=('Arial', 10, 'bold'))
        style.map('Custom.Treeview.Heading',
                 background=[('active', '#2c3e50')])
        style.map('Custom.Treeview',
                 background=[('selected', accent_color)],
                 foreground=[('selected', 'white')])
    
    def setup_ui(self):
        """Создание элементов интерфейса"""
        # Основной контейнер
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        header_frame = tk.Frame(main_container, bg='#2c3e50', height=80)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="📚 ЭЛЕКТРОННЫЙ КАТАЛОГ БИБЛИОТЕКИ",
                              font=('Arial', 20, 'bold'), bg='#2c3e50', fg='white')
        title_label.pack(pady=20)
        
        # Карточка поиска
        search_card = tk.Frame(main_container, bg='white', relief='flat', bd=0)
        search_card.pack(fill=tk.X, pady=(0, 10))
        
        # Внутренний padding для карточки поиска
        search_inner = tk.Frame(search_card, bg='white')
        search_inner.pack(fill=tk.X, padx=20, pady=15)
        
        # Поиск
        search_label = tk.Label(search_inner, text="🔍 Поиск:", font=('Arial', 10, 'bold'),
                               bg='white', fg='#2c3e50')
        search_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.perform_search())
        search_entry = ttk.Entry(search_inner, textvariable=self.search_var, width=35,
                                font=('Arial', 10), style='Custom.TEntry')
        search_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(search_inner, text="Поле:", font=('Arial', 9),
                 background='white').pack(side=tk.LEFT, padx=(15, 5))
        self.search_field = tk.StringVar(value='all')
        
        # Русские названия полей
        field_options = {
            'Все поля': 'all',
            'Название': 'title',
            'Автор': 'author',
            'Жанр': 'genre',
            'ISBN': 'isbn'
        }
        self.field_display_to_value = field_options
        self.field_value_to_display = {v: k for k, v in field_options.items()}
        
        field_combo = ttk.Combobox(search_inner, textvariable=self.search_field, 
                                   values=list(field_options.keys()), 
                                   width=12, state='readonly', font=('Arial', 9))
        field_combo.set('Все поля')
        field_combo.pack(side=tk.LEFT, padx=5)
        field_combo.bind('<<ComboboxSelected>>', lambda e: self.perform_search())
        
        # Разделитель
        separator = tk.Frame(search_inner, bg='#ecf0f1', width=2, height=25)
        separator.pack(side=tk.LEFT, padx=15)
        
        # Фильтры
        filter_label = tk.Label(search_inner, text="📅 Год:", font=('Arial', 9),
                               bg='white', fg='#2c3e50')
        filter_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.year_from = tk.StringVar()
        year_from_entry = ttk.Entry(search_inner, textvariable=self.year_from, width=8,
                                    font=('Arial', 9), style='Custom.TEntry')
        year_from_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(search_inner, text="-", background='white').pack(side=tk.LEFT, padx=3)
        
        self.year_to = tk.StringVar()
        year_to_entry = ttk.Entry(search_inner, textvariable=self.year_to, width=8,
                                  font=('Arial', 9), style='Custom.TEntry')
        year_to_entry.pack(side=tk.LEFT, padx=2)
        
        self.available_only = tk.BooleanVar()
        ttk.Checkbutton(search_inner, text="✓ Только доступные", 
                       variable=self.available_only, style='Custom.TCheckbutton').pack(side=tk.LEFT, padx=15)
        
        ttk.Button(search_inner, text="Применить", style='Accent.TButton',
                  command=self.apply_filter).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_inner, text="Сбросить", 
                  command=self.reset_filter).pack(side=tk.LEFT, padx=5)
        
        # Панель кнопок управления
        button_card = tk.Frame(main_container, bg='white', relief='flat')
        button_card.pack(fill=tk.X, pady=(0, 10))
        
        button_inner = tk.Frame(button_card, bg='white')
        button_inner.pack(fill=tk.X, padx=20, pady=12)
        
        buttons = [
            ("➕ Добавить книгу", self.add_book, '#27ae60'),
            ("✏️ Редактировать", self.edit_book, '#3498db'),
            ("🗑️ Удалить", self.delete_book, '#e74c3c'),
            ("📊 Статистика", self.show_statistics, '#9b59b6'),
            ("💾 Экспорт в CSV", self.export_csv, '#34495e')
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(button_inner, text=text, command=command,
                          bg=color, fg='white', font=('Arial', 10, 'bold'),
                          relief='flat', padx=20, pady=8, cursor='hand2',
                          activebackground=self.darken_color(color),
                          activeforeground='white', bd=0)
            btn.pack(side=tk.LEFT, padx=5)
            # Эффект при наведении
            btn.bind('<Enter>', lambda e, b=btn, c=color: b.config(bg=self.darken_color(c)))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.config(bg=c))
        
        # Таблица с книгами (карточка)
        table_card = tk.Frame(main_container, bg='white', relief='flat')
        table_card.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок таблицы
        table_header = tk.Frame(table_card, bg='#34495e', height=40)
        table_header.pack(fill=tk.X)
        table_header.pack_propagate(False)
        
        tk.Label(table_header, text="📋 СПИСОК КНИГ", font=('Arial', 11, 'bold'),
                bg='#34495e', fg='white').pack(side=tk.LEFT, padx=20, pady=10)
        
        # Контейнер для таблицы
        table_container = tk.Frame(table_card, bg='white')
        table_container.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ('ID', 'Название', 'Автор', 'Год', 'Жанр', 'ISBN', 'Доступна')
        self.tree = ttk.Treeview(table_container, columns=columns, show='headings', 
                                yscrollcommand=scrollbar.set, style='Custom.Treeview')
        scrollbar.config(command=self.tree.yview)
        
        # Настройка колонок
        column_config = {
            'ID': (50, 'center'),
            'Название': (280, 'w'),
            'Автор': (200, 'w'),
            'Год': (80, 'center'),
            'Жанр': (120, 'center'),
            'ISBN': (150, 'center'),
            'Доступна': (100, 'center')
        }
        
        for col, (width, anchor) in column_config.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=anchor)
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Чередующиеся цвета строк
        self.tree.tag_configure('oddrow', background='#f9f9f9')
        self.tree.tag_configure('evenrow', background='white')
        
        # Двойной клик для редактирования
        self.tree.bind('<Double-1>', lambda e: self.edit_book())
        
        # Статус бар
        status_frame = tk.Frame(main_container, bg='#34495e', height=35)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_var = tk.StringVar(value="✓ Готово к работе")
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                               bg='#34495e', fg='white', font=('Arial', 9),
                               anchor=tk.W)
        status_label.pack(side=tk.LEFT, padx=15, fill=tk.BOTH, expand=True)
    
    def darken_color(self, color):
        """Затемнение цвета для эффекта наведения"""
        colors = {
            '#27ae60': '#229954',
            '#3498db': '#2980b9',
            '#e74c3c': '#c0392b',
            '#9b59b6': '#8e44ad',
            '#34495e': '#2c3e50'
        }
        return colors.get(color, color)
    
    def refresh_table(self, books=None):
        """Обновление таблицы"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        books = books if books is not None else self.catalog.books
        
        for i, book in enumerate(books):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            availability = '✓ Да' if book.available else '✗ Нет'
            self.tree.insert('', tk.END, values=(
                book.id, book.title, book.author, book.year,
                book.genre, book.isbn, availability
            ), tags=(tag,))
        
        self.status_var.set(f"📚 Показано книг: {len(books)} из {len(self.catalog.books)}")
    
    def perform_search(self):
        """Выполнение поиска"""
        query = self.search_var.get()
        # Преобразуем русское название поля в английское значение
        field_display = self.search_field.get()
        field = self.field_display_to_value.get(field_display, 'all')
        results = self.catalog.search(query, field)
        self.refresh_table(results)
    
    def apply_filter(self):
        """Применение фильтров"""
        try:
            year_from = int(self.year_from.get()) if self.year_from.get() else None
            year_to = int(self.year_to.get()) if self.year_to.get() else None
            
            filtered = self.catalog.filter_books(year_from, year_to, 
                                                self.available_only.get())
            
            # Применяем поиск к отфильтрованным результатам
            if self.search_var.get():
                query = self.search_var.get().lower()
                field_display = self.search_field.get()
                field = self.field_display_to_value.get(field_display, 'all')
                filtered = [book for book in filtered 
                          if self.matches_search(book, query, field)]
            
            self.refresh_table(filtered)
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный формат года")
    
    def matches_search(self, book, query, field):
        """Проверка соответствия книги поисковому запросу"""
        if field == 'all':
            return (query in book.title.lower() or 
                   query in book.author.lower() or 
                   query in book.genre.lower() or 
                   query in book.isbn.lower())
        elif field == 'title':
            return query in book.title.lower()
        elif field == 'author':
            return query in book.author.lower()
        elif field == 'genre':
            return query in book.genre.lower()
        elif field == 'isbn':
            return query in book.isbn.lower()
        return False
    
    def reset_filter(self):
        """Сброс всех фильтров"""
        self.year_from.set('')
        self.year_to.set('')
        self.available_only.set(False)
        self.search_var.set('')
        self.refresh_table()
    
    def add_book(self):
        """Добавление новой книги"""
        dialog = BookDialog(self.root, "Добавить книгу")
        self.root.wait_window(dialog.top)
        
        if dialog.result:
            book = Book(
                self.catalog.get_next_id(),
                dialog.result['title'],
                dialog.result['author'],
                dialog.result['year'],
                dialog.result['genre'],
                dialog.result['isbn'],
                dialog.result['available']
            )
            if self.catalog.add_book(book):
                self.refresh_table()
                messagebox.showinfo("Успех", "Книга добавлена")
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить книгу")
    
    def edit_book(self):
        """Редактирование книги"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите книгу для редактирования")
            return
        
        item = self.tree.item(selection[0])
        book_id = item['values'][0]
        
        # Найти книгу
        book = next((b for b in self.catalog.books if b.id == book_id), None)
        if not book:
            return
        
        dialog = BookDialog(self.root, "Редактировать книгу", book)
        self.root.wait_window(dialog.top)
        
        if dialog.result:
            updated_book = Book(
                book_id,
                dialog.result['title'],
                dialog.result['author'],
                dialog.result['year'],
                dialog.result['genre'],
                dialog.result['isbn'],
                dialog.result['available']
            )
            if self.catalog.update_book(book_id, updated_book):
                self.refresh_table()
                messagebox.showinfo("Успех", "Книга обновлена")
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить книгу")
    
    def delete_book(self):
        """Удаление книги"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту книгу?"):
            item = self.tree.item(selection[0])
            book_id = item['values'][0]
            
            if self.catalog.delete_book(book_id):
                self.refresh_table()
                messagebox.showinfo("Успех", "Книга удалена")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить книгу")
    
    def show_statistics(self):
        """Показать статистику"""
        stats = self.catalog.get_statistics()
        
        msg = f"📚 Общее количество книг: {stats['total']}\n"
        msg += f"✅ Доступно: {stats['available']}\n"
        msg += f"📖 На руках: {stats['borrowed']}\n\n"
        msg += "🎭 Книги по жанрам:\n"
        for genre, count in sorted(stats['genres'].items()):
            msg += f"  • {genre}: {count}\n"
        msg += "\n✍️ Топ-5 авторов:\n"
        for author, count in sorted(stats['authors'].items(), key=lambda x: x[1], reverse=True)[:5]:
            msg += f"  • {author}: {count}\n"
        
        messagebox.showinfo("📊 Статистика каталога", msg)
    
    def export_csv(self):
        """Экспорт в CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Файлы CSV", "*.csv"), ("Все файлы", "*.*")],
            title="Сохранить как"
        )
        if filename:
            if self.catalog.export_to_csv(filename):
                messagebox.showinfo("✅ Успешно", f"Данные экспортированы в файл:\n{filename}")
            else:
                messagebox.showerror("❌ Ошибка", "Не удалось экспортировать данные")

class BookDialog:
    """Диалоговое окно для добавления/редактирования книги"""
    def __init__(self, parent, title, book=None):
        self.result = None
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.geometry("450x420")
        self.top.transient(parent)
        self.top.grab_set()
        self.top.configure(bg='#f0f0f0')
        self.top.resizable(False, False)
        
        # Заголовок диалога
        header = tk.Frame(self.top, bg='#3498db', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        icon = "➕" if not book else "✏️"
        tk.Label(header, text=f"{icon} {title}", font=('Arial', 16, 'bold'),
                bg='#3498db', fg='white').pack(pady=15)
        
        # Основная форма
        form_frame = tk.Frame(self.top, bg='white')
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Поля ввода
        fields = [
            ('📖 Название:', 'title'),
            ('✍️ Автор:', 'author'),
            ('📅 Год издания:', 'year'),
            ('🎭 Жанр:', 'genre'),
            ('🔢 ISBN:', 'isbn')
        ]
        
        self.entries = {}
        
        for i, (label, field) in enumerate(fields):
            # Фрейм для каждого поля
            field_frame = tk.Frame(form_frame, bg='white')
            field_frame.pack(fill=tk.X, pady=8)
            
            tk.Label(field_frame, text=label, font=('Arial', 10, 'bold'),
                    bg='white', fg='#2c3e50', anchor='w', width=15).pack(side=tk.LEFT)
            
            entry = tk.Entry(field_frame, font=('Arial', 10), relief='solid',
                           bd=1, highlightthickness=1, highlightcolor='#3498db')
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
            self.entries[field] = entry
            
            if book:
                entry.insert(0, getattr(book, field))
        
        # Checkbox для доступности
        check_frame = tk.Frame(form_frame, bg='white')
        check_frame.pack(fill=tk.X, pady=15)
        
        self.available_var = tk.BooleanVar(value=book.available if book else True)
        check = tk.Checkbutton(check_frame, text="✓ Книга доступна в библиотеке",
                              variable=self.available_var, font=('Arial', 10),
                              bg='white', fg='#2c3e50', selectcolor='white',
                              activebackground='white', activeforeground='#27ae60')
        check.pack(anchor='w')
        
        # Кнопки
        button_frame = tk.Frame(self.top, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        save_btn = tk.Button(button_frame, text="💾 Сохранить", command=self.save,
                            bg='#27ae60', fg='white', font=('Arial', 13, 'bold'),
                            relief='flat', padx=40, pady=15, cursor='hand2',
                            activebackground='#229954', activeforeground='white')
        save_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 10))
        
        cancel_btn = tk.Button(button_frame, text="✗ Отмена", command=self.top.destroy,
                              bg='#95a5a6', fg='white', font=('Arial', 13, 'bold'),
                              relief='flat', padx=40, pady=15, cursor='hand2',
                              activebackground='#7f8c8d', activeforeground='white')
        cancel_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(10, 0))
        
        # Центрирование окна
        self.top.update_idletasks()
        x = (self.top.winfo_screenwidth() // 2) - (self.top.winfo_width() // 2)
        y = (self.top.winfo_screenheight() // 2) - (self.top.winfo_height() // 2)
        self.top.geometry(f'+{x}+{y}')
    
    def save(self):
        """Сохранение данных"""
        try:
            title = self.entries['title'].get().strip()
            author = self.entries['author'].get().strip()
            year = int(self.entries['year'].get())
            genre = self.entries['genre'].get().strip()
            isbn = self.entries['isbn'].get().strip()
            
            if not all([title, author, genre, isbn]):
                messagebox.showerror("Ошибка", "Все поля должны быть заполнены")
                return
            
            self.result = {
                'title': title,
                'author': author,
                'year': year,
                'genre': genre,
                'isbn': isbn,
                'available': self.available_var.get()
            }
            self.top.destroy()
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть числом")

def main():
    """Запуск приложения"""
    root = tk.Tk()
    app = LibraryGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()