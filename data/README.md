# Data

The three tables in this folder are made from [PhonePe Pulse](https://github.com/PhonePe/pulse), release of 30 November 2026, by `src/step1_load_data.py`. They are part of the repository, so nothing has to be downloaded.

| File | One row per | Columns |
|:--|:--|:--|
| `district_quarter.csv` | District and quarter, 27,411 rows | Payments, amount in rupees, registered users, registered merchants |
| `state_quarter.csv` | State and quarter | The same without the amount, payments split into business, person to person and bills |
| `india_quarter.csv` | Quarter | The same for India |

To rebuild them from the raw files:

```
git clone --depth 1 https://github.com/PhonePe/pulse data/raw/pulse
python src/step1_load_data.py
```

A newer release may hold restated numbers. PhonePe asks not to join this release with older ones.

| File in `reference/` | Content |
|:--|:--|
| `active_merchants.csv` | Registered, monthly active and daily active merchants from the company filing and the press |
| `merchant_payments.csv` | Payments received by registered merchants, from the company filing |
| `metro_districts.csv` | 41 districts in or around the eight largest cities, chosen by hand |
| `state_zone.csv` | Zone of every state |
| `sources.csv` | Every outside number with page and link |

PhonePe Pulse data is shared under the Community Data License Agreement, Permissive, Version 2.0. The text is in `LICENSE_DATA.txt`.
