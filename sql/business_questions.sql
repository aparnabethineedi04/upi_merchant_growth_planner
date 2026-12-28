-- Ten business questions, written for DuckDB. Run them with: python src/step10_run_sql.py
-- districts: users, merchants, payments and amount per district and quarter, 2018 Q1 to 2026 Q3
-- states:    the same per state, with payments split by type
-- plan:      the 630 large districts in 2026 Q3 with place, limit for new merchants and what to do
-- active:    registered and active merchants from the company filing and the press
-- The third quarter has 92 days.

-- Q01 | How fast did payments, users and merchants grow from year to year?
WITH yearly AS (
    SELECT left(quarter, 4)::INT AS year, sum(payments) AS payments, sum(users) AS users,
           sum(merchants) AS merchants
    FROM states
    WHERE quarter LIKE '% Q3'
    GROUP BY year
)
SELECT year,
       round(payments / 1e9, 2) AS payments_billion,
       round(100.0 * (payments / lag(payments) OVER w - 1), 1) AS payments_growth_percent,
       round(100.0 * (users / lag(users) OVER w - 1), 1) AS users_growth_percent,
       round(100.0 * (merchants / lag(merchants) OVER w - 1), 1) AS merchants_growth_percent
FROM yearly
WINDOW w AS (ORDER BY year)
QUALIFY year >= 2021
ORDER BY year;

-- Q02 | How much of three years of growth comes from new users, and how much from more payments per user?
WITH ends AS (
    SELECT sum(payments) FILTER (quarter = '2023 Q3') AS payments_then,
           sum(payments) FILTER (quarter = '2026 Q3') AS payments_now,
           sum(users) FILTER (quarter = '2023 Q3') AS users_then,
           sum(users) FILTER (quarter = '2026 Q3') AS users_now
    FROM states
)
SELECT round(payments_now / payments_then, 2) AS payments_times,
       round(100 * ln(users_now / users_then) / ln(payments_now / payments_then)) AS from_new_users_percent,
       round(100 - 100 * ln(users_now / users_then) / ln(payments_now / payments_then))
           AS from_more_payments_per_user_percent
FROM ends;

-- Q03 | What do people pay for? Share of each type of payment in the third quarter.
SELECT left(quarter, 4)::INT AS year,
       round(100.0 * sum(business) / sum(payments), 1) AS to_businesses_percent,
       round(100.0 * sum(person_to_person) / sum(payments), 1) AS person_to_person_percent,
       round(100.0 * sum(bills) / sum(payments), 1) AS bills_percent
FROM states
WHERE quarter LIKE '% Q3' AND quarter >= '2021'
GROUP BY year
ORDER BY year;

-- Q04 | Where do the two rules disagree? States by users and by business payments per merchant.
WITH ranked AS (
    SELECT state,
           users / merchants AS users_per_merchant,
           business / merchants / 92 AS business_payments_per_merchant_day,
           rank() OVER (ORDER BY users / merchants DESC) AS place_by_users,
           rank() OVER (ORDER BY business / merchants DESC) AS place_by_payments
    FROM states
    WHERE quarter = '2026 Q3' AND merchants >= 1000000
)
SELECT state, round(users_per_merchant, 1) AS users_per_merchant,
       round(business_payments_per_merchant_day, 1) AS business_payments_per_merchant_day,
       place_by_users, place_by_payments
FROM ranked
ORDER BY place_by_payments - place_by_users DESC, state;

-- Q05 | How unequal are the districts? Ten groups by payments per merchant.
WITH tenths AS (
    SELECT *, ntile(10) OVER (ORDER BY payments_per_merchant_day DESC) AS tenth
    FROM plan
)
SELECT tenth, count(*) AS districts,
       round(sum(payments) / sum(merchants) / 92, 1) AS payments_per_merchant_day,
       round(100 * sum(merchants) / sum(sum(merchants)) OVER (), 1) AS merchants_percent,
       round(100 * sum(payments) / sum(sum(payments)) OVER (), 1) AS payments_percent,
       round(100 * sum(sum(payments)) OVER (ORDER BY tenth) / sum(sum(payments)) OVER (), 1)
           AS payments_percent_so_far
