import csv


def load_urchin_data(filepath):
    """Читает CSV с данными о морских ежах и возвращает список словарей."""
    records = []

    with open(filepath, mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Нормализуем имена ключей на случай разного регистра в файле
            clean_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}

            try:
                year = int(clean_row["year"])
                month = int(clean_row["month"])
                date_str = clean_row["date"]
                site = clean_row["site"]
                species = clean_row.get("common_name") or clean_row.get("scientific_name", "Unknown")
                size_mm = float(clean_row["size"])
                count = int(float(clean_row["count"]))
            except (KeyError, ValueError):
                continue

            # В датасете SBC LTER пропуски кодируются как -99999
            if size_mm <= 0 or count <= 0 or year <= 0:
                continue

            records.append({
                "year": year,
                "month": month,
                "date": date_str,
                "site": site,
                "species": species,
                "size_mm": size_mm,
                "count": count,
            })

    return records