DRAFT: domain heuristics to validate with SOUBAI Zakaria. Not model output.

These checks are process heuristics for a human audit. They are not coefficients, not scores, and not a result of the model. SOUBAI Zakaria validates this wording. No plant limit is stated in the data files, and none is invented here.

## consumption_gap_pct

The shift's consumption compared with the reference for that line, as a percent. A process engineer would:

- Compare the shift meter reading with the line's usual consumption for the same product and the same regime.
- Check whether the baseline or the meter was changed, reset, or left on the wrong scale.
- Check whether the product, the recipe, or the set-point changed during the shift.

## idle_time_pct

The share of the shift spent idle or in standby, as a percent. A process engineer would:

- Check whether the stop was planned.
- Check the shutdown and restart procedure, and whether the line stayed in standby longer than the plan.
- Check whether an upstream or downstream stop left the line waiting.

## load_variability_pct

The variation of the load during the shift, as a percent. A process engineer would:

- Check whether starts and stops were more frequent than the schedule.
- Check whether the load was split unevenly across the shift.
- Check whether the process hunted around its set-point.

The three signals are model inputs. This note does not rank them and does not say which one produced a score.
