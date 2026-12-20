# What I checked, and what the agent got wrong

## What the agent got wrong

The agent initially used integer division for wear percentage, which made cars close to their service limit show 0% wear. It also treated missing service readings as zero. I identified these issues by checking the calculations against the expected results.

## What I checked before I accepted its work

I checked that a car with 14,900 km since its last service correctly shows around 99.3% wear and gets flagged. I also checked that missing service readings do not automatically flag a car. I verified that the 80% threshold remained unchanged and ran the tests to check the results.

## What the data actually said

The analysis showed that distance since the last service, average daily kilometres, and load factor were the strongest breakdown indicators. Surprisingly, total odometer reading and vehicle age had almost no impact. This suggests that vehicle usage matters more than age or total mileage in this dataset.
