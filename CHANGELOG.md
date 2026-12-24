# Changelog

## [1.0.4] - 2026-12-24

- `baseline_spread.py` now stops instead of guessing when a number has a decimal comma, such as
  `12,50`, or when one column has both `950` and `1.100`. Before, it read 1250 and 1.1.
  Export your file with a decimal point and no dot between thousands.
- `lag_curve.py` reads `1.234,56` as 1234.56. Before, it was read as 1.23456.
- `examples/conversion-lag/output.txt` now has the line about observed final conversions that
  the script prints. The numbers are the same.

## [1.0.3] - 2026-12-24

- `view-through-credit-check-demand-gen` counted some conversions twice. When a campaign has
  view-through conversion optimization on, Google already puts those conversions inside
  `Conversions` ([Google](https://support.google.com/google-ads/answer/16399666)). The skill now
  asks for that setting first and takes them out of the sum. Its example shows both cases.
- `conversion-lag-read-demand-gen` and `bidding-strategy-fit-demand-gen` now follow the same rule.
- Both helpers leave out a `Total` row and say so. Before, `baseline_spread.py` read it as one
  more week and could answer "do not run" for a steady account.

## [1.0.2] - 2026-12-23

- `bidding-strategy-fit-demand-gen` now says that results can move after a target edit.
  Google's [Smart Bidding page](https://support.google.com/google-ads/answer/13020501) and its
  [Demand Gen guide](https://support.google.com/google-ads/answer/16797388) describe the effect
  on learning differently, so the skill says only what both support.

## [1.0.1] - 2026-10-12

- 14 worked examples labelled as illustrative; paste note added to the README.
- Lag helper now reads decimal-comma values correctly and labels observed conversion volume as descriptive rather than a sample-adequacy pass.

## [1.0.0] - 2026-08-15

First release. Fifteen skills for Demand Gen and YouTube campaigns in Google Ads.

The gap this pack fills: Demand Gen spends across four very different channels - YouTube,
Discover, Gmail and Display - and reports one blended result by default, counts engaged
views on its own terms, and credits conversions to people who never clicked. Most operator questions about it are therefore questions about the report rather
than about the campaign, and that is what these skills answer first.

Every threshold is labelled as a heuristic to recalibrate per account, not as a published
Google rule. Four skills refuse to answer under stated conditions rather than return a number the
data cannot support: `incremental-lift-design`, `feed-readiness-check`,
`conversion-lag-read` and `audience-signal-review`. `money-split-review` is not among
them; it falls back rather than refusing, which is why it is listed separately below.

Three changes came out of a deliverability review before release, which asks of every
skill whether it can produce value from data the reader actually has:

- `shorts-spend-review` was cut. It needed the same surface split as `money-split-review`
  and would have failed in the same accounts, so the pack would have shipped two skills
  that go quiet together.
- `money-split-review` was reshaped. It used to stop when the account could not report the
  split. It now falls back to the read the account can support, and says which of the two
  it ran.
- `new-customer-share` was added in the cut skill's place, because whether upper-funnel
  spend finds people who never bought is the question the campaign type is bought to answer
  and nothing in the pack covered it.
