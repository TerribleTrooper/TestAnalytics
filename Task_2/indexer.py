import sqlite3
import csv


DB = "search.db"


def main():

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # Таблица с полнотекстовым поиском
    cur.execute("""
    CREATE VIRTUAL TABLE IF NOT EXISTS docs
    USING fts5(filename, type, content)
    """)

    # Загрузка CSV
    with open("result.csv", encoding="utf-8") as f:

        reader = csv.DictReader(f)

        for row in reader:

            cur.execute("""
            INSERT INTO docs VALUES (?, ?, ?)
            """, (
                row["filename"],
                row["type"],
                row["content"]
            ))

    conn.commit()

    print("Данные загружены")

    # Пример поиска
    while True:

        q = input("Поиск (exit для выхода): ")

        if q == "exit":
            break

        cur.execute("""
        SELECT filename FROM docs
        WHERE content MATCH ?
        """, (q,))

        for row in cur.fetchall():
            print(row[0])


if __name__ == "__main__":
    main()