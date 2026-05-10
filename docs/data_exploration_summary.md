# MillBrain — Data Exploration Summary
Generated: 2026-05-02 14:45 UTC
Database:  /home/rahulbg98/millbrain/data/millbrain.db

Loading tables from database …
  telemetry     876,100 rows
  errors          3,919 rows
  maintenance     3,286 rows
  failures          761 rows
  machines          100 rows

======================================================================
## 1. SENSOR RANGES PER MODEL TYPE
======================================================================
Normal operating envelopes — use these as baselines in equipment spec docs.

### VOLT
  Model          Mean      Std      Min       p5      p95      Max
  ──────────────────────────────────────────────────────────────
  model1       170.78    15.56    97.33   145.54   196.63   255.12
  model2       170.72    15.51    98.34   145.57   196.57   250.87
  model3       170.81    15.49   100.19   145.67   196.56   249.07
  model4       170.77    15.50   102.64   145.61   196.47   245.83

### ROTATE
  Model          Mean      Std      Min       p5      p95      Max
  ──────────────────────────────────────────────────────────────
  model1       446.37    52.95   138.43   357.82   531.43   659.03
  model2       446.81    52.53   173.38   358.81   531.57   670.72
  model3       446.51    52.71   173.63   358.59   531.28   695.02
  model4       446.71    52.57   167.10   358.94   531.23   683.49

### PRESSURE
  Model          Mean      Std      Min       p5      p95      Max
  ──────────────────────────────────────────────────────────────
  model1       101.27    11.46    56.73    83.85   120.94   185.95
  model2       101.22    11.38    57.40    83.81   120.92   170.86
  model3       100.67    10.85    51.25    83.69   118.74   182.11
  model4       100.67    10.86    51.24    83.59   118.77   174.79

### VIBRATION
  Model          Mean      Std      Min       p5      p95      Max
  ──────────────────────────────────────────────────────────────
  model1        40.44     5.41    19.24    31.88    49.55    70.59
  model2        40.39     5.38    19.48    31.87    49.39    71.75
  model3        40.40     5.36    16.22    31.88    49.39    76.79
  model4        40.34     5.36    14.88    31.83    49.28    71.95


======================================================================
## 2. ERROR FREQUENCY
======================================================================

  Total errors logged: 3,919

  ErrorID       Count   % of total Rank
  ──────────────────────────────────────
  error1        1,010        25.8%   #1  ← most common
  error2          988        25.2%   #2
  error3          838        21.4%   #3
  error4          727        18.6%   #4
  error5          356         9.1%   #5  ← least common

  Avg errors per machine per month (all types): 3.40

  Breakdown by error type:
  ErrorID       Avg/machine/month
  ────────────────────────────────
  error1                    1.464
  error2                    1.426
  error3                    1.352
  error4                    1.310
  error5                    1.134

======================================================================
## 3. ERROR-TO-FAILURE CORRELATION  (24 h pre-failure window)
======================================================================
Use this to write 'early warning signs' sections in troubleshooting guides.

### comp1  (192 total failures)
  ErrorID      Occurrences  Failures preceded   % of failures
  ────────────────────────────────────────────────────────────
  error1               189                184           95.8%
  error3                12                 12            6.2%
  error2                10                 10            5.2%
  error4                 8                  8            4.2%
  error5                 7                  7            3.6%

  Failures with NO preceding errors (silent):  8 / 192  (4.2%)

### comp2  (259 total failures)
  ErrorID      Occurrences  Failures preceded   % of failures
  ────────────────────────────────────────────────────────────
  error2               259                256           98.8%
  error3               259                256           98.8%
  error5                14                 14            5.4%
  error4                14                 14            5.4%
  error1                13                 12            4.6%

  Failures with NO preceding errors (silent):  2 / 259  (0.8%)

### comp3  (131 total failures)
  ErrorID      Occurrences  Failures preceded   % of failures
  ────────────────────────────────────────────────────────────
  error4               130                128           97.7%
  error2                10                 10            7.6%
  error3                 8                  7            5.3%
  error5                 6                  6            4.6%
  error1                 5                  5            3.8%

  Failures with NO preceding errors (silent):  3 / 131  (2.3%)

