# Business requirements: where to sign up merchants

## Goal

Choose the districts for new salespeople so that the merchants they sign up are used, and find out early whether it works.

## Who uses it

| User | Needs |
|:--|:--|
| Head of merchant growth | A list of districts, the number of people for each, and the cost of an active merchant |
| State sales manager | The districts of the state, the limit for new merchants, what to do first |
| Finance | The assumptions behind the payback, open to change |
| Data team | A method that can be repeated every quarter, and a pilot that can be judged |

## User stories

1. As head of merchant growth I enter the number of new people and see which districts they go to, so that I can plan the hiring.
2. As a state sales manager I see why my districts are on the list or not, so that I can discuss it with my team.
3. As a finance manager I change the cost, the revenue and the share of active merchants, so that I see when a new merchant pays off.
4. As a member of the data team I get pairs of districts with a coin toss already made, so that the pilot can start without a discussion about who gets the people.

## Functional requirements

| No. | Requirement | Accepted when |
|:--|:--|:--|
| F1 | The list uses only facts known on the day it is made | Automatic test: later quarters are removed and the ranking stays the same |
| F2 | The list is tested on the past | Five start dates, compared with three other lists |
| F3 | A district gets no more than 10% new merchants in a year | Automatic test, and a check in the workbook |
| F4 | The big cities can be left out | One choice in the report and in the workbook |
| F5 | The workbook, the report, SQL and Python give the same plan | Automatic test, report compared by hand for three plans |
| F6 | The size of the pilot follows from past quarters | 5% more merchants are noticed in more than 8 of 10 replays in every group |
| F7 | Every outside number has a source | `data/reference/sources.csv` with page and link |

## How success is measured

| Measure | Today | Target for the pilot |
|:--|:--|:--|
| New merchants that stay active | Not public | 45% over the first year |
| New merchants per person and month | 14 on average | 14 or more |
| Payments of a district | Growing by 24% a year in the middle district | Only a warning sign, too noisy to judge the pilot |

## Not included

Pay of the salespeople in detail, speakers and card machines, loans to merchants, and the choice of streets or shops inside a district.

## Risks

| Risk | Answer |
|:--|:--|
| People sign up merchants that will never be used | Pay for activity, not for the sign up |
| Merchants pay themselves to look active | Count payments from different payers |
| Districts change their borders | Such districts are left out of every comparison over time |
| Districts with few payments feel left behind | They are part of the pilot, and the first task there is to find out why |
