# Data dictionary

All tables are in `powerbi/data/` and inside the Power BI file.

## dim_state

One row per state or union territory.

| Column | Meaning |
|:--|:--|
| state_id | Link |
| state | Name |
| zone | North, Central, East, West, South or North East |

## dim_quarter

One row per quarter from 2021 Q1 to 2026 Q3.

| Column | Meaning |
|:--|:--|
| quarter_id | Link, counts the quarters since 2018 Q1 |
| quarter | For example 2026 Q3, July to September 2026 |
| year | Year |
| days | Days in the quarter |

## dim_district

One row per district that ever appears in the data.

| Column | Meaning |
|:--|:--|
| district_id | Link |
| state_id | Link |
| district | Name |
| what_to_do | Sign up now: 10 or more payments per merchant and day. Sign up later: 5 to 10. Find out why first: fewer than 5. Too small for the list: fewer than 200,000 users or 5,000 merchants |
| city_area | Yes for 41 districts in or around the eight largest cities |
| district_and_state | Label |
| job_order | Sorts what_to_do |

## fact_plan

The list: 630 large districts in 2026 Q3.

| Column | Meaning |
|:--|:--|
| district_id | Link |
| place | Place by payments per merchant |
| outside_cities | 1 if not in or around a big city |
| users, merchants, payments | 2026 Q3 |
| payments_per_merchant_day | Payments made with the app in the district, per registered merchant and day |
| most_new | Most new merchants in a year, 10% of today |
| before_all | How many new merchants the districts further up can take |
| before_outside_cities | The same without the big cities |

## fact_district_quarter

One row per district and quarter.

| Column | Meaning |
|:--|:--|
| district_id, quarter_id | Links |
| users | Registered users at the end of the quarter |
| merchants | Merchants ever registered until the end of the quarter |
| payments | Payments in the quarter |

## fact_payment_type

One row per state, quarter and type of payment.

| Column | Meaning |
|:--|:--|
| state_id, quarter_id | Links |
| payment_type | To businesses, Person to person or Bills |
| payments | Payments in the quarter |

## active_merchants

Registered and active merchants of India on six dates.

| Column | Meaning |
|:--|:--|
| quarter_id | Link |
| quarter | Quarter that ends on the date |
| registered_million | Ever registered, from Pulse |
| monthly_active_million | At least one payment in the last month, from the company filing and the press |
| daily_active_million | Average per day of the last month, from the company filing and the press |

## effect_by_method

How many more payments go together with 10% more merchants, compared in three ways.

| Column | Meaning |
|:--|:--|
| order | Order |
| comparison | Way to compare |
| districts | Number of districts |
| payments_change_percent | Result |
| low, high | 95% range |

## effect_by_group

The third way for three kinds of districts and four periods.

| Column | Meaning |
|:--|:--|
| period_start | First quarter, the period ends in 2026 Q3 |
| districts_with | Few, a middle number of or many payments per merchant at the start |
| districts, payments_change_percent, low, high | As above |
| part_order | Order |

## list_test

Lists of 100 districts made with old facts.

| Column | Meaning |
|:--|:--|
| list_made_in | Quarter whose facts were used |
| list_name | Rule |
| payments_per_new_merchant_day | More payments a day that went together with one more merchant until 2026 Q3 |
| low, high | 95% range |
| payments_per_merchant_day_at_the_end | Payments per merchant and day in 2026 Q3 |
| payments_growth | Growth of payments until 2026 Q3, 1.0 means doubled |
| list_order | Order |

## pilot_chance

Pilots replayed on past quarters, average of the three groups of districts.

| Column | Meaning |
|:--|:--|
| real_change | Change that was added |
| districts | Districts per group, half of them get more people |
| noticed | Share of pilots that notice it |

## choice_people, choice_cities, choice_per_month, choice_cost, choice_active, choice_revenue

Values for the choices on the page Plan and pilot. They are not linked to other tables.

| Column | Meaning |
|:--|:--|
| people | New sales people |
| big_cities | Leave out or Include |
| new_per_person_month | New merchants per person and month |
| cost_per_person_month | Rupees |
| active_share | Share of new merchants that stay active |
| revenue_per_active_month | Rupees per active merchant and month |

