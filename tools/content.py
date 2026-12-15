"""Site content. Every fact here is sourced from SecondBrain/profile.md (verified 2026-09-27).

Rules carried over from the profile:
- Status words are exact: "Journal submission", "SSRN preprint", "Working paper". Nothing is "published".
- Thesis: description only. No results until they are public claims in the thesis claims register.
- No GPA, no GRE. Official titles only. Wiley is "in preparation".
- No em or en dashes anywhere.
Fields ending in _html may contain inline HTML; everything else is escaped by build.py.
"""

SITE = {
    "base": "https://www.tanishkyadav.me",
    "name": "Tanishk Yadav",
    "email": "tanishkyadav@nyu.edu",
    "linkedin": "https://www.linkedin.com/in/tanishkyadav",
    "github": "https://github.com/tanishhky",
    "ssrn": "https://ssrn.com/author=8715020",
    "scholar": "https://scholar.google.com/citations?user=XKyUOj0AAAAJ",
    # Google Search Console HTML-tag token (the content="..." value only). Empty = no tag emitted.
    "google_site_verification": "",
    "resume": "/Tanishk_Yadav_Resume.pdf",
    "ga": "G-87P07T86WH",
    "shimko": "https://www.linkedin.com/in/davidcshimko/",
}

HERO = {
    "kicker": "MS Financial Engineering, New York University, May 2027",
    "tagline": "Quantitative research that only uses what was knowable at the time.",
    "lede_html": (
        "I work on rates, equity factors, volatility, and market structure, and I build the point-in-time "
        "data engines underneath them. Every result on this site is judged out of sample, and the ones that "
        "did not survive are reported next to the ones that did."
    ),
    "seeking": "Seeking full-time quantitative research roles from summer 2027.",
    "stats": [
        ("2", "SSRN preprints"),
        ("5", "research systems, each tested"),
        ("5", "papers, all with code"),
        ("11,000+", "Treasury auctions in my thesis data"),
    ],
}

PRINCIPLES = [
    ("Point-in-time by construction",
     "Every data read is stamped with the moment it became knowable. Filings are dated to the second the SEC "
     "accepted them, and macro series are read as first published wherever the release history exists, so "
     "a backtest cannot see a number before the market did."),
    ("Tests that are allowed to fail",
     "Out-of-sample splits, heteroskedasticity-robust inference, and multiple-testing control. When a better "
     "test kills a result, the result goes, and the correction is published next to the finding and in a "
     "dated log on the research page."),
    ("Research that ships",
     "Tested code behind every paper, full-stack research platforms, and scheduled live systems, built by one "
     "person who can explain every line."),
]

