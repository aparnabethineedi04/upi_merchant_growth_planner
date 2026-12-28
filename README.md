# UPI Merchant Growth Planner

**Where should a payments company send its next salespeople, and what should they be paid for?**

Tools: Python, SQL, Power BI, Excel. Data: PhonePe payments, users and merchants in 789 Indian districts, 2018 to September 2026.

![Where to sign up, page of the Power BI report](images/powerbi_2_where_to_sign_up.png)

## The problem

UPI is the instant payment system of India, and PhonePe is the largest app for it. In September 2026 the company announced plans to [hire more than 20,000 salespeople](https://www.phonepe.com/press/phonepe-announces-big-rural-merchant-expansion-plans-to-hire-20-000-additional-on-roll-sales-employees-in-rural-india-and-deploy-50-lakh-payment-devices) within a year. They will sign up merchants, from tea stalls to supermarkets, in small towns and rural areas. India has almost 800 districts, so the first question is where to begin.

The second question is harder. A merchant that signs up and never gets a payment brings nothing.

![Registered and active merchants](images/01_active_merchants.png)

This project answers both questions with public data: a list of districts, a test of that list on the past, a plan for any number of people, and a pilot that can show whether it works.

## Results

| Question | Answer |
|:--|:--|
| Did more sign ups bring more active merchants? | No, not per month. Since March 2023 registered merchants went from 34.9 to **51.6 million**, merchants active in a month stayed at **11 million**. Those active on a day rose from 5.1 to 7.0 million |
| How many are left to sign up? | About **4 to 6 million**, if the company's count of 56 to 58 million merchants in India still holds. Closed shops are among the registered ones, so it may be more |
| Do more merchants mean more payments? | Hardly. 10% more merchants go with 9.5% more payments in a simple chart, with 2.8% in the same district over time, and with **0.3%** when the number of users is held constant |
| Which districts come first? | Those with the most **payments per merchant**. One more merchant went with **1.7** more payments a day there, and with 0.5 where users per merchant are highest. The ranges overlap |
| Does the ranking last? | **89** of the first 100 districts of 2023 are still in the first 100 in 2026 |
| Where do the first 5,000 people go? | To **155 districts** in 16 states and union territories, outside the eight big cities |
| And 20,000 people? | The choice of districts hardly matters any more, and together with the existing teams they would sign up **7.8 million** merchants a year. By that count this is more than are left |
| What should they be paid for? | For merchants that stay active. In the cost example **45%** have to stay active to earn the cost back in a year |

![Two rules, two maps](images/02_two_maps.png)

## What is in this project

| Folder | Content |
|:--|:--|
| `powerbi/` | `merchant_growth_report.pbix`: four pages, 38 measures, all data inside |
| `excel/` | `merchant_plan.xlsx`: enter the number of people, get districts, people per district, cost and a ready pilot |
| `sql/` | Ten business questions, answers in `outputs/sql/` |
| `src/` | Twelve Python steps from the raw files to the report |
| `docs/` | Business requirements, decision memo, data dictionary |
| `outputs/` | Every result table behind this page |
| `tests/` | 26 automatic checks |

## The data

| Source | Used for |
|:--|:--|
| [PhonePe Pulse](https://github.com/PhonePe/pulse), release of 30 November 2026 | Payments, users and registered merchants per district and quarter |
| [PhonePe draft prospectus](https://www.phonepe.com/apollo/investor-relations/phonepe-limited-draft-red-herring-prospectus.pdf), January 2026 | Active merchants, payments received by merchants, sales staff |
| [MediaNama](https://www.medianama.com/2026/12/223-phonepe-profitable-winding-down-pincode/), December 2026 | Active merchants and merchant revenue until September 2026 |

Checks before any analysis:

* Districts add up to their states and states to India, for every quarter.
* Registered merchants match the figures in the company filing and the press on four dates, to 0.01 million.
* In early 2023 the number of merchants fell in 174 districts at once, probably a clean up. Starting after this quarter gives nearly the same result.
* Districts whose borders were redrawn jump from one quarter to the next. They are left out of steps 2 to 4 and of the pilot.
* The list holds the 630 districts with at least 200,000 users and 5,000 merchants. They have 99% of all merchants.

## How it works

### Step 1. Count payments, not people

A common rule of thumb, here called the usual rule, looks for many users per merchant. It counts people, whether they pay or not. This project divides the payments made with the app in a district by the merchants registered there.

The district data holds all payments: 64% go to businesses, 31% to other persons and 5% are bills. Ranked by all payments or by payments to businesses only, the order of the states is nearly the same (rank correlation 0.98).

Among the states with 1 million merchants or more, Tamil Nadu and Gujarat have the most users per merchant, about 17. But a user there makes 0.3 to 0.4 payments a day, in Telangana 1.2. Counted in payments per merchant, both states fall far behind.

| Payments per merchant and day | Districts | Share of merchants | Share of payments | What to do |
|:--|--:|--:|--:|:--|
| 10 or more | 190 | 30% | 50% | Sign up now |
| 5 to 10 | 290 | 48% | 39% | Sign up later |
| Fewer than 5 | 150 | 22% | 10% | Find out why first |

### Step 2. Look behind the simple chart

![Three ways to compare](images/03_more_merchants.png)

Big districts have more of everything, so merchants and payments always rise together. A fair comparison follows the same district over time, next to the other districts of its state in the same quarter. Then 10% more merchants go with 2.8% more payments. With the number of users held constant, 0.3% is left (95% range from 0.3% less to 1.0% more). New merchants may also bring some new users, so the fair answer lies between the two.

The result does not depend on one choice. Eight other ways to measure it, with other periods or with a separate trend for every district, give between 0.3% less and 0.7% more. Telangana, Andhra Pradesh and Karnataka alone show 1.8% (0.3% to 3.2%), and these are the states with the most payments per merchant.

### Step 3. Test the list on the past

![More payments with one more merchant, two lists](images/04_list_test.png)

Lists of 100 districts were made with the facts of five earlier quarters and followed until 2026. The list by payments per merchant came first every time, before the usual rule, the districts with the most users and the districts with the fastest growth.

The five periods overlap and the ranges are wide. This speaks for the list, but it is no proof. The lists use only facts of their quarter. One thing comes from later: districts with redrawn borders are left out.

Payments grew more slowly on this list, by 116% in three years against 147% in the other districts. It finds places with many payments, not places with fast growth.

### Step 4. See how long a list stays valid

![Payments per merchant in 2023 and 2026](images/05_ranking.png)

A sales team stays in a district for years, so the ranking should not change every quarter. Its rank correlation over three years is 0.96, and 0.90 inside the states.

### Step 5. Plan the people

![Payments per merchant by number of people](images/06_where_the_list_matters.png)

* One person signs up 14 new merchants a month. This is the average of the last year: 4.4 million new merchants and 25,657 salespeople.
* A district gets at most 10% more merchants in a year, on top of its usual growth.
* The 41 districts in or around the eight big cities are left out, because the new people are meant for smaller towns.

| New people | Districts | Payments per merchant and day there | Spread evenly |
|--:|--:|--:|--:|
| 1,000 | 30 | 19.4 | 8.0 |
| 5,000 | 155 | 14.6 | 8.0 |
| 10,000 | 280 | 11.8 | 8.0 |
| 20,000 | 507 | 8.7 | 8.0 |

These are the payments of the merchants already there. A new merchant adds far less, as step 3 shows.

### Step 6. Pay for active merchants

![Months to earn back the cost](images/08_pay_back.png)

With ₹25,000 per person and month, one sign up costs about ₹1,800. If only 21% of the new merchants are active, as among all merchants registered so far, one active merchant costs ₹8,500. An active merchant brings the company ₹330 of revenue a month on average, so this takes 26 months. If 45% stay active for the whole time, it takes 12.

At today's share, one million more active merchants need almost 5 million new sign ups. Bringing back one in 41 inactive merchants would do the same.

### Step 7. Test it before the rest is hired

![Chance of a pilot to notice a change](images/07_pilot.png)

Pilots were replayed on nine past quarters. Districts with similar growth form pairs, a coin decides which one gets more people, and a known change is added.

* With 15 pairs in each of the three groups of step 1, about 9 of 10 pilots notice 5% more merchants.
* One percent more payments stays hidden. A pilot has to be judged by the merchants it signs up and how many of them are active later.
* The workbook holds a ready pilot: 90 districts, 45 pairs, 762 people. The other half of the pairs gets no extra people until the pilot is over.

## Power BI report

**Overview:** the market, active merchants, types of payments, all states.

![Overview page](images/powerbi_1_overview.png)

**Does it pay:** the simple and the fair comparison, and the test of the lists.

![Does it pay page](images/powerbi_3_does_it_pay.png)

**Plan and pilot:** choose the number of people, the cost and the share of active merchants. Districts, states and payback follow.

![Plan and pilot page](images/powerbi_4_plan_and_pilot.png)

All tables and DAX measures are described in the [data dictionary](docs/data_dictionary.md).

## Excel merchant plan

Enter the number of people. The sheet fills the districts one after the other, limits the share of one state if wanted, and shows how many people each district needs.

![Excel merchant plan](images/excel_merchant_plan.png)

Other sheets hold the people by state, the cost of an active merchant and the pilot. A last sheet checks the workbook itself.

## SQL

`sql/business_questions.sql` uses joins, window functions, running totals, `NTILE` and `QUALIFY`. Three of the ten answers:

| Question | Answer |
|:--|:--|
| How unequal are the districts? | Three tenths of the districts, those with the most payments per merchant, have 30% of the merchants and 50% of the payments |
| How much of three years of growth comes from new users? | 45%. The other 55% comes from more payments per user |
| Which states get most of the first 5,000 people? | Andhra Pradesh 1,237, Karnataka 930, Maharashtra 819 |

## Limits

* The data shows payments made with the PhonePe app, also those to merchants of other companies. From April to September 2025 app users made 39.9 billion payments to businesses, and PhonePe's own merchants received 25.0 billion. So at least 37% went elsewhere.
* It shows nothing about users of other apps. A district with few PhonePe payments may be busy with another company.
* Active merchants are public for India only. The company knows them per district and should add them to the list.
* Merchants are counted when they sign up and hardly ever leave the count. Some of the 40.7 million inactive ones have closed.
* The results show what went together, not what caused it. Only a pilot can show the cause.
* The limits of 5 and 10 payments, of 10% new merchants, and the pay of a salesperson are choices of this project. They can be changed in the workbook or in `src/config.py`.
* The cost does not include speakers, card machines, service or merchants who leave. The ₹330 are revenue, not profit, and include loans and large merchants. With ₹100, assumed for a small shop, the payback takes more than three times as long.
* The number of all merchants in India, 56 to 58 million, is from March 2025.
* This project is not made or approved by PhonePe.

## Run it

With Python 3.12 or newer:

```
pip install -r requirements.txt
python run_all.py
pytest
```

It takes less than a minute. The data is included. The workbook is rebuilt without saved values, so open and save it once in Excel before running the last two tests. The report opens in Power BI Desktop, which is free.

## Sources and licence

* PhonePe Pulse data: [CDLA Permissive 2.0](https://cdla.dev/permissive-2-0/), text in `data/LICENSE_DATA.txt`.
* Every other number with page and link: `data/reference/sources.csv`.
* Code: MIT licence.