## Links between the tables

| Many side | One side | By |
|:--|:--|:--|
| dim_district | dim_state | state_id |
| fact_district_quarter | dim_district | district_id |
| fact_district_quarter | dim_quarter | quarter_id |
| fact_payment_type | dim_state | state_id |
| fact_payment_type | dim_quarter | quarter_id |
| fact_plan | dim_district | district_id |
| active_merchants | dim_quarter | quarter_id |

Filters run from the one side to the many side.

## Measures

### Market

| Measure | Meaning | DAX |
|:--|:--|:--|
| Payments | Payments in the newest quarter of the selection. | `VAR q = MAX(fact_district_quarter[quarter_id]) RETURN CALCULATE(SUM(fact_district_quarter[payments]), dim_quarter[quarter_id] = q)` |
| Users | Registered users at the end of the newest quarter of the selection. | `VAR q = MAX(fact_district_quarter[quarter_id]) RETURN CALCULATE(SUM(fact_district_quarter[users]), dim_quarter[quarter_id] = q)` |
| Merchants | Registered merchants at the end of the newest quarter of the selection. | `VAR q = MAX(fact_district_quarter[quarter_id]) RETURN CALCULATE(SUM(fact_district_quarter[merchants]), dim_quarter[quarter_id] = q)` |
| Payments, billion | Payments in the newest quarter of the selection, in billion. | `DIVIDE([Payments], 1000000000)` |
| Users, million | Registered users in million. | `DIVIDE([Users], 1000000)` |
| Merchants, million | Registered merchants in million. | `DIVIDE([Merchants], 1000000)` |
| Days in the quarter | Days in the newest quarter of the selection. | `VAR q = MAX(fact_district_quarter[quarter_id]) RETURN CALCULATE(MAX(dim_quarter[days]), dim_quarter[quarter_id] = q)` |
| Payments per merchant and day | All payments made with the app, divided by the registered merchants and the days of the quarter. | `DIVIDE([Payments], [Merchants] * [Days in the quarter])` |
| Users per merchant | The usual rule for finding places with few merchants. | `DIVIDE([Users], [Merchants])` |
| Payments, change in a year | Payments against the same quarter of the year before. | `VAR q = MAX(fact_district_quarter[quarter_id]) RETURN DIVIDE([Payments], CALCULATE(SUM(fact_district_quarter[payments]), ALL(dim_quarter), dim_quarter[quarter_id] = q - 4)) - 1` |
| Merchants, change in a year | Registered merchants against the same quarter of the year before. | `VAR q = MAX(fact_district_quarter[quarter_id]) RETURN DIVIDE([Merchants], CALCULATE(SUM(fact_district_quarter[merchants]), ALL(dim_quarter), dim_quarter[quarter_id] = q - 4)) - 1` |
| Payments by type | Payments by type of payment. | `SUM(fact_payment_type[payments])` |
| Share of the payment type | Share of a payment type in all payments. | `DIVIDE([Payments by type], CALCULATE([Payments by type], ALL(fact_payment_type[payment_type])))` |
| Payments per merchant and day, by group | The same for the three groups of the list. Small districts are left out. | `IF(SELECTEDVALUE(dim_district[job_order]) = 3, BLANK(), [Payments per merchant and day])` |

### Active merchants

| Measure | Meaning | DAX |
|:--|:--|:--|
| Registered merchants, million | Registered merchants in India, million. | `AVERAGE(active_merchants[registered_million])` |
| Active merchants, million | Merchants with at least one payment in the last month of the period, million. From the company filing and the press. | `AVERAGE(active_merchants[monthly_active_million])` |
| Active on a day, million | Merchants with a payment on an average day of the last month of the period, million. From the company filing and the press. | `AVERAGE(active_merchants[daily_active_million])` |
| Active share | Active merchants divided by registered merchants on the newest date. | `VAR newest = MAX(active_merchants[quarter_id]) RETURN CALCULATE(DIVIDE([Active merchants, million], [Registered merchants, million]), active_merchants[quarter_id] = newest)` |