# ---------------------------------------------------------------- research
PAPERS = [
    {
        "slug": "concentrated-sectors",
        "title": "Too Big to Co-Move: Concentration and Sector Connectedness Around the World",
        "short": "Too Big to Co-Move",
        "chip": "SSRN preprint",
        "chip_kind": "ssrn",
        "status": "SSRN preprint 6475898, October 2026. Not peer reviewed.",
        "date": "October 2026",
        "pub_date": "2026/10/13",
        "pdf": "/papers/yadav-2026-too-big-to-co-move.pdf",
        "code": "https://github.com/tanishhky/sp500-sector-analysis",
        "ssrn": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6475898",
        "card_finding": "Concentrated sectors co-move less with the rest of the market: a one-point rise in top-three share lowers monthly R\u00b2 by 0.75 points (permutation p = 0.04), though concentration does not explain why markets disconnected.",
        "question": "The ten largest firms rose from 24% to 41% of S&P 500 market capitalization between 2018 and 2025, and by August 2026 connectedness among the eleven sectors had reached its lowest level in the sample. Does concentration explain the disconnection?",
        "abstract": (
            "The ten largest firms rose from 24% to 41% of S&P 500 market capitalization between 2018 and 2025, and by "
            "August 2026 connectedness among the eleven GICS sectors had reached its lowest level in the sample. This "
            "paper asks whether concentration explains the disconnection, using daily returns of the Select Sector SPDR "
            "funds from October 2018 to August 2026, an uncapped constituent panel with point-in-time membership, a "
            "filtered TVP-VAR, and constituent panels for ten other major markets. Concentrated sectors co-move less "
            "with the rest of the market. On uncapped U.S. returns, a one-point rise in a sector's top-three share "
            "lowers its monthly R\u00b2 against the other ten sectors by 0.75 points, and the result holds when "
            "concentration paths are randomly reassigned across sectors (p = 0.04). The mechanism is granular: in every "
            "market studied, a sector's three largest firms co-move less with the market than the rest of the sector, "
            "in 78% of 933 sector-years. The link between concentration and co-movement reappears in Japan, Canada and, "
            "more weakly, the United Kingdom, but not in the other seven markets. Everywhere, the shift in weight "
            "toward the largest firms is small in aggregate, and sector co-movement fell after 2025 in eight of eleven "
            "markets, including several where concentration fell. Net directional connectedness, the usual way to read "
            "such results, depends on how the variance decomposition is normalized and overstates the link. "
            "Concentration explains which sectors are least connected, not why markets disconnected."
        ),
        "results": [
            ("-0.75 pts", "monthly R\u00b2 against the other ten sectors per one-point rise in top-three share, uncapped U.S. returns (permutation p = 0.04)"),
            ("78%", "of 933 sector-years, across eleven markets, in which a sector's three largest firms co-move less with the market than the rest of the sector"),
            ("3 of 10", "other markets where the concentration link reappears: Japan, Canada and, more weakly, the United Kingdom"),
            ("< 1 pt", "change in U.S. average squared correlation from holding top-three weights at 2018 levels, against a 28-point fall since 2018"),
            ("88.9%", "peak total connectedness (16 March 2020); sample low 53.7% (August 2026)"),
            ("0 of 110", "Granger lead-lag links surviving heteroskedasticity-robust tests; classical tests appear to find 90"),
        ],
        "figures": [
            ("cs-tci", "Total connectedness index, daily. Panel (a): returns, filtered TVP-VAR and a 200-day rolling VAR. Panel (b): log range volatility, filtered TVP-VAR."),
            ("cs-concentration-link", "Top-three share and co-movement with the rest of the market, uncapped constituent returns. Panel (a): change in sector R\u00b2 against the change in top-three share, 2018-19 to 2025-26. Panel (b): binned scatter after removing sector and month fixed effects."),
            ("cs-granular-world", "Granular pattern and sector co-movement in eleven markets. Panel (a): R\u00b2 of each sector's three largest firms and of the rest of the sector on the market's other sectors. Panel (b): mean squared pairwise correlation among sector returns by year."),
        ],
        "methods": [
            "Filtered TVP-VAR connectedness with forgetting factors (Antonakakis, Chatziantoniou and Gabauer 2020), so every date uses only data available on that date",
            "Uncapped constituent returns on point-in-time S&P 500 membership: historical share counts, the 2023 GICS reclassification, dual-class deduplication, 78 since-removed firms recovered; the same design for ten other markets",
            "Panel regressions with sector and month fixed effects, Driscoll-Kraay errors, a wild cluster bootstrap and a permutation test that reassigns concentration paths across sectors",
            "Firm-level decomposition of every sector into its three largest firms and the rest, plus a counterfactual that holds top-three weights at their 2018 levels",
        ],
        "limits": [
            "The cross-market link is weak: it appears in Japan, Canada and, more weakly, the United Kingdom, not in the other seven markets, and other-market panels use current index membership.",
            "Concentration explains which sectors are least connected, not why markets disconnected: holding top-three weights at 2018 levels moves the U.S. result by less than one point.",
            "The usual net-directional reading depends on how the variance decomposition is normalized and overstates the link: under the scalar normalization the concentration effect on net connectedness disappears.",
        ],
        "keywords": ["connectedness", "market concentration", "granularity", "normalization", "randomization inference", "TVP-VAR"],
        "jel": "C12, C23, C32, G12, L11",
        "bibtex": "@article{yadav2026toobig,\n  title   = {Too Big to Co-Move: Concentration and Sector Connectedness Around the World},\n  author  = {Yadav, Tanishk},\n  year    = {2026},\n  journal = {SSRN Electronic Journal},\n  note    = {Preprint, abstract 6475898}\n}",
    },
    {
        "slug": "ratewalk",
        "title": "RateWalk: What a Policy-Rate Chain Should Remember",
        "short": "RateWalk: Forecasting Policy Rates",
        "chip": "Working paper",
        "chip_kind": "working",
        "status": "Working paper, December 2026 (revises the July 2026 version). Not peer reviewed.",
        "date": "December 2026",
        "pub_date": "2026/12/12",
        "pdf": "/papers/yadav-2026-ratewalk.pdf",
        "code": "https://github.com/tanishhky/RateWalk",
        "ssrn": None,
        "card_finding": "A policy-rate forecast has to remember the cycle: three months of memory cut log-loss in the US, UK and euro area (US 0.793 to 0.704, p < 0.001), while inflation regimes help only in the euro area.",
        "question": "A first-order Markov chain remembers one month. Is that enough to forecast the next policy-rate move, and is the inflation regime or the recent cycle the better thing to remember?",
        "abstract": (
            "I forecast next month's change in the policy rate of the Federal Reserve, the Bank of England and the "
            "European Central Bank out of sample, using only information public at the time, and score every "
            "forecast by log-loss. A first-order Markov chain on monthly moves beats base rates in the United States "
            "(p = 0.022) and, more weakly, the United Kingdom (p = 0.068), and it reads the order of events: when the "
            "months are shuffled its edge disappears in all three economies (permutation p = 0.005, the floor for "
            "200 shuffles). But one month of memory is too little. A hold month in the middle of a hiking cycle and "
            "a hold month in a long pause look identical to the chain. Conditioning on the direction of the last "
            "three months, shrunk toward the plain chain by empirical Bayes, cuts log-loss from 0.793 to 0.704 in "
            "the United States, 0.686 to 0.634 in the United Kingdom and 0.601 to 0.509 in the euro area "
            "(Diebold-Mariano p < 0.001 in each), in both halves of the sample. Conditioning on the inflation regime "
            "instead overfits; shrinkage repairs the damage, but the repaired model is not measurably better than the "
            "plain chain in the United States (p = 0.150) or the United Kingdom (p = 0.346). A Treasury-bill proxy "
            "for market pricing complements the chain, and their blend scores 0.668 against 0.848 for base rates. A "
            "duration-timing rule built on the forecasts does not beat constant-maturity bonds. The forecasting edge "
            "is in calibration, not in a simple trade."
        ),
        "results": [
            ("0.793 to 0.704", "US out-of-sample log-loss, first-order chain to the three-month memory chain, 323 months from 2000 (Diebold-Mariano p < 0.001)"),
            ("3 of 3", "economies where memory beats the chain at p < 0.001: also UK 0.686 to 0.634 and euro area 0.601 to 0.509"),
            ("200 of 200", "shuffles of the months in which the chain's edge over base rates turns negative, in every economy"),
            ("49% vs 4%", "chance of a US hike next month after a hold that follows net tightening, against after a flat quarter"),
            ("1 of 3", "economies where shrunk inflation regimes beat the chain (euro area, p = 0.003; US 0.150, UK 0.346)"),
            ("Null", "a duration-timing rule on the forecasts does not beat constant-maturity bonds"),
        ],
        "figures": [
            ("rw-replication", "Out-of-sample log-loss by economy. Raw inflation regimes raise it; three months of memory lowers it the most, in all three."),
            ("rw-shuffle", "The chain's edge over base rates with the months in order (red) and in 200 random orders (grey). Shuffled, it never beats base rates."),
        ],
        "methods": [
            "Markov chains on monthly moves in the policy rate itself (fed funds target, Bank Rate, ECB deposit rate), estimated walk-forward",
            "Memory context: the sign of the summed moves over the last three months, shrunk toward the plain chain by empirical Bayes",
            "Inflation read as first published: ALFRED vintages in the US, the ONS rate in the UK, the euro-area HICP with its revisions checked",
            "Diebold-Mariano tests with Newey-West errors, permutation tests on the order of months, every number regenerated by one script",
        ],
        "limits": [
            "Monthly forecasts, not meeting by meeting; the market benchmark is a Treasury-bill proxy, not fed funds futures.",
            "The value is calibrated probabilities, not a tradeable duration signal.",
            "The July 2026 version scored the month-end effective rate and broken UK and German inflation data; its numbers are superseded.",
        ],
        "keywords": ["monetary policy", "Markov chain", "empirical Bayes", "forecast evaluation", "point-in-time data"],
        "jel": None,
        "bibtex": "@techreport{yadav2026ratewalk,\n  title       = {RateWalk: Forecasting Fed Rate Decisions with a Shrunk Markov Chain. What a Policy-Rate Chain Should Remember: The Cycle, Not the Inflation Regime},\n  author      = {Yadav, Tanishk},\n  year        = {2026},\n  institution = {NYU Tandon School of Engineering},\n  type        = {Working paper}\n}",
    },
    {
        "slug": "volatility-managed-factors",
        "title": "Calm Months, Crash Months: Why Volatility Management Pays for Momentum and Not the Market",
        "short": "Calm Months, Crash Months",
        "chip": "SSRN preprint",
        "chip_kind": "ssrn",
        "status": "SSRN preprint 7113079, September 2026. Not peer reviewed.",
        "date": "September 2026",
        "pub_date": "2026/09/28",
        "pdf": "/papers/yadav-2026-calm-months-crash-months.pdf",
        "code": "https://github.com/tanishhky/Equity-Factor-Volatility-Analysis",
        "ssrn": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7113079",
        "card_finding": "Built with only past data, capped leverage and trading costs, volatility management lifts momentum's Sharpe ratio from 0.43 to 0.94 and helps none of the other five factors. A closed-form formula for momentum's market beta explains why.",
        "question": "Scaling a factor's exposure by the inverse of its recent variance raises many Sharpe ratios in Moreira and Muir (2017), but in real time most of the gains disappear and momentum survives. Why momentum, and why not the market, for which the rule was first proposed?",
        "abstract": (
            "Built with only past data, capped leverage and trading costs, volatility management improves momentum, "
            "from a Sharpe ratio of 0.43 to 0.94 over July 1973 to August 2026, but none of the other Fama-French "
            "factors. We explain why. Sorting stocks on past returns loads momentum on the market in proportion to the "
            "market's own return over the formation window. Using Tweedie's formula, we derive this beta in closed form "
            "from two cross-sectional quantities, the dispersion of stock betas and the density of past returns at the "
            "portfolio breakpoints, and test it on CRSP with no fitted parameter. Against realized betas from 1932 to "
            "2025, the prediction has a slope of 0.92 (standard error 0.19) and 79% of the explanatory power of an "
            "in-sample regression: it captures how momentum's beta moves, while the realized level sits 0.20 below the "
            "prediction. Months after market declines are 29% of the sample and supply 71% of the covariance through "
            "which timing adds to momentum's return. If the market's premium rises with its variance, the same logic "
            "implies that the market should not be volatility-timed; in our sample it is not improved by it."
        ),
        "results": [
            ("0.43 to 0.94", "momentum's Sharpe ratio in real time, net of costs, July 1973 to August 2026 (Holm-adjusted p = 0.023)"),
            ("0 of 5", "other factors whose Sharpe ratio improves significantly; the market's falls from 0.51 to 0.48"),
            ("76 to 23", "momentum's largest loss at equal volatility, in percentage points"),
            ("0.92", "slope of realized on predicted momentum beta, CRSP 1932 to 2025, no fitted parameter (standard error 0.19)"),
            ("29% / 71%", "share of months that follow market declines, and their share of the covariance through which timing adds to momentum's return"),
            ("0.78 to 0.97", "managed momentum's Sharpe ratio across variance signals, block lengths, caps, scaling rules and start dates"),
        ],
        "figures": [
            ("vm-terciles", "Annualized mean factor return by tercile of the real-time managed exposure, before and after the published samples end. Turbulent months are the third with the lowest exposure, that is, the highest prior variance."),
            ("vm-formation-beta", "Realized market beta of French's momentum in the month after formation, within each decile of the predicted beta, July 1932 to December 2025, with 95% intervals. Dashed: the exact prediction; solid: the fitted relation."),
        ],
        "methods": [
            "Every position uses only data available at the end of the prior month: an expanding-window scale constant, exposure capped at 1.5, and 14 basis points per unit of exposure change",
            "Variance from daily returns with a one-month half-life, chosen for momentum on 1973 to 2016 data among 24 variants fixed in advance",
            "Sharpe ratios compared with the Ledoit-Wolf studentized block bootstrap, Holm-adjusted across the six factors",
            "A closed-form formula for momentum's market beta via Tweedie's formula, tested on CRSP with no fitted parameter; the test was registered before the data were downloaded",
        ],
        "limits": [
            "The formula captures how momentum's beta moves, not its level: realized betas sit 0.20 below the prediction, so a joint test of an exact prediction rejects.",
            "After the published samples end the gain is smaller, 0.21 to 0.44 over 116 months, and the change between the periods is not significant (p = 0.24).",
            "Net figures charge costs on changes in exposure, not on the trading inside each factor portfolio.",
        ],
        "keywords": ["volatility-managed portfolios", "momentum", "time-varying beta", "Tweedie's formula", "factor timing"],
        "jel": "G11, G12, G14",
        "bibtex": "@article{yadav2026calmmonths,\n  title   = {Calm Months, Crash Months: Why Volatility Management Pays for Momentum and Not the Market},\n  author  = {Yadav, Tanishk},\n  year    = {2026},\n  journal = {SSRN Electronic Journal},\n  note    = {Preprint, abstract 7113079}\n}",
    },
    {
        "slug": "voledge",
        "title": "VolEdge: Measuring and Trading the Variance Risk Premium with Model-Free Risk-Neutral Moments",
        "short": "VolEdge: The Variance Risk Premium",
        "chip": "Working paper",
        "chip_kind": "working",
        "status": "Working paper, December 2026 (revises the July 2026 version). Not peer reviewed.",
        "date": "December 2026",
        "pub_date": "2026/12/12",
        "pdf": "/papers/yadav-2026-voledge.pdf",
        "code": "https://github.com/tanishhky/voledge",
        "ssrn": None,
        "card_finding": "A full-stack platform that extracts risk-neutral moments from live option chains without a pricing model; GARCH volatility targeting cut the worst drawdown 40% against the same average exposure, with no significant Sharpe gain.",
        "question": "The gap between what options price and what the underlying realizes is the variance risk premium. Can it be measured model-free, and does it pay to trade?",
        "abstract": (
            "VolEdge is a full-stack research platform built around a single thesis: the gap between what options "
            "price and what the underlying realizes is the risk premium, and that gap can be measured and traded. "
            "The platform extracts the risk-neutral distribution model-free via Bakshi-Kapadia-Madan (BKM) moments "
            "and compares it, horizon-matched, against the physical distribution estimated from realized returns; "
            "the spread Q minus P is surfaced for variance, skew, and kurtosis. A no-look-ahead walk-forward engine "
            "then backtests premium-driven strategies. Two results, out of sample, net of modeled costs, with Sharpe "
            "ratios on returns in excess of T-bills. A GARCH(1,1) volatility-targeted strategy cut the maximum "
            "drawdown from -46.1% to -27.8% (June 2008 to November 2026) against a constant SPY/T-bill mix holding "
            "the same average exposure; its Sharpe gain (0.68 against 0.58) is not statistically distinguishable "
            "from zero. A naive long-only variance-premium harvest earned a Sharpe of 0.16 with a 71.6% drawdown "
            "over 2012-2026 (SPY 0.79) and lost money over 2019-2024, consistent with the premium being "
            "compensation for crash risk rather than harvestable alpha. The BKM extractor is validated against Black-Scholes chains of known "
            "volatility, and the backtest engine reproduces buy-and-hold to 0.000 pp at any rebalance frequency."
        ),
        "results": [
            ("-27.8% vs -46.1%", "maximum drawdown of the GARCH volatility-targeted SPY/T-bill strategy vs a constant mix at its own 88% average exposure, June 2008 to November 2026, net of costs"),
            ("0.68 vs 0.58", "excess-return Sharpe vs the same constant mix; the gap's 90% bootstrap interval [-0.04, +0.25] includes zero"),
            ("0.16", "Sharpe of a naive variance-premium harvest over 2012-2026, with a 71.6% drawdown: the premium pays for crash risk"),
            ("0.000 pp", "difference between the backtest engine and buy-and-hold at any rebalance frequency"),
        ],
        "figures": [
            ("ve-garch-volmanaged", "Growth of $1, June 2008 to November 2026, net of costs: the GARCH volatility-targeted strategy against SPY and a constant mix at the same average exposure."),
        ],
        "methods": [
            "Bakshi-Kapadia-Madan model-free risk-neutral variance, skew and kurtosis from live option chains",
            "Implied volatility and Greeks computed locally (Black-Scholes with Brent root-finding); runs on free data with no API key",
            "Walk-forward engine with strict t-1 data boundaries, sandboxed user strategies, and a parameter-sensitivity surface",
            "FastAPI backend and a React front end with 18+ panels, including a 3D implied-volatility surface",
        ],
        "limits": [
            "The fair benchmark is a constant mix at the same average exposure; against it the volatility-targeting gain is a drawdown result, not a Sharpe result.",
            "Free data (yfinance); until December 2026 the engines reported return over volatility as Sharpe, and the July figures (Sharpe 0.85 vs 0.68) are withdrawn.",
        ],
        "keywords": ["variance risk premium", "risk-neutral moments", "BKM", "volatility targeting", "walk-forward backtesting"],
        "jel": None,
        "bibtex": "@techreport{yadav2026voledge,\n  title       = {VolEdge: Measuring and Trading the Variance Risk Premium with Model-Free Risk-Neutral Moments},\n  author      = {Yadav, Tanishk},\n  year        = {2026},\n  institution = {NYU Tandon School of Engineering},\n  type        = {Working paper}\n}",
    },
    {
        "slug": "regime-detection",
        "title": "Multi-Scale Regime Detection with Fuzzy Aggregation: Corrected Results after Removing a One-Day Look-Ahead",
        "short": "Multi-Scale Regime Detection",
        "chip": "Corrected",
        "chip_kind": "plain",
        "status": "SSRN preprint 6484679, revised December 2026. The July results are withdrawn: a one-day look-ahead in execution.",
        "date": "December 2026",
        "pub_date": "2026/07/13",
        "pdf": "/papers/yadav-2026-multi-scale-regime-detection.pdf",
        "code": "https://github.com/tanishhky/regime-adaptive-portfolio",
        "ssrn": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6484679",
        "card_finding": "The July backtest let each day's weights earn that same day's return. Traded on what it knew, the overlay scores Sharpe 0.36 against 0.67 for holding its average exposure constant.",
        "question": "Can a crash-avoidance overlay suppress false alarms by requiring independent stress signals to agree? The published answer rested on an execution bug.",
        "abstract": (
            "Revised December 2026. The April and July versions reported that the overlay held its worst "
            "drawdown to a small fraction of SPY's with a Sharpe ratio near 1; those results came from a one-day "
            "look-ahead in execution, in which weights computed at the close of day t, from data that included day "
            "t, were paid the return of day t. This version fixes the timing, corrects two smaller errors in how "
            "returns and drawdowns were measured, and reruns every experiment. From 2009 to 2025 the overlay earns "
            "a Sharpe ratio of 0.36 with a worst drawdown of -11.6%, at 39% average equity exposure; holding SPY at "
            "that exposure, with the rest in cash, earns 0.67 with a worst drawdown of -14.4%. The overlay loses "
            "less than that mix in four of five crashes, but gives back more in the months after each trough and in "
            "calm markets. On shuffled, demeaned returns, where nothing can be forecast, the original engine earns a "
            "mean Sharpe ratio of 1.03 and the corrected engine -0.02. The design is unchanged: four detectors (CUSUM "
            "on z-scored returns, cross-sector correlation, market breadth and skewness) are fused by "
            "sigmoid-membership fuzzy inference with a max-of-top-2 rule, and eleven sector ETFs are sorted into "
            "baskets by GARCH(1,1)-t volatility and Ornstein-Uhlenbeck recovery half-life."
        ),
        "results": [
            ("0.36 vs 0.67", "Sharpe of the overlay with correct timing vs a constant SPY and cash mix at its own 39% average exposure, 2009 to 2025"),
            ("-11.6% vs -14.4%", "worst drawdown, overlay vs the same constant mix (SPY -34.1%)"),
            ("1.03 vs -0.02", "placebo: mean Sharpe on shuffled, demeaned returns, engine before vs after the fix"),
        ],
        "figures": [
            ("svg:regime", "Four detectors feed a max-of-top-2 fuzzy consensus: the system de-risks only when at least two agree. The design stands; its published performance does not."),
        ],
        "methods": [
            "Detectors: Page CUSUM on z-scored returns, rolling cross-sector correlation, market breadth, rolling skewness",
            "Sigmoid-membership fuzzy inference with a max-of-top-2 rule",
            "Baskets from GARCH(1,1)-t volatility terciles and Ornstein-Uhlenbeck recovery half-life; implicit cash",
            "Walk-forward: 504-day training window, 63-day steps; a test now proves a past return cannot change when a later day is altered",
            "Placebo: shuffled, demeaned returns run through the engine before and after the fix",
        ],
        "limits": [
            "Traded on information it actually had, the overlay does worse than holding its average exposure constant; it cuts losses in sharp crashes and gives them back in the rebound.",
            "Price returns, as the engine trades on unadjusted closes; with dividends the comparison holds (0.48 vs 0.78).",
        ],
        "keywords": ["look-ahead bias", "backtest validation", "placebo test", "regime detection", "fuzzy consensus", "CUSUM", "walk-forward validation"],
        "jel": "C52, C53, G11, G17",
        "bibtex": "@article{yadav2026regime,\n  title   = {Multi-Scale Regime Detection with Fuzzy Aggregation: Corrected Results after Removing a One-Day Look-Ahead},\n  author  = {Yadav, Tanishk},\n  year    = {2026},\n  journal = {SSRN Electronic Journal},\n  note    = {Preprint, abstract 6484679; revised December 2026, earlier results withdrawn}\n}",
    },
]

