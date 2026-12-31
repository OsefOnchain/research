# PM-1 Verdict Report: Kalshi Historical Maker-Side Microstructure Census

- **Overall Gating Verdict:** `INCONCLUSIVE / MIXED`
- **Run UTC:** `2026-11-27T13:57:31Z`
- **Study Window (60.0 exact UTC days):** `2026-09-21 00:00:00 UTC` through `2026-11-19 23:59:59 UTC` (Period A: `Sep 21–Oct 20`, Period B: `Oct 21–Nov 19`)
- **Manifest Verified:** `True`
- **Validity Gate Passed:** `True`

## 1. Validity & Integrity Gate (Binding)

- Catalog continuity (`2026-08-01..2026-11-19`): `True`
- Sampled-event fetch completeness (min across strata): `100.00%` (gate `>= 95.0%`)
- Market trade-volume exact match pooled (`|sum(count_fp) - volume_fp| <= 0.05`): `100.00%` (26832/26832, gate `>= 99.0%`)
- Market trade-volume exact match min across strata: `100.00%` (gate `>= 99.0%`)
- Side truth-table mismatches: `0` (gate `== 0`)
- Non-zero settlement-fee fields: `0` (gate `== 0`)
- Unsettled study-window markets (`unsettled_count`): `653`
- Excluded non-binary/voided markets: `25796`
- Dropped markets missing timestamps: `0`
- Early-knockout markets excluded from primary gating: `25019`

## 2. Gating Cells (6 Non-Sports Strata x 7 Buckets = 42 Cells)

