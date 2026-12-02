"""
Анализ эффективности маркетинговых акций сети фастфуда.
Данные: WA_Marketing-Campaign.csv (548 наблюдений, 7 полей).

Что делает скрипт:
1. Загружает данные и проводит разведочный анализ.
2. Считает описательную статистику продаж по акциям.
3. Проверяет значимость различий: ANOVA + попарные t-тесты.
4. Считает средние продажи по акциям и размеру рынка.
5. Экспортирует CSV для Power BI.
"""

import pandas as pd
from scipy import stats

PATH = "WA_Marketing-Campaign.csv"  # путь к файлу с данными

# ---------- 1. Загрузка и разведочный анализ ----------
df = pd.read_csv(PATH)
pd.set_option("display.float_format", "{:.2f}".format)

print("Размер данных:", df.shape)
print(df.head())
print("\nПропуски:\n", df.isna().sum())
print("\nДубликаты:", df.duplicated().sum())
print("\nРаспределение по акциям:\n", df["Promotion"].value_counts())
print("\nОписательная статистика:\n", df.describe())

# ---------- 2. Статистика продаж по акциям ----------
print("\nПродажи по акциям (описательная статистика):")
print(df.groupby("Promotion")["SalesInThousands"].describe())

print("\nСводка: среднее / медиана / ст. отклонение / размер группы:")
print(df.groupby("Promotion")["SalesInThousands"]
      .agg(["mean", "median", "std", "count"]))

# ---------- 3. Статистические тесты ----------
s1 = df.loc[df["Promotion"] == 1, "SalesInThousands"]
s2 = df.loc[df["Promotion"] == 2, "SalesInThousands"]
s3 = df.loc[df["Promotion"] == 3, "SalesInThousands"]

f_stat, p_anova = stats.f_oneway(s1, s2, s3)
print(f"\nANOVA: F = {f_stat:.2f}, p-value = {p_anova:.6f}")

print("\nПопарные сравнения (t-test):")
for a, b in [(1, 2), (1, 3), (2, 3)]:
    t, p = stats.ttest_ind(df.loc[df["Promotion"] == a, "SalesInThousands"],
                           df.loc[df["Promotion"] == b, "SalesInThousands"])
    print(f"Акция {a} vs {b}: p-value = {p:.6f}")

diff = s1.mean() - s2.mean()
print(f"\nАкция 1 даёт на {diff:.1f} тыс. больше, чем акция 2 "
      f"(+{diff / s2.mean() * 100:.0f}% к среднему)")

# ---------- 4. Разбивка по размеру рынка ----------
print("\nСредние продажи: акция x размер рынка:")
print(df.pivot_table(index="Promotion", columns="MarketSize",
                     values="SalesInThousands", aggfunc="mean").round(2))

# ---------- 5. Экспорт для Power BI ----------
df.to_csv("wa_marketing_for_bi.csv", index=False)
print("\nЭкспортировано:", df.shape)
