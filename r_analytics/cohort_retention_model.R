# R Statistical Cohort Retention & Win-Propensity Analysis
# Mirrors the Python scoring pipeline for RStudio / Posit environments

library(readr)
library(dplyr)

accounts <- read_csv("data/raw/sf_accounts.csv", show_col_types = FALSE)
opps <- read_csv("data/raw/sf_opportunities.csv", show_col_types = FALSE)

cohort_summary <- accounts %>%
  group_by(segment, region) %>%
  summarise(
    account_count = n(),
    avg_arr = mean(annual_revenue_usd),
    avg_nps = mean(nps_score),
    churn_rate_pct = round(mean(is_churned) * 100, 2),
    .groups = "drop"
  )

print(cohort_summary)

closed_opps <- opps %>%
  filter(is_closed == 1)

win_glm <- glm(
  is_won ~ amount_usd + discount_pct + exec_sponsor_engaged + meetings_held + sales_cycle_days,
  data = closed_opps,
  family = binomial()
)
summary(win_glm)