| Stratum | Bucket | H1 ROCL_dd (95% CI) | H2 ROCL_port $50k (95% CI) | H2 $/mo $50k (95% CI) | H2 Filled Mkts | Holm p_adj | Verdict |
|---|---|---:|---:|---:|---:|---:|---|
| `S1_crypto_short` | `B0_deep_longshot` | -4010140.1% (-6366322.3%, -1669337.1%) | -4.1% (-8.9%, -0.8%) | \$-169 (\$-358, \$-33) | 9 | 1.0000 | **FAIL** |
| `S1_crypto_short` | `B1_longshot` | -4156200.0% (-5954111.4%, -2650028.0%) | -6557.7% (-10006.8%, -3515.5%) | \$-269,496 (\$-411,240, \$-144,475) | 32 | 1.0000 | **FAIL** |
| `S1_crypto_short` | `B2_low_mid` | -1592973.2% (-3094091.1%, 93035.2%) | -14421.3% (-23826.7%, -5002.1%) | \$-592,656 (\$-979,178, \$-205,565) | 82 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S1_crypto_short` | `B3_coinflip` | -79365.3% (-193721.4%, 67703.5%) | -2917.2% (-10071.7%, 4524.6%) | \$-119,886 (\$-413,904, \$185,942) | 68 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S1_crypto_short` | `B4_high_mid` | 617873.8% (131782.9%, 1025905.8%) | -124.4% (-5117.7%, 4361.4%) | \$-5,113 (\$-210,317, \$179,235) | 78 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S1_crypto_short` | `B5_favorite` | 340959.8% (208323.6%, 542509.1%) | 176.2% (-1349.0%, 1137.4%) | \$7,243 (\$-55,437, \$46,744) | 22 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S1_crypto_short` | `B6_deep_fav` | 105338.4% (49278.4%, 215485.0%) | 28.2% (0.0%, 75.2%) | \$1,158 (\$0, \$3,089) | 6 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S2_crypto_long` | `B0_deep_longshot` | -12585.1% (-68871.3%, 3485.7%) | -274.4% (-774.2%, -84.0%) | \$-1,327 (\$-2,726, \$-359) | 112 | 1.0000 | **FAIL** |
| `S2_crypto_long` | `B1_longshot` | 8145.8% (-10495.1%, 34578.1%) | -733.9% (-1479.7%, -361.4%) | \$-4,852 (\$-7,683, \$-2,462) | 178 | 1.0000 | **FAIL** |
| `S2_crypto_long` | `B2_low_mid` | 5252.8% (-5280.6%, 19053.8%) | -1740.1% (-3271.5%, -519.0%) | \$-9,111 (\$-15,956, \$-2,473) | 116 | 1.0000 | **FAIL** |
| `S2_crypto_long` | `B3_coinflip` | 2359.5% (-213.9%, 5634.1%) | -917.0% (-2055.9%, 322.8%) | \$-5,110 (\$-11,686, \$1,799) | 94 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S2_crypto_long` | `B4_high_mid` | -569.1% (-5579.5%, 2082.1%) | -998.9% (-1926.4%, -101.4%) | \$-4,121 (\$-8,174, \$-445) | 89 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S2_crypto_long` | `B5_favorite` | -431.9% (-2907.0%, 2280.3%) | -351.0% (-1202.5%, -77.3%) | \$-3,462 (\$-6,590, \$-653) | 76 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S2_crypto_long` | `B6_deep_fav` | 312.4% (71.1%, 1538.7%) | 31.3% (11.5%, 53.4%) | \$193 (\$78, \$336) | 35 | 0.0042 | **INCONCLUSIVE (R1)** |
| `S3_weather` | `B0_deep_longshot` | 17896.6% (-45679.0%, 104091.9%) | -72.5% (-138.3%, -41.7%) | \$-2,176 (\$-3,441, \$-1,113) | 66 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S3_weather` | `B1_longshot` | 8362.8% (-29639.6%, 54552.5%) | -534.5% (-978.8%, -377.1%) | \$-12,382 (\$-17,479, \$-7,812) | 95 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S3_weather` | `B2_low_mid` | 8155.3% (-13070.1%, 29275.5%) | -1810.8% (-4154.0%, -1231.1%) | \$-64,901 (\$-98,480, \$-33,879) | 100 | 1.0000 | **FAIL** |
| `S3_weather` | `B3_coinflip` | -3823.4% (-6336.0%, -897.2%) | -1935.8% (-3436.6%, -734.8%) | \$-79,554 (\$-132,019, \$-29,616) | 80 | 1.0000 | **FAIL** |
| `S3_weather` | `B4_high_mid` | -2689.8% (-9010.1%, 3499.8%) | -1213.3% (-2638.3%, -192.1%) | \$-36,355 (\$-70,847, \$-5,362) | 77 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S3_weather` | `B5_favorite` | -616.0% (-5081.7%, 3832.4%) | 89.9% (-232.9%, 379.9%) | \$2,694 (\$-6,939, \$10,665) | 76 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S3_weather` | `B6_deep_fav` | -153.8% (-1150.0%, 973.1%) | -240.3% (-1003.6%, 93.5%) | \$-9,877 (\$-30,287, \$2,913) | 45 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S4a_fin_daily` | `B0_deep_longshot` | -168484.1% (-2467012.0%, -32036.4%) | -106.0% (-265.7%, -0.8%) | \$-4,355 (\$-10,919, \$-32) | 9 | 1.0000 | **FAIL** |
| `S4a_fin_daily` | `B1_longshot` | -102652.5% (-4001709.6%, -21009.4%) | -742.3% (-2023.6%, -50.7%) | \$-30,505 (\$-83,163, \$-2,084) | 17 | 1.0000 | **FAIL** |
| `S4a_fin_daily` | `B2_low_mid` | -44130.9% (-1548138.9%, -628.9%) | -7461.9% (-12498.7%, -2778.5%) | \$-306,653 (\$-513,644, \$-114,184) | 65 | 1.0000 | **FAIL** |
| `S4a_fin_daily` | `B3_coinflip` | 6083.9% (-21324.4%, 167135.4%) | -2716.5% (-5858.9%, 86.2%) | \$-111,638 (\$-240,777, \$3,542) | 73 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S4a_fin_daily` | `B4_high_mid` | 62360.5% (-1009.3%, 749128.9%) | -3425.1% (-6702.6%, -450.1%) | \$-140,756 (\$-275,449, \$-18,495) | 46 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S4a_fin_daily` | `B5_favorite` | 23381.5% (9931.5%, 277550.1%) | 185.6% (14.9%, 446.9%) | \$7,628 (\$613, \$18,365) | 6 | 0.0836 | **INCONCLUSIVE (R6)** |
| `S4a_fin_daily` | `B6_deep_fav` | 21478.3% (5140.5%, 164151.6%) | 26.7% (0.3%, 72.4%) | \$1,099 (\$12, \$2,975) | 4 | 0.6474 | **INCONCLUSIVE (R6)** |
| `S5_politics_world` | `B0_deep_longshot` | -8537.3% (-13249.4%, -4310.9%) | -1100.4% (-2113.0%, -543.7%) | \$-3,893 (\$-6,631, \$-1,743) | 133 | 1.0000 | **FAIL** |
| `S5_politics_world` | `B1_longshot` | -3701.8% (-6478.4%, -1357.6%) | -1040.8% (-2035.8%, -403.5%) | \$-5,090 (\$-9,067, \$-1,551) | 94 | 1.0000 | **FAIL** |
| `S5_politics_world` | `B2_low_mid` | -1535.9% (-3473.7%, 161.5%) | -1521.4% (-3141.1%, -407.1%) | \$-5,235 (\$-9,101, \$-1,476) | 48 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S5_politics_world` | `B3_coinflip` | -1280.5% (-2154.5%, -581.5%) | -1017.9% (-2105.9%, -260.0%) | \$-4,419 (\$-8,087, \$-988) | 42 | 1.0000 | **FAIL** |
| `S5_politics_world` | `B4_high_mid` | -400.7% (-1141.2%, 103.1%) | -497.1% (-1267.4%, 52.7%) | \$-2,753 (\$-6,607, \$224) | 39 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S5_politics_world` | `B5_favorite` | 39.4% (-341.9%, 297.5%) | -301.9% (-904.5%, 59.1%) | \$-1,487 (\$-4,124, \$264) | 25 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S5_politics_world` | `B6_deep_fav` | 4.6% (-1046.6%, 481.8%) | 42.0% (17.8%, 68.8%) | \$218 (\$94, \$367) | 33 | 0.0042 | **INCONCLUSIVE (R1)** |
| `S6_culture_ent` | `B0_deep_longshot` | -3745.8% (-8576.5%, 1272.1%) | -197.4% (-412.2%, -42.7%) | \$-700 (\$-1,415, \$-152) | 26 | 1.0000 | **FAIL** |
| `S6_culture_ent` | `B1_longshot` | -936.6% (-3929.4%, 2813.1%) | -287.3% (-1146.8%, -18.8%) | \$-1,446 (\$-3,156, \$-77) | 15 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S6_culture_ent` | `B2_low_mid` | -834.6% (-2463.8%, 967.6%) | 148.3% (-825.0%, 1672.9%) | \$1,036 (\$-3,129, \$6,853) | 14 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S6_culture_ent` | `B3_coinflip` | -259.0% (-892.0%, 578.9%) | -420.1% (-2201.1%, -67.5%) | \$-2,588 (\$-5,496, \$-312) | 9 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S6_culture_ent` | `B4_high_mid` | -14.4% (-1601.0%, 1214.0%) | -194.2% (-1029.6%, 177.9%) | \$-1,272 (\$-4,857, \$821) | 10 | 1.0000 | **INCONCLUSIVE (R1)** |
| `S6_culture_ent` | `B5_favorite` | -125.0% (-1400.2%, 636.7%) | 21.6% (7.2%, 100.6%) | \$248 (\$60, \$489) | 10 | 0.0117 | **INCONCLUSIVE (R1)** |
| `S6_culture_ent` | `B6_deep_fav` | 264.0% (151.2%, 507.2%) | 3.4% (1.1%, 16.3%) | \$57 (\$14, \$111) | 13 | 0.0042 | **INCONCLUSIVE (R1)** |

## 3. Descriptive / Comparison Strata (Non-Gating)

| Stratum | Bucket | H1 ROCL_dd | H2 ROCL_port $50k | H2 $/mo $50k | H2 Filled Mkts | Status |
|---|---|---:|---:|---:|---:|---|
| `S4b_macro` | `B0_deep_longshot` | -16851.2% | -389.3% | \$-2,312 | 201 | FAIL |
| `S4b_macro` | `B1_longshot` | -6515.3% | -381.6% | \$-4,234 | 122 | FAIL |
| `S4b_macro` | `B2_low_mid` | -99.6% | -501.8% | \$-2,165 | 69 | INCONCLUSIVE (R1) |
| `S4b_macro` | `B3_coinflip` | -544.6% | -339.8% | \$-3,407 | 58 | FAIL |
| `S4b_macro` | `B4_high_mid` | 376.1% | -273.7% | \$-1,325 | 34 | INCONCLUSIVE (R1) |
| `S4b_macro` | `B5_favorite` | 737.4% | -15.0% | \$-258 | 34 | INCONCLUSIVE (R1) |
| `S4b_macro` | `B6_deep_fav` | 345.5% | -14.0% | \$-196 | 44 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B0_deep_longshot` | -2797.3% | 0.4% | \$0 | 1 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B1_longshot` | -6505.0% | 0.0% | \$0 | 0 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B2_low_mid` | 1739.0% | -63.3% | \$-99 | 3 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B3_coinflip` | -570.0% | -62.6% | \$-204 | 6 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B4_high_mid` | -3276.0% | 0.0% | \$0 | 0 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B5_favorite` | 679.2% | 0.5% | \$0 | 1 | INCONCLUSIVE (R1) |
| `S5_midterm_desc` | `B6_deep_fav` | 66.2% | 0.2% | \$0 | 2 | INCONCLUSIVE (R1) |
| `S7_sports` | `B0_deep_longshot` | 350750.1% | -1663.2% | \$-68,349 | 29 | FAIL |
| `S7_sports` | `B1_longshot` | 292966.2% | -4746.0% | \$-195,040 | 39 | INCONCLUSIVE (R1) |
| `S7_sports` | `B2_low_mid` | 232332.4% | -5727.7% | \$-235,384 | 69 | INCONCLUSIVE (R1) |
| `S7_sports` | `B3_coinflip` | 34318.3% | -1377.6% | \$-56,615 | 83 | INCONCLUSIVE (R1) |
| `S7_sports` | `B4_high_mid` | 18220.5% | 2675.1% | \$109,934 | 57 | INCONCLUSIVE (R1) |
| `S7_sports` | `B5_favorite` | -62126.1% | -1216.7% | \$-50,000 | 33 | INCONCLUSIVE (R1) |
| `S7_sports` | `B6_deep_fav` | -10965.4% | 75.5% | \$3,102 | 9 | INCONCLUSIVE (R1) |

## 4. Early-Knockout Descriptive Summary

- Count: `25019` markets (`expected_expiration_time > 2026-11-19 23:59:59 UTC` and `2026-09-21 <= settlement_ts <= 2026-11-19`)
- Total Volume (`volume_fp`): `1918555781.97`

