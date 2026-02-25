"""
Анализ финансовых транзакций и клиентов
Автор: <Твоё имя>
Дата: <Дата>

Описание:
- Очистка данных
- Анализ транзакций
- Объединение с клиентами
- Визуализация
- Прогнозирование
"""

# ===============================
# Импорт библиотек
# ===============================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression


# ===============================
# Загрузка данных
# ===============================

print("Загрузка данных...")

transactions = pd.read_excel("transactions_data.xlsx")
clients = pd.read_json("clients_data.json")


# ===============================
# Очистка данных транзакций
# ===============================

print("Очистка данных транзакций...")

# 1. Удаление дубликатов
transactions = transactions.drop_duplicates(subset="transaction_id")

# 2. Приведение даты к формату datetime
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"],
    errors="coerce"
)

# 3. Удаление строк с критическими пропусками
transactions = transactions.dropna(
    subset=["transaction_id", "client_id", "amount", "transaction_date"]
)

# 4. Удаление нулевых и отрицательных сумм
transactions = transactions[transactions["amount"] > 0]

# 5. Очистка строковых полей
text_columns = ["service", "payment_method", "city", "consultant"]

for col in text_columns:
    transactions[col] = transactions[col].astype(str).str.strip()


# ===============================
# Очистка данных клиентов
# ===============================

print("Очистка данных клиентов...")

# Удаляем клиентов без id
clients = clients.dropna(subset=["id"])

# Приведение возраста
clients["age"] = pd.to_numeric(clients["age"], errors="coerce")

# Приведение капитала
clients["net_worth"] = pd.to_numeric(clients["net_worth"], errors="coerce")


# ===============================
# Анализ данных
# ===============================

print("Анализ данных...")

# ТОП-5 услуг
top_services = (
    transactions["service"]
    .value_counts()
    .head(5)
)

# Средний чек по городам
avg_by_city = (
    transactions
    .groupby("city")["amount"]
    .mean()
    .sort_values(ascending=False)
)

# Выручка по услугам
revenue_by_service = (
    transactions
    .groupby("service")["amount"]
    .sum()
    .sort_values(ascending=False)
)

# Самая прибыльная услуга
top_revenue_service = revenue_by_service.index[0]

# Распределение способов оплаты
payment_distribution = (
    transactions["payment_method"]
    .value_counts(normalize=True) * 100
)

# Выручка за последний месяц
last_month = transactions["transaction_date"].max() - pd.DateOffset(months=1)

last_month_revenue = transactions[
    transactions["transaction_date"] >= last_month
]["amount"].sum()


# ===============================
# Объединение данных
# ===============================

print("Объединение данных...")

merged = transactions.merge(
    clients,
    left_on="client_id",
    right_on="id",
    how="left"
)


# ===============================
# Категоризация по капиталу
# ===============================

def capital_category(value):
    """
    Определяет категорию капитала клиента
    """
    if pd.isna(value):
        return "Неизвестно"
    elif value < 100_000:
        return "Низкий капитал"
    elif value <= 1_000_000:
        return "Средний капитал"
    else:
        return "Высокий капитал"


merged["capital_level"] = merged["net_worth"].apply(capital_category)


# Выручка по сегментам
revenue_by_segment = (
    merged
    .groupby("capital_level")["amount"]
    .sum()
    .sort_values(ascending=False)
)


# ===============================
# Визуализация
# ===============================

print("Построение графиков...")

# Средний чек по возрасту
avg_by_age = (
    merged
    .groupby("age")["amount"]
    .mean()
)

plt.figure(figsize=(14, 10))

# 1. Распределение сумм
plt.subplot(2, 2, 1)
plt.hist(transactions["amount"], bins=30)
plt.title("Распределение сумм транзакций")

# 2. Выручка по услугам
plt.subplot(2, 2, 2)
revenue_by_service.plot(kind="bar")
plt.title("Выручка по услугам")

# 3. Средний чек по возрасту
plt.subplot(2, 2, 3)
avg_by_age.plot()
plt.title("Средний чек по возрасту")

plt.tight_layout()
plt.show()


# ===============================
# Прогнозирование
# ===============================

print("Прогнозирование...")

# Агрегация по месяцам
try:
    monthly = (
        transactions
        .set_index("transaction_date")
        .resample("ME")["amount"]
        .sum()
        .reset_index()
    )
except Exception as e:
    print("Ошибка при агрегации по месяцам:", e)

# Нумерация месяцев
monthly["month_num"] = range(len(monthly))

# Обучение модели
model = LinearRegression()
model.fit(monthly[["month_num"]], monthly["amount"])

# Прогноз
next_month = pd.DataFrame({
    "month_num": [len(monthly)]
})

forecast = model.predict(next_month)


# ===============================
# Вывод результатов
# ===============================

print("\n===== РЕЗУЛЬТАТЫ АНАЛИЗА =====")

print("\nТОП-5 услуг:")
print(top_services)

print("\nТОП-10 городов по среднему чеку:")
print(avg_by_city.head(10))

print("\nСамая прибыльная услуга:")
print(top_revenue_service)

print("\nРаспределение способов оплаты (%):")
print(payment_distribution)

print("\nВыручка за последний месяц:")
print(round(last_month_revenue, 2))

print("\nВыручка по сегментам клиентов:")
print(revenue_by_segment)

print("\nПрогноз выручки на следующий месяц:")
print(round(forecast[0], 2))

print("\nАнализ завершён.")