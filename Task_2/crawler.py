import os
import csv
import zipfile

import pandas as pd
from docx import Document


# Чтение txt
def read_txt(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


# Чтение docx
def read_docx(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


# Чтение xlsx
def read_xlsx(path):
    df = pd.read_excel(path)
    return df.to_string()


# Распаковка zip
def extract_zip(path, out_dir):
    with zipfile.ZipFile(path) as z:
        z.extractall(out_dir)


def main():

    storage = "storage"
    result = []

    for root, _, files in os.walk(storage):

        for file in files:

            path = os.path.join(root, file)
            ext = file.split(".")[-1].lower()

            text = ""

            try:

                if ext == "txt":
                    text = read_txt(path)

                elif ext == "docx":
                    text = read_docx(path)

                elif ext == "xlsx":
                    text = read_xlsx(path)

                elif ext == "zip":
                    extract_zip(path, root)

                else:
                    continue

            except Exception as e:
                print("Ошибка:", file, e)
                continue

            result.append([
                file,
                ext,
                text
            ])

    # Сохраняем CSV
    with open("result.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "type", "content"])
        writer.writerows(result)

    print("Готово. Создан result.csv")


if __name__ == "__main__":
    main()