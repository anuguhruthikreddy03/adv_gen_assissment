"""
Food Delivery Hackathon: Merge datasets and answer all questions.
"""
import pandas as pd
import json
import re
from pathlib import Path

BASE = Path(__file__).parent

# ============ Step 1: Load CSV Data ============
orders = pd.read_csv(BASE / "orders (1).csv")
print(f"Orders: {len(orders)} rows")

# ============ Step 2: Load JSON Data ============
with open(BASE / "users.json", "r") as f:
    users_list = json.load(f)
users = pd.DataFrame(users_list)
print(f"Users: {len(users)} rows")

# ============ Step 3: Load SQL Data (parse INSERT statements) ============
restaurants_rows = []
with open(BASE / "restaurants.sql", "r") as f:
    for line in f:
        m = re.match(r"INSERT INTO restaurants VALUES \((\d+), '([^']*)', '([^']*)', ([\d.]+)\);", line.strip())
        if m:
            restaurants_rows.append({
                "restaurant_id": int(m.group(1)),
                "restaurant_name_sql": m.group(2),
                "cuisine": m.group(3),
                "rating": float(m.group(4))
            })
restaurants = pd.DataFrame(restaurants_rows)
print(f"Restaurants: {len(restaurants)} rows")

# ============ Step 4: Merge (Left Joins) ============
# orders.user_id -> users.user_id
df = orders.merge(users, on="user_id", how="left", suffixes=("", "_user"))
# orders.restaurant_id -> restaurants.restaurant_id
# Avoid duplicate column: keep cuisine and rating from restaurants; orders already has restaurant_name
restaurants_sub = restaurants[["restaurant_id", "cuisine", "rating"]].copy()
df = df.merge(restaurants_sub, on="restaurant_id", how="left")

# ============ Step 5: Save Final Dataset ============
df.to_csv(BASE / "final_food_delivery_dataset.csv", index=False)
print(f"Final dataset: {len(df)} rows saved to final_food_delivery_dataset.csv")

# ============ Parse order_date for quarter ============
df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y")
df["quarter"] = df["order_date"].dt.quarter

# ============ ANSWERS ============
print("\n" + "="*60)
print("MULTIPLE CHOICE ANSWERS")
print("="*60)

# Q1: Which city has the highest total revenue (total_amount) from Gold members?
gold = df[df["membership"] == "Gold"]
city_rev_gold = gold.groupby("city")["total_amount"].sum()
ans1 = city_rev_gold.idxmax()
print(f"1. City with highest revenue from Gold members: {ans1}")

# Q2: Which cuisine has the highest average order value across all orders?
cuisine_avg = df.groupby("cuisine")["total_amount"].mean()
ans2 = cuisine_avg.idxmax()
print(f"2. Cuisine with highest average order value: {ans2}")

# Q3: How many distinct users placed orders worth more than ₹1000 in total?
user_totals = df.groupby("user_id")["total_amount"].sum()
over_1000 = (user_totals > 1000).sum()
ranges = ["< 500", "500 – 1000", "1000 – 2000", "> 2000"]
if over_1000 < 500: ans3 = ranges[0]
elif over_1000 <= 1000: ans3 = ranges[1]
elif over_1000 <= 2000: ans3 = ranges[2]
else: ans3 = ranges[3]
print(f"3. Distinct users with total orders > Rs1000: {over_1000} -> {ans3}")

# Q4: Which restaurant rating range generated the highest total revenue?
def rating_range(r):
    if 3.0 <= r <= 3.5: return "3.0 – 3.5"
    if 3.6 <= r <= 4.0: return "3.6 – 4.0"
    if 4.1 <= r <= 4.5: return "4.1 – 4.5"
    if 4.6 <= r <= 5.0: return "4.6 – 5.0"
    return "other"
df["rating_range"] = df["rating"].apply(rating_range)
rev_by_rating = df.groupby("rating_range")["total_amount"].sum()
rev_by_rating = rev_by_rating[rev_by_rating.index != "other"]
ans4 = rev_by_rating.idxmax()
print(f"4. Rating range with highest revenue: {ans4}")

# Q5: Among Gold members, which city has the highest average order value?
gold_city_avg = gold.groupby("city")["total_amount"].mean()
ans5 = gold_city_avg.idxmax()
print(f"5. Among Gold members, city with highest avg order value: {ans5}")

# Q6: Cuisine with lowest number of distinct restaurants but significant revenue
rest_per_cuisine = df.groupby("cuisine")["restaurant_id"].nunique()
rev_per_cuisine = df.groupby("cuisine")["total_amount"].sum()
# "Significant" = e.g. not the smallest revenue; pick cuisine with fewest restaurants among those with high revenue
combined = pd.DataFrame({"n_rest": rest_per_cuisine, "revenue": rev_per_cuisine})
combined = combined.sort_values("n_rest")
# Lowest distinct restaurants - then check which still has significant revenue (e.g. in top half by revenue)
ans6_candidates = combined.index.tolist()
med_rev = combined["revenue"].median()
for c in combined.index:
    if combined.loc[c, "revenue"] >= med_rev * 0.5:  # significant
        ans6 = c
        break
else:
    ans6 = combined.index[0]
print(f"6. Cuisine with lowest # restaurants but significant revenue: {ans6}")

