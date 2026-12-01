Validated by SOUBAI Zakaria (process engineer, fertilizer production line). Field heuristics for a human audit, not model output.

These checks guide the person who opens a flagged shift. They are not coefficients, not scores, and not a result of the model. No plant limit is stated in the data files, and none is invented here: every threshold belongs to the site's own references.

## Before going to the field (10 minutes, at the desk)

1. Read the shift's rank, score, and the explanation in the app ("Pourquoi ce shift ?"). Note which signal is highest.
2. Pull the shift log: production quantity, product or recipe, planned stops, maintenance work orders, operator notes.
3. Compare with the same line on the previous and next shift. A drift seen on several consecutive shifts points to equipment or a set-point. A drift on one shift points to an event or a reading error.
4. Rule out a data problem first: meter reset, wrong unit or scale, missing reading, changed baseline. A false alarm closed at the desk costs nothing in the field.

## consumption_gap_pct

The shift's consumption compared with the reference for that line, as a percent.

At the desk:
- Compare the meter reading with the line's usual consumption for the same product and the same regime.
- Check whether the baseline or the meter was changed, reset, or left on the wrong scale.
- Check whether the product, the recipe, or the set-point changed during the shift.

In the field:
- Look for losses that run whatever the output: steam or compressed-air leaks, open bypass or purge valves, failed steam traps, missing insulation on hot lines.
- Check burners and dryers: air-to-fuel setting, flame, and outlet temperature against the operating sheet.
- Check that the specific consumption (energy per tonne produced) is the real issue, not just a higher tonnage.

## idle_time_pct

The share of the shift spent idle or in standby, as a percent.

At the desk:
- Check whether the stop was planned.
- Check whether an upstream or downstream stop left the line waiting.

In the field:
- Check what kept running during the stop: fans, conveyors, pumps, heaters, burners on standby. Equipment left on with no product is pure loss.
- Check the shutdown and restart procedure, and whether the line stayed in standby longer than the plan.
- Note the cause of the stop (breakdown, feed shortage, clogging, quality hold). Repeated causes go to maintenance or planning, not to the shift team.

## load_variability_pct

The variation of the load during the shift, as a percent.

At the desk:
- Check whether starts and stops were more frequent than the schedule.
- Check whether the load was split unevenly across the shift.

In the field:
- Check whether the process hunted around its set-point: control loop tuning, a sticking valve, a faulty sensor.
- Check feed regularity: dosing, hopper level, recycle flow. An unstable feed makes the whole line consume more.
- Check for partial clogging (chutes, screens, cyclones) that forces repeated load changes.

## Closing the audit

Record one outcome per audited shift, in the same place every time:

| Outcome | Meaning | Next step |
| --- | --- | --- |
| Confirmed drift | A real excess with a found cause | Action owner and date. Re-check the next shifts |
| Explained | A real excess with a normal reason (product change, planned test) | Note the reason. No action |
| False alarm | Data or meter problem | Fix the data source |

These outcomes are the labels a real deployment needs. Fed back every month, they replace the simulated target and let the model be recalibrated on the site's own history.

## Safety

The score never stops a line. Any field check follows the site's safety rules: permit to work, lock-out before touching equipment, and the PPE required in the area. A person decides.

The three signals are model inputs. This note does not rank them and does not say which one produced a score.