### List

| Measure | Meaning | DAX |
|:--|:--|:--|
| Districts on the list | Districts with at least 200,000 users and 5,000 merchants. | `COUNTROWS(fact_plan)` |
| Merchants on the list | Registered merchants in the districts of the list. | `SUM(fact_plan[merchants])` |
| Most new merchants | Limit for one year: 10% of the merchants registered today. | `SUM(fact_plan[most_new])` |
| Payments per merchant, listed districts | Payments per merchant and day in the districts of the list, 92 days. | `DIVIDE(SUM(fact_plan[payments]), [Merchants on the list] * 92)` |
| Users per merchant, listed districts | Users per merchant in the districts of the list. | `DIVIDE(SUM(fact_plan[users]), [Merchants on the list])` |

### Plan

| Measure | Meaning | DAX |
|:--|:--|:--|
| People | Chosen number of new salespeople. | `SELECTEDVALUE(choice_people[people], 5000)` |
| New per person and month | Chosen number of new merchants per person and month. | `SELECTEDVALUE(choice_per_month[new_per_person_month], 14)` |
| Merchants to sign up | New merchants in one year. | `[People] * [New per person and month] * 12` |
| New merchants | New merchants when the districts with the most payments per merchant are filled first. | `VAR wanted = [Merchants to sign up] VAR cities = SELECTEDVALUE(choice_cities[big_cities], "Leave out") = "Include" VAR placed = SUMX(fact_plan, IF(cities, MAX(0, MIN(fact_plan[most_new], wanted - fact_plan[before_all])), fact_plan[outside_cities] * MAX(0, MIN(fact_plan[most_new], wanted - fact_plan[before_outside_cities])))) RETURN IF(placed > 0, placed)` |
| People needed | People for these new merchants. | `DIVIDE([New merchants], [New per person and month] * 12)` |
| Districts reached | Districts that get at least one new merchant. | `COUNTROWS(FILTER(fact_plan, [New merchants] > 0))` |
| Payments per merchant, chosen districts | Payments per merchant and day of the merchants already there, where the new people go. | `DIVIDE(SUMX(fact_plan, [New merchants] * fact_plan[payments_per_merchant_day]), [New merchants])` |
| Payments per merchant, spread evenly | The same if the people were spread evenly over all districts. | `VAR cities = SELECTEDVALUE(choice_cities[big_cities], "Leave out") = "Include" VAR part = FILTER(ALL(fact_plan), cities \|\| fact_plan[outside_cities] = 1) RETURN DIVIDE(SUMX(part, fact_plan[most_new] * fact_plan[payments_per_merchant_day]), SUMX(part, fact_plan[most_new]))` |

### Money

| Measure | Meaning | DAX |
|:--|:--|:--|
| Cost per new merchant | Rupees for one signed up merchant. | `DIVIDE(SELECTEDVALUE(choice_cost[cost_per_person_month], 25000), [New per person and month])` |
| Cost per active merchant | Rupees for one merchant that stays active. Devices and service are not included. | `DIVIDE([Cost per new merchant], SELECTEDVALUE(choice_active[active_share], 0.21))` |
| Months to earn it back | Months until the revenue of an active merchant equals its cost. | `DIVIDE([Cost per active merchant], SELECTEDVALUE(choice_revenue[revenue_per_active_month], 330))` |

### Tests

| Measure | Meaning | DAX |
|:--|:--|:--|
| Effect of 10% more merchants | More payments that go together with 10% more merchants. | `DIVIDE(AVERAGE(effect_by_method[payments_change_percent]), 100)` |
| Effect by group | The comparison with the same users, for districts with few, middle and many payments per merchant. | `DIVIDE(AVERAGE(effect_by_group[payments_change_percent]), 100)` |
| Payments with one more merchant | More payments a day that went together with one more merchant in the districts of a list. | `AVERAGE(list_test[payments_per_new_merchant_day])` |
| Pilots that notice it | Share of replayed pilots that notice the change. | `AVERAGE(pilot_chance[noticed])` |
