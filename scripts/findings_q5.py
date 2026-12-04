from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "view_e"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(ROOT / "data/raw/owid-co2-data.csv")

countries = df[
    df["iso_code"].notna()
    & ~df["iso_code"].str.startswith("OWID", na=False)
    & (df["year"] == 2022)
].copy()

world = df[
    (df["country"] == "World")
    & (df["year"] == 2022)
].iloc[0]

metrics = {
    "co2": ("Total territorial CO2", "million tonnes"),
    "co2_per_capita": ("CO2 per person", "tonnes per person"),
    "cumulative_co2": ("Historical cumulative CO2", "million tonnes"),
}

sections = ["# Question 5: Emissions concentration in 2022"]

for metric, (title, unit) in metrics.items():
    ranked = (
        countries[["country", metric]]
        .dropna(subset=[metric])
        .sort_values(metric, ascending=False)
        .head(10)
        .reset_index(drop=True)
    )

    ranked.index += 1

    lines = [
        f"\n## {title} ({unit})\n",
        f"| Rank | Country | {unit} |",
        "|---:|---|---:|",
    ]

    for rank, row in ranked.iterrows():
        lines.append(
            f"| {rank} | {row['country']} | "
            f"{row[metric]:,.2f} |"
        )

    if metric != "co2_per_capita":
        top5 = ranked[metric].head(5).sum()
        share = 100 * top5 / world[metric]
        lines.append(
            f"\nTop five countries account for "
            f"{share:.2f}% of the World total."
        )

    sections.extend(lines)

    ranked.to_csv(
        OUTPUT / f"q5_{metric}.csv",
        index_label="rank"
    )

report = "\n".join(sections)

(OUTPUT / "evidence_q5.md").write_text(
    report, encoding="utf-8"
)

print(report)