# ---------------------------------------------------------------- corrections log (newest first)
# Every claim withdrawn, retracted or replaced. Dates and numbers match profile.md Section 13 and the papers.
CORRECTIONS = [
    {"date": "15 Dec 2026", "slug": "regime-detection", "kind": "Metric corrected",
     "claim": "With the timing fixed, Sharpe 0.24 against 0.58 for a constant mix at the same exposure, worst drawdown -12.3% against -15.0%.",
     "why": "The engine added up its holdings' log returns instead of compounding their simple returns, which understated every diversified or part-cash portfolio by about 0.4% to 0.6% a year, and the Sharpe ratio was taken on log returns.",
     "now": "Sharpe 0.36 against 0.67, worst drawdown -11.6% against -14.4%. The conclusion is unchanged."},
    {"date": "12 Dec 2026", "slug": "regime-detection", "kind": "Results withdrawn",
     "claim": "Maximum drawdown -6.2% vs -41.7% for SPY, Sharpe 0.97, and Sharpe 1.21 and 1.04 on factor and international portfolios.",
     "why": "A one-day look-ahead in execution: each day's weights earned that same day's return. On shuffled returns, with nothing to predict, the old engine still scored a Sharpe near 1.",
     "now": "With the timing fixed, 2009 to 2025: Sharpe 0.36 against 0.67 for a constant SPY and cash mix at the same 39% average exposure (revised paper, December 2026)."},
    {"date": "12 Dec 2026", "slug": "voledge", "kind": "Metric corrected",
     "claim": "A GARCH volatility-targeted strategy beat SPY, Sharpe 0.85 vs 0.68, with a 41% smaller drawdown (2019 to 2024).",
     "why": "The engines divided annual return by volatility without subtracting the T-bill rate, and compared a part-cash strategy with fully invested SPY.",
     "now": "Excess-return Sharpe against a constant mix at the same 88% average exposure, June 2008 to November 2026: worst drawdown -27.8% vs -46.1%, Sharpe 0.68 vs 0.58, a gap that is not statistically significant."},
    {"date": "12 Dec 2026", "slug": "ratewalk", "kind": "Superseded",
     "claim": "The July version: blended log-loss 1.056 on 319 Fed decisions, a 72.7% hit rate, and inflation-regime shrinkage that replicated in the US, UK and Germany.",
     "why": "It scored the month-end effective rate, so 23 US moves had no decision behind them; the UK and German inflation series broke at a 2014 re-basing; always predicting a hold scores 74.0%; and the shrinkage gain was not significant in the US.",
     "now": "On the policy rate itself, three months of memory cut log-loss against the plain chain in the US (0.793 to 0.704), the UK and the euro area, p < 0.001 in each. Inflation regimes help only in the euro area."},
    {"date": "22 Oct 2026", "slug": "volatility-managed-factors", "kind": "Numbers replaced",
     "claim": "Momentum alpha of 8.9% a year (t = 5.0), and volatility management lifting momentum's Sharpe from 0.51 to 0.89.",
     "why": "Computed on Kenneth French's daily momentum file, which re-forms the portfolio every day, instead of the standard monthly factor.",
     "now": "In real time and net of costs, momentum's Sharpe rises from 0.43 to 0.94 (Holm-adjusted p = 0.023), and no other factor improves."},
    {"date": "13 Oct 2026", "slug": "concentrated-sectors", "kind": "Retracted",
     "claim": "A 1-point rise in a sector's top-three share cuts its net shock transmission by 0.47 points (t = -3.6).",
     "why": "An artifact of row normalization in the connectedness table. It vanishes under max-row-sum normalization and under permutation inference.",
     "now": "Concentrated sectors co-move less: monthly R-squared falls 0.75 points per point of top-three share (permutation p = 0.04)."},
    {"date": "23 Sep 2026", "slug": "concentrated-sectors", "kind": "Retracted",
     "claim": "88 of 110 sector Granger links significant after false-discovery control.",
     "why": "Classical F-tests over-reject under GARCH errors, 21% to 31% of the time at a nominal 5% in simulation.",
     "now": "Heteroskedasticity-robust tests find none of the 110 links; the paper reports that as a finding."},
    {"date": "13 Jun 2026", "slug": "concentrated-sectors", "kind": "Retracted",
     "claim": "297 significant Granger pairs among S&P 500 sectors.",
     "why": "A multiple-testing artifact.",
     "now": "Superseded by the robust tests above."},
]

