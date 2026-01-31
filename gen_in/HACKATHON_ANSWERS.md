# Food Delivery Hackathon – Answer Key

## Final dataset
- **File:** `final_food_delivery_dataset.csv`
- **Rows:** 10,000 (same as orders; left join keeps all orders)
- **Columns:** order_id, user_id, restaurant_id, order_date, total_amount, restaurant_name, name, city, membership, cuisine, rating

---

## Multiple Choice Questions

| # | Question | **Answer** |
|---|----------|------------|
| 1 | Which city has the highest total revenue (total_amount) from Gold members? | **Chennai** |
| 2 | Which cuisine has the highest average order value across all orders? | **Mexican** |
| 3 | How many distinct users placed orders worth more than ₹1000 in total? | **> 2000** (2544 users) |
| 4 | Which restaurant rating range generated the highest total revenue? | **4.6 – 5.0** |
| 5 | Among Gold members, which city has the highest average order value? | **Chennai** |
| 6 | Which cuisine has the lowest number of distinct restaurants but still contributes significant revenue? | **Chinese** |
| 7 | What percentage of total orders were placed by Gold members? (Rounded to nearest integer) | **50%** |
| 8 | Which restaurant has the highest average order value but less than 20 total orders? | **Ruchi Foods Chinese** |
| 9 | Which combination contributes the highest revenue? | **Gold + Italian cuisine** |
| 10 | During which quarter of the year is the total revenue highest? | **Q3 (Jul–Sep)** |

---

## Numerical Answers

| # | Question | **Answer** |
|---|----------|------------|
| 11 | How many total orders were placed by users with Gold membership? | **4987** |
| 12 | Total revenue (rounded to nearest integer) from Hyderabad city? | **1889367** |
| 13 | How many distinct users placed at least one order? | **2883** |
| 14 | Average order value (rounded to 2 decimals) for Gold members? | **797.15** |
| 15 | How many orders were placed for restaurants with rating ≥ 4.5? | **3374** |
| 16 | How many orders were placed in the top revenue city among Gold members only? | **1337** (city: Chennai) |

---

## Fill-in-the-Blank Answers

| # | Statement | **Answer** |
|---|-----------|------------|
| 17 | The column used to join orders.csv and users.json is __________. | **user_id** |
| 18 | The dataset containing cuisine and rating information is stored in __________ format. | **SQL** (or **restaurants.sql**) |
| 19 | The total number of rows in the final merged dataset is __________. | **10000** |
| 20 | If a user has no matching record in users.json, the merged values will be __________. | **NaN** (or **null** / **empty**) |
| 21 | The Pandas function used to combine datasets based on a key is __________. | **merge** |
| 22 | The column membership in the final dataset originates from the __________ file. | **users.json** |
| 23 | The join key used to combine orders data with restaurant details is __________. | **restaurant_id** |
| 24 | The column that helps identify the type of food served by a restaurant is __________. | **cuisine** |
| 25 | If a user places multiple orders, their personal details appear __________ times in the final merged dataset. | **multiple** (or **as many times as the number of orders**) |

---

## How the final dataset was built
1. **Step 1:** Load CSV → `orders (1).csv` (10,000 orders)
2. **Step 2:** Load JSON → `users.json` (3,000 users)
3. **Step 3:** Load SQL → parsed `restaurants.sql` (500 restaurants: restaurant_id, cuisine, rating)
4. **Step 4:** Left join orders with users on **user_id**; then left join with restaurants on **restaurant_id**
5. **Step 5:** Save as **final_food_delivery_dataset.csv**

All analysis and hackathon answers use this final dataset as the single source of truth.
