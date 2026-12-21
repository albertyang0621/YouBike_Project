# Run from the project root: Rscript analysis/02_statistics.R
# Uses base R and stats only. No external R packages or machine learning needed.
run_analysis <- function() {
  dir.create("results", showWarnings = FALSE)
  daily <- read.csv("data/processed/daily_city.csv", fileEncoding = "UTF-8-BOM")
  station <- read.csv("data/processed/station_summary.csv", fileEncoding = "UTF-8-BOM")
  # pandas writes True/False. Parse explicitly across Python and R CSV conventions.
  station$matched_supply <- tolower(as.character(station$matched_supply)) %in% c("true", "1")
  stopifnot(nrow(daily) == 30L, !anyNA(daily$rent_count))
  office <- daily$rent_count[daily$is_holiday == 0]
  holiday <- daily$rent_count[daily$is_holiday == 1]
  group_summary <- data.frame(
    group = c("office", "holiday"), n_days = c(length(office), length(holiday)),
    mean = c(mean(office), mean(holiday)), median = c(median(office), median(holiday)),
    sd = c(sd(office), sd(holiday)), minimum = c(min(office), min(holiday)),
    maximum = c(max(office), max(holiday)))
  write.csv(group_summary, "results/group_summary.csv", row.names = FALSE)

  # Daily city totals are the units. Millions of rides are not independent samples.
  welch <- t.test(holiday, office, var.equal = FALSE, conf.level = 0.95)
  pooled_sd <- sqrt(((length(holiday)-1)*var(holiday) + (length(office)-1)*var(office)) /
                    (length(holiday)+length(office)-2))
  out <- data.frame(comparison = "holiday_minus_office", difference = mean(holiday)-mean(office),
    relative_difference = mean(holiday)/mean(office)-1,
    confidence_low = welch$conf.int[1], confidence_high = welch$conf.int[2],
    t = unname(welch$statistic), df = unname(welch$parameter), p_value = welch$p.value,
    cohens_d = (mean(holiday)-mean(office))/pooled_sd)
  write.csv(out, "results/welch_test.csv", row.names = FALSE)

  # Sensitivity to serial dependence: circular moving-block bootstrap of day-label/count pairs.
  # One month is short. Intervals are exploratory, not causal or future guarantees.
  set.seed(1150601)
  n <- nrow(daily); block <- 7L; reps <- 5000L
  delta <- numeric(reps)
  for (b in seq_len(reps)) {
    starts <- sample.int(n, ceiling(n/block), replace = TRUE)
    ii <- unlist(lapply(starts, function(s) ((s-1L + 0:(block-1L)) %% n)+1L))[seq_len(n)]
    boot <- daily[ii, ]
    delta[b] <- mean(boot$rent_count[boot$is_holiday == 1]) - mean(boot$rent_count[boot$is_holiday == 0])
  }
  ci <- quantile(delta, c(0.025, 0.975), na.rm = TRUE)
  write.csv(data.frame(block_days=block, repetitions=reps, seed=1150601,
    estimate=mean(holiday)-mean(office), confidence_low=ci[1], confidence_high=ci[2],
    valid_repetitions=sum(is.finite(delta))), "results/block_bootstrap.csv", row.names=FALSE)

  # Simple log-linear association adjusted for a linear date trend.
  # Newey-West covariance with Bartlett weights, lag 3, and finite-sample correction.
  fit <- lm(log1p(rent_count) ~ is_holiday + day_index, data = daily)
  X <- model.matrix(fit); u <- residuals(fit); k <- ncol(X)
  xu <- X * as.numeric(u)
  meat <- crossprod(xu)
  lag_max <- 3L
  for (lag in seq_len(lag_max)) {
    A <- crossprod(xu[(lag+1):n, , drop=FALSE], xu[1:(n-lag), , drop=FALSE])
    meat <- meat + (1-lag/(lag_max+1)) * (A+t(A))
  }
  bread <- solve(crossprod(X))
  cov_hac <- bread %*% meat %*% bread * n/(n-k)
  se <- sqrt(diag(cov_hac)); beta <- coef(fit); z <- beta/se
  write.csv(data.frame(term=names(beta), estimate=as.numeric(beta), se_hac=as.numeric(se),
    z=as.numeric(z), p_value=2*pnorm(-abs(z)),
    confidence_low=as.numeric(beta-1.96*se), confidence_high=as.numeric(beta+1.96*se),
    hac_lag=lag_max, n_days=n), "results/hac_model.csv", row.names=FALSE)
  write.csv(data.frame(date=daily$date, residual=u, fitted=fitted(fit)),
            "results/model_diagnostics.csv", row.names=FALSE)

  s <- subset(station, matched_supply & is.finite(rentals_per_capacity_day))
  high <- s$rentals_per_capacity_day[s$bike_category == "高"]
  medium <- s$rentals_per_capacity_day[s$bike_category == "中"]
  if (length(high) > 1 && length(medium) > 1) {
    w <- wilcox.test(high, medium, exact=FALSE, correct=TRUE)
    write.csv(data.frame(comparison="high_vs_medium_bike_availability",
      n_high=length(high), n_medium=length(medium),
      median_high=median(high), median_medium=median(medium),
      W=unname(w$statistic), p_value=w$p.value,
      rank_biserial=2*unname(w$statistic)/(length(high)*length(medium))-1),
      "results/station_test.csv", row.names=FALSE)
    if ("rentals_per_capacity_active_day" %in% names(s) && "active_days" %in% names(s)) {
      high_a <- s$rentals_per_capacity_active_day[s$bike_category == "高"]
      medium_a <- s$rentals_per_capacity_active_day[s$bike_category == "中"]
      w_a <- wilcox.test(high_a, medium_a, exact=FALSE, correct=TRUE)
      write.csv(data.frame(comparison="high_vs_medium_bike_availability_active_days",
        n_high=length(high_a), n_medium=length(medium_a),
        n_under_30_active_days=sum(s$active_days < 30),
        n_under_20_active_days=sum(s$active_days < 20),
        median_high=median(high_a), median_medium=median(medium_a),
        W=unname(w_a$statistic), p_value=w_a$p.value,
        rank_biserial=2*unname(w_a$statistic)/(length(high_a)*length(medium_a))-1),
        "results/station_test_active_days.csv", row.names=FALSE)
    }
  }
  # Compare two ways of identifying busy stations. Volume and capacity intensity differ.
  rho <- suppressWarnings(cor.test(s$rent_count, s$rentals_per_capacity_day, method="spearman", exact=FALSE))
  top_volume <- head(s$station_key[order(-s$rent_count, s$station_key)], 10)
  top_intensity <- head(s$station_key[order(-s$rentals_per_capacity_day, s$station_key)], 10)
  write.csv(data.frame(n_stations=nrow(s), spearman_rho=unname(rho$estimate),
    top10_overlap=length(intersect(top_volume,top_intensity)),
    top10_jaccard=length(intersect(top_volume,top_intensity))/length(union(top_volume,top_intensity))),
    "results/baseline_comparison.csv", row.names=FALSE)
  writeLines(capture.output(sessionInfo()), "results/sessionInfo.txt")
  if (!file.exists("renv.lock")) {
    writeLines(sprintf('{"R":{"Version":"%s","Repositories":[{"Name":"CRAN","URL":"https://cloud.r-project.org"}]},"Packages":{}}',
                       as.character(getRversion())), "renv.lock")
  }
  writeLines(capture.output(list(group_summary=group_summary, welch=welch,
    block_bootstrap_interval=ci, station_test=if(exists("w")) w else NULL,
    baseline_rho=rho$estimate)), "results/R_run.log")
}
run_analysis()