# ---------------------------------------------------------------- thesis (description only)
THESIS = {
    "title": "The U.S. Sovereign Debt Doom Loop: A Point-in-Time Framework for Identification, Market Pricing, and Policy Response",
    "meta": "MS thesis, New York University. Advisor: Prof. David Shimko. In progress, expected May 2027.",
    "question": "When do US debt dynamics turn self-reinforcing, and what does each way out cost?",
    "framing": (
        "Higher debt can push rates up, and higher rates push debt service and future debt up further. The thesis "
        "does not forecast a crisis. It measures, in real time, when the dynamics become explosive, how markets "
        "price that risk, and what each policy response costs, using only information that was available at each "
        "historical date."
    ),
    "pillars": [
        ("Identification",
         "Tests in real time when debt dynamics turn self-reinforcing. The marketable Treasury debt is rebuilt bond "
         "by bond from 11,000+ auctions since 1979, and 61 macro series are read point in time, "
         "so no historical judgment sees data that had not yet been released."),
        ("Market pricing",
         "Reads fiscal stress through the rates market: the Treasury volatility risk premium (implied versus "
         "realized) and a regime-switching stress state, each tested as a leading signal of the fiscal gap under "
         "multiple-testing control."),
        ("Policy response",
         "Simulates 30-year debt paths under two independently estimated macro engines, a vector autoregression "
         "and a regime-switching hidden Markov model, on common random numbers, pricing five policy responses "
         "against four shocks, down to sector employment and recovery times."),
    ],
    "rigor": [
        "Every assumption is either tested out of sample and corrected for multiple testing, or stated as a range from the literature.",
        "Design choices are challenged by an LLM agent over a purpose-built 147-paper retrieval corpus (hybrid vector and keyword search with an in-corpus citation graph).",
        "No-lookahead invariance tests guard the data layer; the engine carries 48 passing tests and stamps a configuration hash on every result.",
        "Paths that break hard feasibility are rejected and reported with their reasons, never clipped.",
    ],
    "scale": [
        ("11,000+", "Treasury auctions since 1979, rebuilt bond by bond"),
        ("39", "macro series with full revision histories"),
        ("2", "independently estimated macro engines"),
        ("5 x 4", "policy responses by shocks, on common random numbers"),
    ],
    "results_note": "Results will appear here once they pass the thesis quality gate: every claim is tested, stated conditionally, and reviewed by my advisor before it is published anywhere.",
}