# Q7: What percentage of total orders were placed by Gold members? (Rounded to nearest integer)
total_orders = len(df)
gold_orders = len(df[df["membership"] == "Gold"])
pct_gold = round(100 * gold_orders / total_orders)
options7 = [40, 45, 50, 55]
ans7 = min(options7, key=lambda x: abs(x - pct_gold))
print(f"7. % orders by Gold members: {pct_gold}% -> answer {ans7}%")

# Q8: Restaurant with highest AOV but <20 orders (only from the 4 given options)
q8_options = ["Grand Cafe Punjabi", "Grand Restaurant South Indian", "Ruchi Mess Multicuisine", "Ruchi Foods Chinese"]
rest_orders = df[df["restaurant_name"].isin(q8_options)].groupby("restaurant_name").agg(
    avg_value=("total_amount", "mean"),
    total_orders=("order_id", "count")
).reset_index()
rest_orders = rest_orders[rest_orders["total_orders"] < 20]
rest_orders = rest_orders.sort_values("avg_value", ascending=False)
ans8_rest = rest_orders.iloc[0]["restaurant_name"] if len(rest_orders) > 0 else "N/A"
print(f"8. Restaurant with highest AOV and <20 orders (from options): {ans8_rest}")

# Q9: Which combination contributes highest revenue? (Only 4 options: Gold+Indian, Gold+Italian, Regular+Indian, Regular+Chinese)
q9_combos = [("Gold", "Indian"), ("Gold", "Italian"), ("Regular", "Indian"), ("Regular", "Chinese")]
combo_rev = [(m, c, df[(df["membership"] == m) & (df["cuisine"] == c)]["total_amount"].sum()) for m, c in q9_combos]
combo_rev.sort(key=lambda x: x[2], reverse=True)
ans9 = f"{combo_rev[0][0]} + {combo_rev[0][1]} cuisine"
print(f"9. Highest revenue combination (from options): {ans9}")

# Q10: During which quarter is total revenue highest?
rev_quarter = df.groupby("quarter")["total_amount"].sum()
q_map = {1: "Q1 (Jan–Mar)", 2: "Q2 (Apr–Jun)", 3: "Q3 (Jul–Sep)", 4: "Q4 (Oct–Dec)"}
ans10 = q_map[rev_quarter.idxmax()]
print(f"10. Quarter with highest revenue: {ans10}")

# ============ NUMERICAL ANSWERS ============
print("\n" + "="*60)
print("NUMERICAL ANSWERS")
print("="*60)

# How many total orders were placed by users with Gold membership?
num_gold_orders = int((df["membership"] == "Gold").sum())
print(f"11. Total orders by Gold members: {num_gold_orders}")

# Total revenue (rounded to nearest integer) from Hyderabad
hyderabad_rev = df[df["city"] == "Hyderabad"]["total_amount"].sum()
print(f"12. Total revenue from Hyderabad: {round(hyderabad_rev)}")

# Distinct users who placed at least one order
distinct_users = df["user_id"].nunique()
print(f"13. Distinct users who placed at least one order: {distinct_users}")

# Average order value for Gold members (rounded to 2 decimals)
gold_avg = df[df["membership"] == "Gold"]["total_amount"].mean()
print(f"14. Average order value for Gold members: {round(gold_avg, 2)}")

# Orders for restaurants with rating >= 4.5
orders_high_rating = len(df[df["rating"] >= 4.5])
print(f"15. Orders with restaurant rating >= 4.5: {orders_high_rating}")

# Orders in the top revenue city among Gold members only
top_city_gold = gold.groupby("city")["total_amount"].sum().idxmax()
orders_top_city_gold = len(gold[gold["city"] == top_city_gold])
print(f"16. Orders in top revenue city (Gold only): {orders_top_city_gold} (city: {top_city_gold})")

# ============ FILL-IN-THE-BLANK ============
print("\n" + "="*60)
print("FILL-IN-THE-BLANK ANSWERS")
print("="*60)
print("17. Column to join orders.csv and users.json: user_id")
print("18. Dataset with cuisine and rating: SQL (or restaurants.sql)")
print(f"19. Total rows in final merged dataset: {len(df)}")
print("20. If user has no match in users.json, merged values will be: NaN (or null/empty)")
print("21. Pandas function to combine datasets on a key: merge")
print("22. Column 'membership' originates from: users.json")
print("23. Join key for orders with restaurant details: restaurant_id")
print("24. Column for type of food served: cuisine")
print("25. If user places multiple orders, their details appear: multiple (or as many times as orders)")

# Export answers to a file for reference
with open(BASE / "hackathon_answers.txt", "w") as out:
    out.write("MCQ ANSWERS\n")
    out.write(f"1. {ans1}\n2. {ans2}\n3. {ans3}\n4. {ans4}\n5. {ans5}\n")
    out.write(f"6. {ans6}\n7. {ans7}%\n8. {ans8_rest}\n9. {ans9}\n10. {ans10}\n\n")
    out.write("NUMERICAL\n")
    out.write(f"11. {num_gold_orders}\n12. {round(hyderabad_rev)}\n13. {distinct_users}\n")
    out.write(f"14. {round(gold_avg, 2)}\n15. {orders_high_rating}\n16. {orders_top_city_gold}\n\n")
    out.write("FILL-IN-BLANK\n")
    out.write("17. user_id\n18. SQL\n19. " + str(len(df)) + "\n20. NaN\n21. merge\n22. users.json\n23. restaurant_id\n24. cuisine\n25. multiple times\n")
print("\nAnswers also saved to hackathon_answers.txt")
