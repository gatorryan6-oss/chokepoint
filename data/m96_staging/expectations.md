# M96 expectations, committed before tools/m96_probe.py exists

Written 2026-12-27. The human chose at M95's stop: spare oil is the EIA's
spare capacity PLUS the oil stored in 2025. The netted ledger exists
(`oil_net.json`); no world has been solved on it. Already seen, so NOT
predicted, is today's world (Mt unmet; crude / gas / grain):

| run | bill | crude | gas | grain |
|---|---|---|---|---|
| undisturbed | 38,828.6 | 0 | 0 | 0 |
| hormuz_closed | 366,579.6 | 333.4 | 35.2 | 29.2 |
| hormuz_2026 (all year) | 138,993.3 | 118.6 | 35.2 | 0 |
| hormuz_2026_timed, foreseen | 40,263.6 | 0 | 0 | 0 |
| the same, learned in month 3 | 54,743.8 | 16.1 | 10.5 | 0 |
| russia_oil_embargo | 41,074.4 | 0 | 0 | 0 |
| spr_2022 | 40,054.1 | 0 | 0 | 0 |

## The worlds

| name | what |
|---|---|
| base | the dataset as it stands |
| net | the netted ledger, spare capacity plus stored oil (the choice) |
| net_capacity_only | the netted ledger, spare capacity alone (the option not chosen) |
| net_old_places | CONTROL: `net`'s demand and `net`'s total slack, but the slack sits where today's dataset has it (iraq, brazil, west_africa, argentina, in today's proportions). If the PLACE of the spare oil is what matters, this world is much closer to base than `net` is |

Only crude production and crude demand change. Stores keep their levels.
**Legal stock obligations keep today's Mt levels**: those laws count fuel used
at home or net imports of it, not crude refined for export, and scaled to
refinery intake south_korea's and europe_nw's would not fit their tanks. That
needs a proper answer in M97 and is not settled here.

## Predictions

1. **Healthy.** `net` undisturbed: nobody short in any month, no strait full,
   no monthly oil or gas price below zero.
2. **The bill** undisturbed rises, by 5 to 25 per cent (more crude is shipped).
3. **Hormuz carries more** undisturbed than its 56.7 per cent today, and stays
   under 80 per cent.
4. **Hormuz closed, all year**: crude unmet rises from 333.4 to between 400
   and 520.
5. **Hormuz 2026, all year**: crude unmet rises from 118.6 to between 190 and
   300.
6. **Hormuz 2026, four months, foreseen**: stops being free. Between 5 and 40
   Mt of crude goes unmet even with the release.
7. **The same, learned in month 3**: crude unmet rises from 16.1 to between 45
   and 90.
8. **2022** (both the embargo and the release scenario): still nobody short,
   because russia's exports fall from about 315 to 228 Mt and are easier to
   send elsewhere. This contradicts the brief's guess that some demand may
   strand.
9. **The control**: `net_old_places` with Hormuz closed is short by at least
   100 Mt less crude than `net`. If not, demand did it, not the place of the
   spare oil.
10. **The option not chosen** changes the Hormuz results less than the
    correction itself does: `net_capacity_only` is within 80 Mt of `net` with
    Hormuz closed.

STOP rule (the brief's 7 and 8): if prediction 1 fails, nothing is tuned; it
is reported and the human decides.