# ---------------------------------------------------------------- projects (systems)
# Each project has its own page at /projects/<slug>; GitHub is linked only from that page.
PROJECTS = [
    {
        "slug": "chronofund",
        "name": "ChronoFund: Point-in-Time Fundamentals Engine",
        "short": "ChronoFund",
        "tag": "Point-in-time data engine",
        "card": "SEC EDGAR, XBRL and Bloomberg fundamentals dated to the second the SEC accepted each filing. Four independent layers enforce the cutoff, and any violation fails at parse time rather than months later inside an inflated backtest. Survivorship-free, 65 tests.",
        "lede": "A backtest is only as honest as its data. ChronoFund dates every fundamental to the second the SEC accepted the filing, so a strategy can never see a number before the market could.",
        "facts": [
            ("4 layers", "independent checks that enforce the as-of cutoff"),
            ("65 tests", "across cutoff logic, company-ID mapping, schema validation and parsers"),
            ("10 req/s", "rate-limited SEC ingestion with retries"),
            ("0 fills", "nothing forward-filled; delisted firms stay in the universe"),
        ],
        "points": [
            "Filings are gated on the SEC acceptance timestamp, not the filing date or the period end: a fiscal 2016 report filed in February 2017 is invisible on 31 December 2016.",
            "Four independent layers (filing index, filing selection, fact selection, Bloomberg column gating) each enforce the cutoff; a violation raises an error at parse time instead of silently inflating a backtest months later.",
            "Priority-ordered accounting-tag mapping for XBRL, typed Parquet tables for company master records, filings and statements, and Bloomberg PDF and XLSX parsers with period-end gating.",
            "Survivorship-free by design: delisted firms are kept and nothing is forward-filled.",
        ],
        "stack": "Python, SEC EDGAR, XBRL, Bloomberg exports, pandas, Parquet, pytest",
        "limits": ["It is a data layer, not a strategy. The Regime-Aware Factor Strategy is the first thing built on it."],
        "github": "https://github.com/tanishhky/chronofund-fundamental-engine",
        "extra_links": [],
        "related": ["regime-aware", "concentrated-sectors"],
    },
    {
        "slug": "regime-aware",
        "name": "Regime-Aware Fundamental Factor Strategy",
        "short": "Regime-Aware Factor Strategy",
        "tag": "Fundamental equity backtest",
        "card": "A walk-forward regime-switching fundamental strategy on ChronoFund data, 2008 to 2026, net of 2/15 fees. Fama-French five-factor attribution reports alpha decay rather than hiding it: 8.37% (t = 2.73) in 2008 to 2017, fading to an insignificant 2.42% over the full period.",
        "lede": "A walk-forward, regime-switching fundamental equity strategy on point-in-time data, 2008 to 2026, and an honest account of where its return came from.",
        "facts": [
            ("-39.7% vs -51.5%", "maximum drawdown vs SPY, 2008 to 2026, net of 2/15 fees with a high-water mark"),
            ("8.37%", "Fama-French five-factor alpha in 2008 to 2017 (t = 2.73), net of fees"),
            ("2.42%", "the same alpha over the full period, not significant (t = 0.91)"),
            ("0.85", "market beta; the edge over SPY is beta and a small-cap tilt, not residual alpha"),
        ],
        "points": [
            "Four-state hidden Markov regime sizing over a composite of four fundamentals: ROIC, free-cash-flow margin, leverage aversion and revenue growth.",
            "Point-in-time fundamentals from ChronoFund; delistings are penalized with a forced liquidation after 20 consecutive missing-price days, so dead firms cannot flatter the result.",
            "Fama-French five-factor attribution on daily excess returns, split by sub-period to show the alpha decaying.",
        ],
        "stack": "Python, hmmlearn, statsmodels, pandas, SEC EDGAR via ChronoFund",
        "limits": [
            "Sharpe is 0.61 vs 0.57 for SPY: the strategy survives crises through regime sizing, not stock selection.",
            "The first-half alpha does not persist; it is reported as decay, not as an edge.",
        ],
        "github": "https://github.com/tanishhky/Regime-Aware-Factor-Backtest",
        "extra_links": [],
        "related": ["chronofund", "volatility-managed-factors"],
    },
    {
        "slug": "pinsight",
        "name": "PinSight: 0DTE Options Engine and No-Lookahead Paper Trader",
        "short": "PinSight",
        "tag": "Options engine",
        "card": "Infers the risk-neutral density of SPY same-day options and runs a scheduled live paper-trading loop. Every decision is a pure function of an as-of timestamp, and a test proves past decisions cannot change when future data is appended.",
        "lede": "Infers the risk-neutral density of SPY same-day options and runs a scheduled live paper-trading loop, built as the reference implementation of a no-lookahead architecture.",
        "facts": [
            ("3 runs a day", "scheduled at 09:35, 12:30 and 16:10 ET, plus a continuous poll"),
            ("20 tests", "including a future-data injection test"),
            ("4 layers", "every read is stamped with the moment it became knowable"),
        ],
        "points": [
            "Risk-neutral densities from SPY option chains (Breeden-Litzenberger with SVI smoothing), model-free moments, and contract pricing against the density.",
            "Every decision is a pure function of state and an as-of timestamp; a test appends future snapshots and proves past decisions do not change.",
            "Market price and model probability are separate quantities throughout: Kelly sizing needs an explicit probability estimate and never falls back to the quoted price.",
            "A structured event log records every fit, signal and trade, and a read-only dashboard shows the live state.",
        ],
        "stack": "Python, yfinance option chains, pandas, Parquet, pytest, macOS launchd",
        "limits": ["No trading performance is claimed. The paper record was reset after model-error and stale-quote fixes, and it is not a track record."],
        "github": "https://github.com/tanishhky/PinSight",
        "extra_links": [],
        "related": ["voledge", "driftedge"],
    },
    {
        "slug": "driftedge",
        "name": "DriftEdge: Prediction-Market Engine",
        "short": "DriftEdge",
        "tag": "Prediction markets",
        "card": "Sizes Polymarket and Kalshi binary contracts with Kelly on an empirical-Bayes win probability whose prior is a zero-edge bet, so no evidence means no position. Deterministic replay audits every strategy change; 64 tests with CI.",
        "lede": "A research and paper-trading platform for Polymarket and Kalshi binary contracts, where the price is never mistaken for the probability.",
        "facts": [
            ("64 tests", "with continuous integration"),
            ("5 min / 30 s", "market and top-orderbook polling cadence"),
            ("Zero size", "for any bet with no evidence of edge"),
        ],
        "points": [
            "Kelly sizing on an empirical-Bayes win probability. The prior is the gambler's-ruin probability of hitting the target before the stop, under which Kelly's expected value is exactly zero; realized trades update it.",
            "Venue-outcome settlement clears positions stuck on resolved markets whose orderbooks no longer exist.",
            "Deterministic no-lookahead replay over recorded orderbooks audits every change. One audit cleared a suspected code regression and traced the losses to a daemon failure and an edgeless strategy, which was retired.",
        ],
        "stack": "Python, Polymarket and Kalshi APIs, pandas, Parquet, pytest, GitHub Actions",
        "limits": ["Paper trading only. No trading performance is claimed; the engineering and the audit discipline are the point."],
        "github": "https://github.com/tanishhky/DriftEdge",
        "extra_links": [],
        "related": ["pinsight", "ratewalk"],
    },
    {
        "slug": "india-state-debt",
        "name": "Growth Paid the Interest: Debt Dynamics of India's States",
        "short": "India's State Debt",
        "tag": "Public-finance study",
        "card": "Splits the debt of India's 28 states into deficits, interest, real growth and inflation, from 25 RBI spreadsheets. Growth beat the cost of debt in every state over FY2015-24, yet debt rose from 22.9% to 28.8% of GSDP. 11 tests, CI.",
        "lede": "Between March 2015 and March 2024 the debt of India's 28 states rose from 22.9% to 28.8% of their combined GSDP, although every one of them grew faster than its debt cost. This study shows where the rise came from, state by state and year by year.",
        "facts": [
            ("28 of 28", "states where nominal growth beat the effective interest rate, FY2015-16 to FY2023-24"),
            ("+11.4 pts", "of GSDP added to the debt ratio by primary deficits, against 7.7 points taken off by growth net of interest"),
            ("19 of 28", "states whose recent audited deficits need more growth headroom than the decade delivered"),
            ("\u20b91.60 lakh cr", "by which revised estimates overstated 2023-24 audited deficits; 76% was capital outlay that was never spent"),
        ],
        "figures": [
            ("isd-aggregate", "Debt of the 28 states as a share of combined GSDP (top), and what moved it each year (bottom): primary deficits and interest add to it, real growth and inflation erode it."),
            ("isd-states", "Cumulative contributions to each state's change in debt-to-GSDP, FY2015-16 to FY2023-24. Debt rose in 24 of 28 states."),
            ("isd-gap", "Growth minus interest needed to hold each state's debt ratio flat at its audited FY2021-24 primary deficit, against what FY2015-24 delivered."),
            ("isd-revisions", "Revisions to each state's fiscal deficit: budget to revised estimate in 2024-25, and revised estimate to audited accounts in 2023-24."),
        ],
        "points": [
            "Parses 25 spreadsheets from two RBI publications into one format that tags every number as budget, revised or audited, so the history holds audited accounts only.",
            "Splits each year's change in debt-to-GSDP exactly into primary deficit, interest, real growth, inflation and a stock-flow residual; a test checks that the terms sum to the change to machine precision.",
            "Computes the gap between growth and interest each state needs to hold its debt ratio flat at its audited FY2021-24 primary deficit, and checks the answer against the 2023-24 deficit alone and the 2025-26 budget.",
            "Matches each state's budget, revised and audited deficits across the two releases, and traces the off-budget residual in RBI's liability tables.",
            "Appends fabricated future years to the data and proves that no past result changes.",
        ],
        "stack": "Python, pandas, openpyxl, matplotlib, pytest, GitHub Actions; RBI State Finances 2025-26 and Handbook of Statistics on Indian States 2024-25",
        "limits": [
            "It is an accounting decomposition, not a causal model: it shows what moved each debt ratio, not why a state ran its deficits.",
            "Recent GSDP figures are provisional, and the stock-flow residual cannot separate cash build-up from off-budget debt or reclassification.",
        ],
        "github": "https://github.com/tanishhky/india-state-debt-dynamics",
        "extra_links": [],
        "related": ["ratewalk", "chronofund"],
    },
]
SYSTEMS = PROJECTS  # backwards-compatible name

