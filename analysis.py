import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DATA_FILE = Path("task1_marketplace_delivery_sla_raw.csv")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_FILE)


date_columns = ["order_date", "shipped_at", "delivered_at", "updated_at"]
for column in date_columns:
    df[column] = pd.to_datetime(df[column], format="%d-%m-%y", errors="coerce")


df["order_status"] = df["order_status"].astype(str).str.strip().str.lower()
df["is_test_order"] = df["is_test_order"].astype(str).str.strip().str.lower()
df["courier"] = df["courier"].astype(str).str.strip().str.lower()

courier_names = {
    "shipquick": "ShipQuick",
    "fastbee": "FastBee",
    "blue dart": "Blue Dart",
    "bluedart": "Blue Dart",
}
df["courier"] = df["courier"].map(courier_names).fillna(df["courier"].str.title())


df = (df.sort_values("updated_at")
        .drop_duplicates(subset="order_id", keep="last")
        .copy())


eligible = df[
    (df["delivered_at"].dt.year == 2026)
    & (df["delivered_at"].dt.month == 5)
    & (df["order_status"] == "delivered")
    & (df["is_test_order"] == "no")
    & df["shipped_at"].notna()
    & df["delivered_at"].notna()
    & (df["promised_days"] > 0)
].copy()


eligible["actual_transit_days"] = (
    eligible["delivered_at"] - eligible["shipped_at"]
).dt.days


eligible = eligible[eligible["actual_transit_days"] >= 0].copy()
eligible["delivery_result"] = (
    eligible["actual_transit_days"] <= eligible["promised_days"]
).map({True: "On Time", False: "Late"})


summary = (
    eligible.groupby("courier", as_index=False)
    .agg(
        eligible_orders=("order_id", "nunique"),
        on_time_orders=("delivery_result", lambda x: (x == "On Time").sum()),
    )
)
summary["on_time_rate"] = summary["on_time_orders"] / summary["eligible_orders"]
summary = summary.sort_values("on_time_rate", ascending=False)

print("\\nCourier-level delivery performance:")
print(summary.to_string(index=False))

summary.to_csv(OUTPUT_DIR / "courier_delivery_summary.csv", index=False)
eligible.to_csv(OUTPUT_DIR / "eligible_orders_with_delivery_status.csv", index=False)


plt.figure(figsize=(8, 5))
plt.bar(summary["courier"], summary["on_time_rate"])
plt.ylim(0, 1.1)
plt.ylabel("On-time delivery rate")
plt.xlabel("Courier")
plt.title("On-time Delivery Rate by Courier (May 2026)")
plt.gca().yaxis.set_major_formatter(
    plt.FuncFormatter(lambda value, _: f"{value:.0%}")
)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "chart1_on_time_rate_by_courier.png", dpi=160)
plt.close()


counts = (
    eligible.assign(is_late=eligible["delivery_result"].eq("Late"))
    .groupby("courier")
    .agg(
        on_time_orders=("delivery_result", lambda x: (x == "On Time").sum()),
        late_orders=("is_late", "sum"),
    )
)
ax = counts.plot(kind="bar", stacked=True, figsize=(8, 5))
ax.set_title("On-time vs Late Orders by Courier (May 2026)")
ax.set_xlabel("Courier")
ax.set_ylabel("Number of orders")
ax.legend(["On-time orders", "Late orders"])
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "chart2_order_counts_by_courier.png", dpi=160)
plt.close()

print(f"\\nOutputs saved in: {OUTPUT_DIR.resolve()}")
