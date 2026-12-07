import matplotlib
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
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


def save_chart(fig, ax, title, x_label, y_label, filename):
    ax.set_title(title)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    fig.savefig(ROOT / "charts" / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


def save_charts(rows, by_city, by_month):
    cities = sorted(by_city)
    months = sorted(by_month)

    fig, ax = plt.subplots(figsize=(10, 4))
    for city in cities:
        values = [by_month[month].get(city, 0) for month in months]
        ax.plot(months, values, label=city)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.legend()
    save_chart(fig, ax, "Осадки по месяцам", "Месяц", "Осадки, мм", "by_month.png")

    fig, ax = plt.subplots()
    bars = ax.bar(cities, [by_city[city] for city in cities])
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_ylim(0, max(by_city.values()) * 1.12)
    save_chart(fig, ax, "Сумма осадков за 2012–2015 годы", "Город", "Осадки, мм", "by_city.png")

    fig, ax = plt.subplots()
    daily_rain = [row["precipitation"] for row in rows]
    ax.hist(daily_rain, bins=24, edgecolor="white")
    save_chart(fig, ax, "Распределение суточных осадков", "Осадки за день, мм",
               "Число наблюдений", "precipitation_histogram.png")

    fig, ax = plt.subplots()
    for city in cities:
        city_rows = [row for row in rows if row["location"] == city]
        minimums = [row["temp_min"] for row in city_rows]
        maximums = [row["temp_max"] for row in city_rows]
        ax.scatter(minimums, maximums, s=9, alpha=0.35, label=city)
    ax.legend()
    save_chart(fig, ax, "Минимум и максимум температуры за сутки", "Минимум, °C",
               "Максимум, °C", "temperatures_scatter.png")


def main():
    matplotlib.use("Agg")
    rows = load_data()
    by_city = sum_by_city(rows)
    by_month = sum_by_month(rows)
    output = format_results(rows, by_city, by_month)
    results = ROOT / "results"
    with open(results / "answers.txt", "w", encoding="utf-8") as file:
        file.write(output)
    print(output)
    save_charts(rows, by_city, by_month)


if __name__ == "__main__":
    main()