# Short links: tanishkyadav.me/<alias> redirects to the project's page.
SHORT_LINKS = {
    "concentrated-sectors": "/research/concentrated-sectors",
    "sp500": "/research/concentrated-sectors",
    "ratewalk": "/research/ratewalk",
    "volatility-managed-factors": "/research/volatility-managed-factors",
    "vol-managed": "/research/volatility-managed-factors",
    "voledge": "/research/voledge",
    "regime-detection": "/research/regime-detection",
    "regime-adaptive": "/research/regime-detection",
    "chronofund": "/projects/chronofund",
    "regime-aware": "/projects/regime-aware",
    "pinsight": "/projects/pinsight",
    "driftedge": "/projects/driftedge",
    "india-state-debt": "/projects/india-state-debt",
    "india-debt": "/projects/india-state-debt",
    "state-debt": "/projects/india-state-debt",
}

# Short tracked forms for LinkedIn text, served as /li/<alias> (see build.py). Every short
# link plus the section pages. Links where LinkedIn hides the URL (Featured, Projects,
# Publications) use the full UTM form from utm() directly.
LINKEDIN_TEXT_LINKS = dict(SHORT_LINKS, thesis="/thesis", cv="/cv", research="/research", projects="/projects")


def utm(source, medium, campaign, content=None):
    """Query string GA4 reads as session source, medium, campaign and ad content."""
    q = f"utm_source={source}&utm_medium={medium}&utm_campaign={campaign}"
    return q + (f"&utm_content={content}" if content else "")