FROM tenths
GROUP BY tenth
ORDER BY tenth;

-- Q06 | Which districts moved the most places in three years? Redrawn districts are left out.
WITH steps AS (
    SELECT state, district,
           users / lag(users) OVER w - 1 AS users_step,
           merchants / lag(merchants) OVER w - 1 AS merchants_step
    FROM districts
    WHERE quarter >= '2023 Q3'
    WINDOW w AS (PARTITION BY state, district ORDER BY quarter)
),
same_borders AS (
    SELECT state, district
    FROM steps
    GROUP BY state, district
    HAVING min(users_step) > -0.01 AND min(merchants_step) > -0.02 AND count(users_step) = 12
),
both_years AS (
    SELECT state, district, quarter,
           rank() OVER (PARTITION BY quarter ORDER BY payments / merchants DESC) AS place
    FROM districts
    SEMI JOIN plan USING (state, district)
    SEMI JOIN same_borders USING (state, district)
    WHERE quarter IN ('2023 Q3', '2026 Q3')
),
moves AS (
    SELECT state, district, old.place AS place_2023, new.place AS place_2026,
           old.place - new.place AS places_up
    FROM both_years AS old
    JOIN both_years AS new USING (state, district)
    WHERE old.quarter = '2023 Q3' AND new.quarter = '2026 Q3'
)
SELECT *, round(median(abs(places_up)) OVER ()) AS usual_move, count(*) OVER () AS districts
FROM moves
QUALIFY row_number() OVER (ORDER BY places_up DESC) <= 3
     OR row_number() OVER (ORDER BY places_up) <= 3
ORDER BY places_up DESC;

-- Q07 | Which three districts outside the big cities come first in every zone?
SELECT zone, row_number() OVER (PARTITION BY zone ORDER BY place) AS place_in_zone,
       district, state, place AS place_in_india,
       round(payments_per_merchant_day, 1) AS payments_per_merchant_day
FROM plan
WHERE city_area = 'No'
QUALIFY place_in_zone <= 3
ORDER BY zone, place_in_zone;

-- Q08 | Where do the first 5,000 people go? 14 new merchants per person and month, no big cities.
WITH target AS (SELECT 5000 * 14 * 12 AS new_merchants),
filled AS (
    SELECT state, greatest(0, least(most_new, new_merchants - before_outside_cities)) AS new_merchants
    FROM plan, target
    WHERE city_area = 'No'
)
SELECT state, count(*) AS districts, sum(new_merchants)::INT AS new_merchants,
       round(sum(new_merchants) / (14 * 12))::INT AS people,
       round(100 * sum(new_merchants) / sum(sum(new_merchants)) OVER (), 1) AS percent
FROM filled
WHERE new_merchants > 0
GROUP BY state
ORDER BY people DESC;

-- Q09 | How many merchants were signed up between two dates, and how many more were active?
SELECT quarter, registered_million, monthly_active_million,
       round(registered_million - lag(registered_million) OVER w, 2) AS newly_registered_million,
       round(monthly_active_million - lag(monthly_active_million) OVER w, 2) AS change_in_active_million,
       round(100 * monthly_active_million / registered_million, 1) AS active_percent
FROM active
WINDOW w AS (ORDER BY quarter)
ORDER BY quarter;

-- Q10 | In how many districts did merchants grow faster than payments last year?
SELECT state, count(merchants_growth_last_year) AS districts,
       count(*) FILTER (merchants_growth_last_year > payments_growth_last_year) AS merchants_faster,
       round(100 * avg(payments_growth_last_year), 1) AS payments_growth_percent,
       round(100 * avg(merchants_growth_last_year), 1) AS merchants_growth_percent
FROM plan
GROUP BY state
HAVING merchants_faster > 0
ORDER BY merchants_faster DESC, state;
