def sum_by_city(rows):
    totals = {}
    for row in rows:
        city = row["location"]
        totals[city] = totals.get(city, 0) + row["precipitation"]
    return totals

def average_temperature_range(rows):
    ranges = [row["temp_max"] - row["temp_min"] for row in rows]
    return sum(ranges) / len(ranges)
