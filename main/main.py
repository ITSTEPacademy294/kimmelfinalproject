
import tkinter as tk
from tkinter import messagebox, simpledialog
import sqlite3
import requests
from bs4 import BeautifulSoup

# Підключення до бази даних
db = sqlite3.connect("movies.db")
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    url TEXT
)
""")

db.commit()


# Додавання сайту
def add_site():
    name = simpledialog.askstring("Новий сайт", "Введи назву сайту:")
    if not name:
        return

    url = simpledialog.askstring("Новий сайт", "Введи посилання:")
    if not url:
        return

    if not url.startswith(("http://", "https://")):
        messagebox.showerror("Помилка", "Посилання має починатися з http:// або https://")
        return

    cursor.execute(
        "INSERT INTO sites (name, url) VALUES (?, ?)",
        (name, url)
    )
    db.commit()

    messagebox.showinfo("Успіх", "Сайт додано!")


# Перегляд сайтів
def show_sites():
    cursor.execute("SELECT name, url FROM sites")
    sites = cursor.fetchall()

    window = tk.Toplevel(root)
    window.title("Мої сайти")
    window.geometry("500x300")

    for name, url in sites:
        tk.Label(
            window,
            text=name + " — " + url,
            wraplength=450
        ).pack(anchor="w", padx=10, pady=5)


# Очищення бази даних
def clear_database():
    answer = messagebox.askyesno(
        "Очищення",
        "Ти точно хочеш видалити всі сайти?"
    )

    if answer:
        cursor.execute("DELETE FROM sites")
        db.commit()
        messagebox.showinfo("Успіх", "Базу даних очищено!")


# Пошук інформації
def search():
    query = search_entry.get().strip()

    if not query:
        messagebox.showwarning("Увага", "Введи назву фільму!")
        return

    cursor.execute("SELECT name, url FROM sites")
    sites = cursor.fetchall()

    if not sites:
        messagebox.showwarning("Увага", "Спочатку додай сайти!")
        return

    results = []

    for name, url in sites:
        try:
            response = requests.get(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=10
            )

            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            text = soup.get_text(" ", strip=True)

            count = text.lower().count(query.lower())

            if count > 0:
                results.append((name, url, count))

        except requests.RequestException:
            continue

    # Сортування за кількістю збігів
    results.sort(key=lambda item: item[2], reverse=True)

    # Очищення старих результатів
    result_list.delete(0, tk.END)

    if not results:
        result_list.insert(tk.END, "Нічого не знайдено!")
        return

    for name, url, count in results:
        result_list.insert(
            tk.END,
            f"{name} | Збігів: {count} | {url}"
        )


# Створення вікна
root = tk.Tk()
root.title("MovieSearch")
root.geometry("750x550")
root.configure(bg="#20232A")

# Заголовок
title = tk.Label(
    root,
    text="MovieSearch",
    font=("Arial", 26, "bold"),
    fg="white",
    bg="#20232A"
)
title.pack(pady=20)

# Поле пошуку
search_entry = tk.Entry(
    root,
    font=("Arial", 15),
    width=40
)
search_entry.pack(pady=10)

# Кнопка пошуку
search_button = tk.Button(
    root,
    text="Знайти фільм",
    font=("Arial", 12),
    command=search,
    bg="#4CAF50",
    fg="white",
    width=20
)
search_button.pack(pady=10)

# Результати
result_label = tk.Label(
    root,
    text="Результати пошуку:",
    font=("Arial", 14, "bold"),
    fg="white",
    bg="#20232A"
)
result_label.pack(pady=10)

result_list = tk.Listbox(
    root,
    width=85,
    height=12,
    font=("Arial", 10)
)
result_list.pack(pady=10)

# Кнопки керування
buttons = tk.Frame(root, bg="#20232A")
buttons.pack(pady=15)

tk.Button(
    buttons,
    text="Додати сайт",
    command=add_site,
    width=15
).grid(row=0, column=0, padx=5)

tk.Button(
    buttons,
    text="Мої сайти",
    command=show_sites,
    width=15
).grid(row=0, column=1, padx=5)

tk.Button(
    buttons,
    text="Очистити БД",
    command=clear_database,
    width=15
).grid(row=0, column=2, padx=5)

# Запуск програми
root.mainloop()

db.close()


# Приклад фільму і сайтів:
# KPop Demon Hunters

# Wikipedia - https://en.wikipedia.org/wiki/KPop_Demon_Hunters
# Netflix - https://www.netflix.com/ua/title/81498621
# Fandom - https://kpop-demon-hunters.fandom.com/wiki/KPop_Demon_Hunters_(Film)
