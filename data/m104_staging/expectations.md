# M104 probe: predictions, written before the tool exists

Date: 2027-01-01. The human chose at M103's stop: one rate per cargo (the
mean of its long-haul routes), gas at 2025 spot, boil-off not freight,
pipelines kept at 0.6 with the published tariffs as a separate case.

Rates per tonne per 1,000 km of SEA distance, read from
`data/m103_staging/freight.json` (`chosen`): oil about 1.59, grain about
2.61, gas about 3.04. Today: 1.0 each. Pipelines (0.6) and rail (1.0) do
not change; the sea leg of the CPC lane and of SUMED does.

Cases: `today`; `oil`, `grain`, `gas` (one cargo re-priced each); `all`;
`all_tariff` (all, plus CPC at 38 a tonne and Atyrau-Samara at 21.68 per
1,000 km); `gastoll_only` (today plus the laden gas toll); `all_gastoll`;
`all_gastoll_rt` (round-trip gas toll).

A reasoning note that drives several predictions: multiplying ONE cargo's
sea freight by a constant cannot reorder that cargo's sea routes against
each other. It changes a choice only where sea freight meets a charge that
did not scale: a canal toll, a pipeline or rail lane, the relay charge, a
storage rent, a war-risk premium, a stop-price.

1. `all`, undisturbed: nobody short, no strait full in any month, no
   negative oil or gas price.
2. `all`, undisturbed: the bill rises by between 8,000 and 16,000 (today
   40,812.6).
3. `all`: a closed Hormuz strands the same tonnes of each cargo as today,
   within 0.5 Mt (crude 399.3).
4. `all`: the 2026 event, a closed Suez, the Black Sea closure and 2022
   each strand the same tonnes as today, within 0.5 Mt.
5. `all`, undisturbed: Yanbu ships MORE than today's 25.2 Mt, and more
   crude passes Suez (the toll matters less beside dearer freight).
6. `all`, undisturbed: Panama still carries under 1 Mt of gas. (The brief's
   prior said it would start carrying US gas. I now expect not, for the
   reason in the note above.)
7. `gastoll_only`: under 1 Mt of gas passes Suez (M101's finding again).
   `all_gastoll`: gas through Suez is within 1 Mt of `all` (it stays).
8. `all`, undisturbed: pipelines and rail together carry more tonnes than
   today, and CPC carries more than today's 38.6 Mt.
9. `gas` alone: no oil or grain annual price moves by more than 0.5.
   `oil` alone: no gas annual price moves by more than 0.5.
10. `all_tariff`: CPC carries less than in `all`, and Atyrau-Samara is no
    longer full (under 17.5 Mt).
11. `all`: closing Suez adds more to the bill than it does today.
12. `all`: the largest rise in any node's annual gas price is between 10
    and 50 a tonne.

Not measured by this probe, and said so: the implied fear, the duration
asymmetry and every scorecard figure. Those are M105's regeneration.

The stop rule (brief, decision 8): if prediction 1 fails, STOP and report.