# ---------------------------------------------------------------- experience and education
EXPERIENCE = [
    {
        "org": "New York University",
        "place": "New York, NY",
        "span": "Jun 2026 to present",
        "roles": [
            ("Course Assistant, Valuation for Financial Engineering (Prof. David Shimko)", "Sep 2026 to present"),
            ("Contributor, Valuation Principles, Prof. Shimko's graduate valuation textbook (Wiley, in preparation)", "Jun 2026 to present"),
        ],
        "points": [
            "Picked by the professor to lead the course's four assistants across two sections; resolve modeling questions on mortgage-pool prepayment and default, level-payment amortization, and Treasury curve bootstrapping, and flag ambiguous project specifications for revision.",
            "Restructured the book's Monte Carlo and variance-reduction material, built its figures, companion Python notebooks, and five Excel models, reconciled the 164-page solutions manual, and proposed additions the author approved into the text; the chapters are the course's text.",
        ],
    },
    {
        "org": "IUDX (India Urban Data Exchange)",
        "place": "Bengaluru, India",
        "span": "Jun 2023 to Aug 2023",
        "roles": [("Summer Intern, Framework Development", "Jun 2023 to Aug 2023")],
        "points": [
            "Built a consent-capture tool for the Agricultural Data Exchange (ADeX) in a four-person team, used to build 38 government datasets: purpose-coded, expiring consent records with RSA/SHA-256 digital-signature support for regulated data sharing.",
        ],
    },
    {
        "org": "SRM University-AP",
        "place": "Amaravati, India",
        "span": "2022 to 2023",
        "roles": [("Student Council, PR Convener", "2022 to 2023")],
        "points": [
            "Primary student liaison to the administration; directed cross-functional teams running the university's cultural festivals.",
        ],
    },
]

