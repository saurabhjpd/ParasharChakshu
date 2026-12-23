# First marriage year pilot, version 1

This retrospective pilot asks whether chart timing adds information to age when ranking a person's first marriage year. It cannot estimate the probability of marrying or validate other topics. It is exploratory. The model developer knows some biographies. The split is by new subjects and the predictor is isolated from outcome fields. This is not independent adjudication.

## Lock before scoring

Use the following convenience sample of public figures. Do not replace exclusions. Julia Roberts and George Clooney emerged in a preliminary search for birth sources. Exclude Jennifer Aniston and Angelina Jolie because the existing event file names them.

Julia Roberts, George Clooney, Ben Affleck, Matt Damon, Tom Cruise, Denzel Washington, Robert Downey Jr., Nicolas Cage, Will Smith, Matthew McConaughey, Johnny Depp, Robin Williams, Sandra Bullock, Nicole Kidman, Reese Witherspoon, Gwyneth Paltrow, Drew Barrymore, Demi Moore, Cameron Diaz, Jennifer Lopez, Britney Spears, Mariah Carey, Whitney Houston and Beyoncé Knowles.

Use documented timed births rated A or AA (or an explicit birth certificate source), recorded civil offset and city coordinates. Exclude unverifiable or conflicting data. Freeze all eligible birth-only forecasts before entering labels. Record exclusions and sources. Use a separately sourced year for the earliest public marriage, including brief marriages. If evidence is ambiguous or the first marriage falls outside the horizon, report it separately. Never substitute a later marriage.

## Fixed experiment

Predict over 23 calendar years, birth year plus 18 through 40 inclusive. Use the 15th of February, May, August and November at 12 UTC. Use the production engine at 8aaaceb, Lahiri, mean nodes, angular Dasha balance and DE440s. No names or outcome information enter the engine. Higher values rank earlier in the forecast list.

- Uniform random ranking has mean percentile 50 and top-three hit rate 3/23.
- Age baseline uses negative absolute distance from 28. This is the median earliest recorded marriage year minus birth year for the 26 calibration subjects with a record in the legacy dataset. Their records may omit earlier marriages.
- Existing chart timing uses mean relationship timing activation across four samples.
- New chart candidate averages three within-person percentile ranks with equal weight. They are existing chart timing, period links and transit links. For each sample, count active MD, AD and PD levels whose lord is Venus, Darakaraka, the seventh lord or a seventh-house occupant. Each level counts at most once. Also count Jupiter and Saturn in or fully aspecting the seventh house, one point each. Average each measure over the four dates before ranking. This allows separate signals to contribute without requiring the rare simultaneous contact tested previously.
- Primary candidate averages the age and new chart percentiles equally. No fitting or tuning on this roster.

Primary endpoint is mean within-person percentile gain over the age baseline. A percentile is the fraction of the other 22 years outranked by the event year, counting ties as half. Report exact top-three hits with fractional credit at ties. Resample whole subjects 10,000 times with seed 42 for a descriptive paired 95% interval. Also report the number of people helped, tied and harmed. Publish all methods regardless of result.

A gain whose interval includes zero or a lower top-three rate fails the pilot. A positive pilot only merits replication. Keep the candidate and the age baseline outside production until independently replicated on a fresh cohort with outcomes withheld from development.
