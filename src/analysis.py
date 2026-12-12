import os
import numpy as np
import matplotlib.pyplot as plt
from load_data import load_urchin_data


def count_rows(records):
    """1. Возвращает количество прочитанных валидных строк."""
    return len(records)


def sum_and_mean(records, field):
    """2. Считает сумму и среднее значение выбранного числового поля."""
    total = 0.0
    for item in records:
        total += item[field]
    mean_val = total / len(records) if records else 0.0
    return total, mean_val


def group_sum(records, group_field, value_field):
    """Группирует записи по категории и суммирует числовой показатель."""
    totals = {}
    for item in records:
        key = item[group_field]
        totals[key] = totals.get(key, 0) + item[value_field]
    return totals


def find_top_category(totals):
    """3. Находит категорию с максимальным значением."""
    top_name = None
    top_value = -1
    for name, val in totals.items():
        if val > top_value:
            top_value = val
            top_name = name
    return top_name, top_value


def compare_two_groups(records, group_field, group_a, group_b, value_field):
    """5. Сравнивает суммарный показатель для двух выбранных групп."""
    totals = group_sum(records, group_field, value_field)
    return totals.get(group_a, 0), totals.get(group_b, 0)


def calc_mean_biomass_index(records):
    """6. Вычисляет средний индекс размерной нагрузки (size_mm * count)."""
    if not records:
        return 0.0
    total_index = 0.0
    for item in records:
        row_index = item["size_mm"] * item["count"]
        total_index += row_index
    return total_index / len(records)


def run_numpy_block(records):
    """Выполняет анализ массивов и булеву фильтрацию в NumPy."""
    sizes = np.array([r["size_mm"] for r in records], dtype=float)
    mean_size = sizes.mean()
    max_size = sizes.max()
    above_average = sizes[sizes > mean_size]

    # Двумерная таблица: столбец 0 — диаметр (мм), столбец 1 — количество особей
    table = np.array([[r["size_mm"], r["count"]] for r in records], dtype=float)

    print("=== Блок NumPy ===")
    print("Форма массива диаметров:", sizes.shape)
    print(f"Средний диаметр: {mean_size:.2f} мм, максимальный: {max_size:.2f} мм")
    print("Записей с диаметром выше среднего:", len(above_average))
    print("Форма двумерной таблицы (диаметр, количество):", table.shape)
    print("Первые 3 строки таблицы:\n", table[:3, :2])


def build_charts(records, year_totals, species_totals, charts_dir="charts"):
    """Строит 4 графика Matplotlib и сохраняет их в папку charts/."""
    os.makedirs(charts_dir, exist_ok=True)

    # 1. Линейный график: численность по годам
    years = sorted(year_totals.keys())
    year_counts = [year_totals[y] for y in years]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(years, year_counts, marker="o", linewidth=2, color="#4B0082")
    ax.set_title("Динамика численности морских ежей по годам")
    ax.set_xlabel("Год наблюдения")
    ax.set_ylabel("Количество особей, шт.")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.savefig(os.path.join(charts_dir, "by_year.png"), dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Столбчатая диаграмма: численность по видам (ось Y строго от 0)
    species_names = list(species_totals.keys())
    species_counts = [species_totals[s] for s in species_names]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(species_names, species_counts, color=["#6A0DAD", "#B22222"])
    ax.set_ylim(bottom=0)
    ax.set_title("Общая численность морских ежей по видам")
    ax.set_xlabel("Вид морского ежа")
    ax.set_ylabel("Количество особей, шт.")
    fig.savefig(os.path.join(charts_dir, "by_species.png"), dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма: распределение диаметра панциря
    sizes = [r["size_mm"] for r in records]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.hist(sizes, bins=20, color="#2E8B57", edgecolor="black")
    ax.set_title("Распределение диаметра панциря морских ежей")
    ax.set_xlabel("Диаметр панциря, мм")
    ax.set_ylabel("Частота наблюдений")
    fig.savefig(os.path.join(charts_dir, "size_hist.png"), dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Точечный график (scatter): диаметр панциря vs количество особей
    counts = [r["count"] for r in records]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(sizes, counts, alpha=0.4, color="#1E90FF", edgecolors="none")
    ax.set_title("Зависимость количества особей от диаметра панциря")
    ax.set_xlabel("Диаметр панциря, мм")
    ax.set_ylabel("Количество особей в пробе, шт.")
    fig.savefig(os.path.join(charts_dir, "size_vs_count.png"), dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    records = load_urchin_data("data/source.csv")

    total_rows = count_rows(records)
    total_urchins, mean_count = sum_and_mean(records, "count")
    _, mean_size = sum_and_mean(records, "size_mm")

    species_totals = group_sum(records, "species", "count")
    top_species, top_species_count = find_top_category(species_totals)

    year_totals = group_sum(records, "year", "count")
    first_year = min(year_totals.keys())
    last_year = max(year_totals.keys())

    purple_count, red_count = compare_two_groups(
        records, "species", "Purple Urchin", "Red Urchin", "count"
    )
    mean_biomass_idx = calc_mean_biomass_index(records)

    lines = [
        f"Строк прочитано из файла: {total_rows}",
        f"Общая численность морских ежей: {int(total_urchins)} шт. (средний диаметр: {mean_size:.1f} мм)",
        f"Самый многочисленный вид: {top_species} ({int(top_species_count)} шт.)",
        f"Численность в {first_year} году: {int(year_totals[first_year])} шт., в {last_year} году: {int(year_totals[last_year])} шт.",
        f"Сравнение видов — Purple Urchin: {int(purple_count)} шт. vs Red Urchin: {int(red_count)} шт.",
        f"Средний индекс размерной нагрузки (диаметр * количество): {mean_biomass_idx:.1f} мм*шт.",
    ]

    os.makedirs("results", exist_ok=True)
    with open("results/answers.txt", mode="w", encoding="utf-8") as out:
        for line in lines:
            print(line)
            out.write(line + "\n")

    print()
    run_numpy_block(records)
    build_charts(records, year_totals, species_totals)
    print("\nГрафики успешно сохранены в папку charts/.")


if __name__ == "__main__":
    main()