The world keeps about 28 billion chickens at any one time, more than three for every person. In 1961 it was 3.9 billion, or 1.3 each. This dataset has the number of cattle, chickens, pigs, sheep, goats and a dozen other kinds of farm animal in each country, every year from 1961 to 2024.

Updated annually, after FAO's release around the end of December (see Upkeep).

## What stands out

- **Nearly four in five farm animals are chickens.** In 1961 it was about half. Fish and bees are not counted.
- **There are fewer cattle per person than there used to be.** The world herd grew from about 940 million to 1.6 billion, but the number of people grew faster: one animal for every three people in 1961, one for every five now.
- **China keeps nearly nine in ten of the world's farmed geese**, two-thirds of the ducks and 44% of the pigs. India has over half the buffaloes.
- **Australia's flock has more than halved.** It had 180 million sheep in 1970 and has 79 million now. China has the most today, about 183 million.
- **Fewer horses, more donkeys.** There are about 56 million horses, 10% fewer than in 1961. Donkeys are up by nearly half, to 54 million, though a big part of that is a recount in Sudan (see Caveats).

## Data

Every figure is the number of animals alive when they were counted, not the number slaughtered in a year. For chickens the difference is large: about 79 billion were slaughtered for meat in 2024, nearly three times the number alive at one time.

- `data/livestock.csv`: one row per country, animal and year, with `head` (number of animals) and `basis`: official, estimate or imputed (both by FAO), external (another organization) or unofficial. No row means no figure. You can add these rows up without counting anything twice.
- `data/regions.csv`: FAO's totals for the world, continents, the European Union and other groups. They overlap, so pick one `area_type`.
- `data/world.csv`: one row per year, a column for each animal, and `people`, the UN's world population (2024 is a projection).
- `data/top-keepers.csv`: the country with the most of each animal each year, and its share of the world total.

## Caveats

- **Many figures are estimates.** Under 40% of the 2024 country figures are official. For China's geese, ducks and chickens, only 1991 and 1992 are. Among the countries with the most of each main animal in 2024, only the cattle, sheep and pig figures are official.
- **Some jumps look like changes in counting, not in animals.** Indonesia's chicken figure went from 2.1 billion to 3.5 billion in 2017, two-thirds of that year's world increase. The US turkey figure fell from 282 million to 95 million in 1991, when the source changed. Sudan's donkeys went from an estimated 750,000 to an official 7.5 million in 2012, two-fifths of the world's rise since 1961. And the dip in the world's chickens in 1998 is mostly China's figure switching to an FAO estimate.
- **Borders.** Mainland China, Hong Kong, Macao and Taiwan have separate rows; "China, total" is in the regions file. The USSR, Yugoslavia, Czechoslovakia, the old Sudan and others stop the year before their successors start.
- **World totals can be higher than the countries added up**, by 3% for chickens and 17% for turkeys in 2024. FAO publishes no 2024 poultry figures for Germany, Italy, Spain and some others, but allows for them in its totals.
- **The year ends in September.** Animals counted from October 2023 to September 2024 are listed under 2024.
- **Two loose groups.** "Llamas and alpacas" is FAO's "other camelids", and "other rodents" includes guinea pigs. Both have figures only for Peru and Bolivia.

## Source and licence

Source: FAO. 2025. FAOSTAT: [Crops and livestock products](https://www.fao.org/faostat/en/#data/QCL), and FAO. 2026. FAOSTAT: [Annual population](https://www.fao.org/faostat/en/#data/OA) (UN World Population Prospects 2024). Accessed on 22 December 2026. Licence: CC-BY-4.0. The rows we use are in [`archive/`](https://github.com/datasets/livestock-numbers/tree/main/archive); the full 25 MB file is not kept.

Licence: [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). FAO's [database terms](https://www.fao.org/contact-us/terms/db-terms-of-use/en) say its datasets "are licensed under the Creative Commons Attribution-4.0 International licence (CC BY 4.0)". They also bar using the data to promote a company or product, or to suggest that FAO endorses one. DataHub reshaped the figures, renamed some animals and calculated the shares; FAO does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/livestock-numbers/blob/main/.github/workflows/update.yml) downloads FAO's file on the 9th of January, February and July. The build stops if a column, animal or unit changes, a year is missing, or the countries don't match FAO's totals. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