### comp4  (179 total failures)
  ErrorID      Occurrences  Failures preceded   % of failures
  ────────────────────────────────────────────────────────────
  error5               177                176           98.3%
  error3                21                 21           11.7%
  error2                19                 19           10.6%
  error1                11                 10            5.6%
  error4                 9                  9            5.0%

  Failures with NO preceding errors (silent):  2 / 179  (1.1%)


======================================================================
## 4. MAINTENANCE PATTERNS
======================================================================

  Total component replacements: 3,286

  Component      Replacements   % of total
  ────────────────────────────────────────
  comp2                   863        26.3%  █████████████████
  comp4                   811        24.7%  ████████████████
  comp3                   808        24.6%  ████████████████
  comp1                   804        24.5%  ████████████████

  Average days between replacements (per machine/component pair):
  Component     Mean days      Std    Min    Max
  ──────────────────────────────────────────────
  comp1              61.1     59.6     11    492
  comp2              57.2     59.3      5    349
  comp3              62.0     59.8     15    371
  comp4              61.6     60.6     15    395

======================================================================
## 5. MACHINE AGE DISTRIBUTION
======================================================================

  Age stats (years):
    Mean:   11.3
    Median: 12.0
    Std:    5.9
    Min:    0    Max: 20

  Distribution:
    1-5       20 machines  ████████████████████
    6-10      26 machines  ██████████████████████████
    11-15     24 machines  ████████████████████████
    16-20     29 machines  █████████████████████████████
    21-25      0 machines  

  Errors vs machine age:
  Bucket      Machines   Avg total errors   Avg errors/yr
  ────────────────────────────────────────────────────────
  1-5               20               39.5           17.88
  6-10              26               36.3            4.48
  11-15             24               42.5            3.06
  16-20             29               39.0            2.18
  21-25              0                nan             nan

  Pearson correlation (age vs total errors): 0.107
  → Weak correlation — machine age is not a strong predictor of error volume.

======================================================================
## 6. TEMPORAL PATTERNS
======================================================================

  Errors by hour of day:
  Hour     Count  Histogram
  ──────────────────────────────────────────────────
  00:00      126  ███
  01:00      132  ███
  02:00      142  ███
  03:00      112  ██
  04:00      127  ███
  05:00      117  ███
  06:00    1,122  ██████████████████████████████ ← peak
  07:00      119  ███
  08:00      135  ███
  09:00      113  ███
  10:00      124  ███
  11:00       98  ██ ← low
  12:00      120  ███
  13:00      130  ███
  14:00      128  ███
  15:00      129  ███
  16:00      113  ███
  17:00      124  ███
  18:00      127  ███
  19:00      108  ██
  20:00      127  ███
  21:00      108  ██
  22:00      116  ███
  23:00      122  ███

  Errors by month of year (seasonality — all years pooled):
  Month    Count  Histogram
  ──────────────────────────────────────────────────
  Jan        358  █████████████████████████████
  Feb        291  ███████████████████████ ← low
  Mar        351  ████████████████████████████
  Apr        326  ██████████████████████████
  May        314  █████████████████████████
  Jun        315  █████████████████████████
  Jul        299  ████████████████████████
  Aug        359  █████████████████████████████
  Sep        314  █████████████████████████
  Oct        368  █████████████████████████████ ← peak
  Nov        302  ████████████████████████
  Dec        322  ██████████████████████████

  Monthly error totals (calendar):
  Month        Count
  ────────────────────
  2015-01        356
  2015-02        291
  2015-03        351
  2015-04        326
  2015-05        314
  2015-06        315
  2015-07        299
  2015-08        359
  2015-09        314
  2015-10        368
  2015-11        302
  2015-12        322
  2016-01          2

  Range: min=2  max=368  mean=301  std=93

======================================================================
END OF EXPLORATION SUMMARY
======================================================================