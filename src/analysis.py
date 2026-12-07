import numpy as np
from load_data import ROOT, load_data

def sum_by_city(rows):
    totals = {}
    for row in rows:
        city = row["location"]
        totals[city] = totals.get(city, 0) + row["precipitation"]
    return totals

def sum_by_month(rows):
    totals = {}
    for row in rows:
        month = row["date"].replace(day=1)
        city = row["location"]
        if month not in totals:
            totals[month] = {}
        totals[month][city] = totals[month].get(city, 0) + row["precipitation"]
    return totals

def average_temperature_range(rows):
    ranges = [row["temp_max"] - row["temp_min"] for row in rows]
    return sum(ranges) / len(ranges)

def numpy_results(rows):
    precipitation = np.array([row["precipitation"] for row in rows])
    temperatures = np.array([(row["temp_min"], row["temp_max"]) for row in rows])
    average = precipitation.mean()
    above_mean = precipitation[precipitation > average]
    return [
        "NumPy",
        f"Форма массива осадков: {precipitation.shape}",
        f"Среднее: {average:.2f} мм",
        f"Максимум: {precipitation.max():.1f} мм",
        f"Наблюдений выше среднего: {above_mean.size}",
        f"Форма таблицы температур: {temperatures.shape}",
        f"Первые три строки (минимум, максимум), °C:\n{temperatures[:3, :2]}",
    ]

def format_results(rows, by_city, by_month):
    cities = sorted(by_city, key=by_city.get, reverse=True)
    leader, second = cities
    mean_range = average_temperature_range(rows)
    lines = [
        f"Прочитано строк: {len(rows)}",
        f"Сумма осадков по двум городам: {sum(by_city.values()):.1f} мм",
        f"Город с наибольшей суммой осадков: {leader}",
        f"Сравнение: {leader} — {by_city[leader]:.1f} мм, "
        f"{second} — {by_city[second]:.1f} мм. Разница — "
        f"{by_city[leader] - by_city[second]:.1f} мм",
        f"Средний суточный перепад температур: {mean_range:.2f} °C",
        "",
        "Осадки по месяцам (мм)",
        f"Месяц | {leader} | {second}",
    ]
    for month in sorted(by_month):
        totals = by_month[month]
        lines.append(f"{month} | {totals.get(leader, 0):.1f} | {totals.get(second, 0):.1f}")
    lines.append("")
    lines.extend(numpy_results(rows))
    return "\n".join(lines) + "\n"

def main():
    rows = load_data()
    by_city = sum_by_city(rows)
    by_month = sum_by_month(rows)
    output = format_results(rows, by_city, by_month)
    results = ROOT / "results"
    with open(results / "answers.txt", "w", encoding="utf-8") as file:
        file.write(output)
    print(output)

if __name__ == "__main__":
    main()
