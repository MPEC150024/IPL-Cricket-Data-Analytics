USE ipl_analysis;

-- 1. Total IPL Matches
SELECT COUNT(DISTINCT match_id) AS total_matches
FROM IPL_Data;

-- 2. Total Teams
SELECT COUNT(DISTINCT batting_team) AS total_teams
FROM IPL_Data;

-- 3. Top 10 Highest Scoring Teams
SELECT batting_team,
       SUM(runs_total) AS total_runs
FROM IPL_Data
GROUP BY batting_team
ORDER BY total_runs DESC
LIMIT 10;

-- 4. Top 10 Run Scorers
SELECT batter,
       SUM(runs_batter) AS total_runs
FROM IPL_Data
GROUP BY batter
ORDER BY total_runs DESC
LIMIT 10;

-- 5. Top 10 Wicket Taking Bowlers
SELECT bowler,
       SUM(bowler_wicket) AS total_wickets
FROM IPL_Data
GROUP BY bowler
ORDER BY total_wickets DESC
LIMIT 10;
-- 6. Season-wise Matches
SELECT season,
       COUNT(DISTINCT match_id) AS total_matches
FROM IPL_Data
GROUP BY season
ORDER BY season;

-- 7. Most Successful Teams
SELECT match_won_by,
       COUNT(DISTINCT match_id) AS total_wins
FROM IPL_Data
WHERE match_won_by IS NOT NULL
  AND match_won_by != ''
GROUP BY match_won_by
ORDER BY total_wins DESC
LIMIT 10;

-- 8. Toss Decision Analysis
SELECT toss_decision,
       COUNT(DISTINCT match_id) AS total_matches
FROM IPL_Data
GROUP BY toss_decision;

-- 9. Toss Winner vs Match Winner
SELECT
    COUNT(DISTINCT CASE
        WHEN toss_winner = match_won_by THEN match_id
    END) AS toss_and_match_wins,
    COUNT(DISTINCT match_id) AS total_matches
FROM IPL_Data;

-- 10. Venue-wise Matches
SELECT venue,
       COUNT(DISTINCT match_id) AS total_matches
FROM IPL_Data
GROUP BY venue
ORDER BY total_matches DESC
LIMIT 10;
-- 11. Highest Individual Scores
SELECT match_id,
       batter,
       SUM(runs_batter) AS individual_runs
FROM IPL_Data
GROUP BY match_id, innings, batter
ORDER BY individual_runs DESC
LIMIT 10;

-- 12. Most Player of the Match Awards
SELECT player_of_match,
       COUNT(DISTINCT match_id) AS total_awards
FROM IPL_Data
WHERE player_of_match IS NOT NULL
  AND player_of_match != ''
GROUP BY player_of_match
ORDER BY total_awards DESC
LIMIT 10;

-- 13. Toss Strategy and Match Wins
SELECT
    CASE
        WHEN toss_decision = 'bat' THEN 'Batting first'
        WHEN toss_decision = 'field' THEN 'Chasing'
    END AS strategy,
    COUNT(DISTINCT match_id) AS matches
FROM IPL_Data
WHERE toss_winner = match_won_by
GROUP BY strategy;

-- 14. Extras Analysis
SELECT extra_type,
       SUM(runs_extras) AS total_extras
FROM IPL_Data
WHERE extra_type IS NOT NULL
  AND extra_type != ''
GROUP BY extra_type
ORDER BY total_extras DESC;

-- 15. Total Runs by Season
SELECT season,
       SUM(runs_total) AS total_runs
FROM IPL_Data
GROUP BY season