EDUCATION = [
    {
        "school": "New York University",
        "place": "New York, NY",
        "degree": "Master of Science in Financial Engineering, Tandon School of Engineering",
        "dates": "Sep 2025 to May 2027",
        "notes": ["MS thesis in progress (see Thesis), advised by Prof. David Shimko"],
        "coursework": [
            "Econometrics and Time Series Analysis", "Derivative Securities", "Algorithmic Trading and High-Frequency Finance",
            "Credit Risk and Financial Risk Management", "Model Risk Management", "Valuation for Financial Engineering",
            "Corporate Valuation", "Quantitative Methods in Finance",
        ],
        "in_progress": [
            "Volatility Models", "Fixed Income Quantitative Trading", "Financial Risk Management",
            "Real-Time Risk Management", "Financial Economics", "Advanced Topics in Financial Technology",
        ],
    },
    {
        "school": "SRM University-AP",
        "place": "Amaravati, India",
        "degree": "Bachelor of Technology, Computer Science and Engineering (Artificial Intelligence and Machine Learning)",
        "dates": "2021 to 2025",
        "notes": ["100% merit scholarship"],
        "coursework": [
            "Linear Algebra", "Multivariable Calculus", "Differential Equations", "Probability and Statistics",
            "Design and Analysis of Algorithms", "Machine Learning", "Operating Systems", "Compiler Design",
        ],
        "in_progress": [],
    },
]

SKILLS = [
    ("Programming", "Python (pandas, NumPy, SciPy, statsmodels, scikit-learn, arch, hmmlearn), SQL, R, C++ (coursework); FastAPI, React, pytest, Git, LaTeX"),
    ("Econometrics", "VAR and TVP-VAR, Diebold-Yilmaz connectedness, Granger causality with FDR control, robust inference, panel fixed effects, Newey-West and Driscoll-Kraay errors, GARCH"),
    ("Probability and ML", "Markov chains, hidden Markov models, empirical Bayes and Dirichlet shrinkage, Kalman filtering, Monte Carlo and variance reduction, Gaussian mixtures"),
    ("Derivatives and risk", "Black-Scholes and Greeks, model-free risk-neutral moments, risk-neutral densities, variance risk premium, factor models, VaR and CVaR, stress testing"),
    ("Data", "SEC EDGAR and XBRL, FRED and ALFRED vintages, Treasury Fiscal Data, Kenneth French library, Bloomberg Terminal, WRDS"),
]

CERTS = [
    ("ARPM Quant Bootcamp (Advanced Risk and Portfolio Management)", "2026", "assets/certs/arpm-quant-bootcamp.png"),
    ("Akuna Capital Options 101", "2026", "assets/certs/akuna-options-101.png"),
    ("AI for Investments, NPTEL online certification", "Credited toward the B.Tech", "assets/certs/iit-ai-for-investments.png"),
    ("Bloomberg Market Concepts", "", "assets/certs/bloomberg-market-concepts.png"),
    ("Bloomberg Finance Fundamentals", "", "assets/certs/bloomberg-finance-fundamentals.png"),
    ("Financial Markets, Yale University (with honors)", "", "assets/certs/yale-financial-markets.png"),
    ("IBM Machine Learning Professional Certificate", "", "assets/certs/ibm-machine-learning-professional.png"),
]

# ---------------------------------------------------------------- writing
POSTS = [
    {
        "title": "RateWalk: Does a Fed-Rate Forecaster Actually Beat the Market?",
        "date": "July 2026", "venue": "LinkedIn", "minutes": 5,
        "url": "https://www.linkedin.com/feed/update/urn:li:activity:7481746164057464832/",
        "image": "assets/img/writing/ratewalk-post.png",
        "summary": "A Markov chain over Fed policy moves and CPI regimes, walk-forward validated on first-release inflation data.",
        "note": "Superseded by the December 2026 revision: the finding is three months of memory, not inflation regimes.",
    },
    {
        "title": "The Big Short didn't really explain derivatives. Let me try.",
        "date": "May 2026", "venue": "Medium", "minutes": 8,
        "url": "https://medium.com/@tanishhky/what-actually-are-financial-derivatives-f486fa3c8971",
        "image": "assets/img/writing/big-short-cover.png",
        "summary": "A plain-English primer on forwards, futures, options and swaps, with the everyday deals they come from.",
        "note": None,
    },
    {
        "title": "What Actually Drives Sector Returns? A Factor-Model Teardown",
        "date": "April 2026", "venue": "LinkedIn", "minutes": 6,
        "url": "https://www.linkedin.com/feed/update/urn:li:activity:7451289420227477504/",
        "image": "assets/img/writing/factor-teardown-post.png",
        "summary": "The 11 sector ETFs run through Fama-French three-factor, Carhart and five-factor models: technology's returns are 92-93% explained by factors, and a simple sector-momentum rule does not beat SPY risk-adjusted.",
        "note": None,
    },
    {
        "title": "Sector-Level Analysis and Clustering of S&P 500 Companies",
        "date": "April 2026", "venue": "LinkedIn", "minutes": 8,
        "url": "https://www.linkedin.com/posts/tanishkyadav_sector-level-analysis-and-clustering-of-s-ugcPost-7447846466427162624-z4sa",
        "image": "assets/img/writing/sp500-clustering-post.png",
        "summary": "The first version of the S&P 500 sector project: concentration measures, clustering, and lead-lag tests across 68 sub-sectors.",
        "note": "Correction: this post's Granger and clustering results did not survive later testing. The project was rebuilt as Too Big to Co-Move, which lists every retracted claim.",
    },
]
