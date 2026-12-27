American homes paid 17 cents per kilowatt-hour for electricity on average in 2025, a third more than the 13 cents of 2019. The rise was very uneven: about two thirds in California (from 19 to 31 cents) and Washington DC, under a tenth in Iowa. This dataset gives the price, sales, revenue and number of customers for homes, businesses, industry and transport in every state, each month since January 2010, from the US Energy Information Administration.

## What stands out

- **Prices rose fastest from 2021.** The US average home price went from 13.0 cents in 2019 and 13.7 in 2021 to 15.0 in 2022 and 17.2 in 2025.
- **The East Coast and California led.** After DC (69%) and California (64%) came Maine (55%), Maryland (49%), New York (47%) and New Jersey (42%). In Iowa, Nevada, Nebraska, Kansas and Alaska the rise was 9% to 14%.
- **Hawaii pays most**, 40 cents a kilowatt-hour for homes in 2025; North Dakota and Idaho pay least, 12 cents.
- **Businesses are using much more power in some states.** Sales to commercial and industrial customers together rose 53% in North Dakota, 40% in Virginia and 35% in Oregon and New Mexico between 2019 and 2025. Commercial sales alone, which include most data centres, rose 81% in Oregon and 60% in Virginia, but part of that looks like large customers moving from one class to the other: in Oregon commercial sales jumped by a third in January 2023 as industrial sales fell by a quarter.

## Data

- `data/monthly-by-state.csv`: one row per state, sector and month (50 states and DC, not Puerto Rico; five sectors: residential, commercial, industrial, transportation, total): revenue (thousand dollars), sales (megawatt-hours), customers and average price (cents per kilowatt-hour), about 51,000 rows from January 2010.
- `data/monthly-us.csv`: the same for the US as a whole.
- `data/annual-by-state.csv`: one row per state, sector and year, with the year's average price worked out as revenue divided by sales. The current year is year to date; `months` says how many months a row covers.

Average price is revenue divided by sales, so it includes fixed charges and taxes that go to the utility, and moves with the mix of customers. Recent months are EIA estimates from a sample of utilities, marked `preliminary`, and are revised when the full annual survey is in. Which sector a large customer such as a data centre falls in depends on its utility's rate class.

## Source and licence

US Energy Information Administration, [Form EIA-861M](https://www.eia.gov/electricity/data/eia861m/), sales and revenue ([sales_revenue.xlsx](https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx)). A work of the US federal government, in the public domain in the United States; EIA asks to be [credited as the source](https://www.eia.gov/about/copyrights_reuse.php). Please credit the US Energy Information Administration.

## Upkeep

Updated monthly by a scheduled job (`scripts/build.py`) after EIA publishes each month's figures, about two months after the month ends. `datapackage.json` records the latest month and the checksum of the file fetched.
