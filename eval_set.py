from db import run_query

EVAL_SET = [
    {
        "question": "Which team has won the most matches?",
        "gold_sql": "SELECT winner, COUNT(*) AS wins FROM matches WHERE winner IS NOT NULL AND winner <> '' GROUP BY winner ORDER BY wins DESC LIMIT 1",
    },
    {
        "question": "Which are the top 5 teams by number of matches won?",
        "gold_sql": "SELECT winner, COUNT(*) AS wins FROM matches WHERE winner IS NOT NULL AND winner <> '' GROUP BY winner ORDER BY wins DESC LIMIT 5",
    },
    {
        "question": "Who has scored the most runs in total?",
        "gold_sql": "SELECT batter, SUM(batsman_runs) AS total_runs FROM deliveries GROUP BY batter ORDER BY total_runs DESC LIMIT 1",
    },
    {
        "question": "Which venue has hosted the most matches?",
        "gold_sql": "SELECT venue, COUNT(*) AS matches_hosted FROM matches GROUP BY venue ORDER BY matches_hosted DESC LIMIT 1",
    },
    {
        "question": "Who has hit the most sixes?",
        "gold_sql": "SELECT batter, COUNT(*) AS sixes FROM deliveries WHERE batsman_runs = 6 GROUP BY batter ORDER BY sixes DESC LIMIT 1",
    },
    {
        "question": "Who has won the most player of the match awards?",
        "gold_sql": "SELECT player_of_match, COUNT(*) AS awards FROM matches WHERE player_of_match IS NOT NULL AND player_of_match <> '' GROUP BY player_of_match ORDER BY awards DESC LIMIT 1",
    },
    {
        "question": "How many matches were played in each season?",
        "gold_sql": "SELECT season, COUNT(*) AS matches_played FROM matches GROUP BY season ORDER BY season",
    },
    {
        "question": "In how many matches did the toss winner also win the match?",
        "gold_sql": "SELECT COUNT(*) AS matches_won FROM matches WHERE toss_winner = winner",
    },
    {
        "question": "Which toss decision (bat or field) is chosen most often?",
        "gold_sql": "SELECT toss_decision, COUNT(*) AS times_chosen FROM matches GROUP BY toss_decision ORDER BY times_chosen DESC LIMIT 1",
    },
    {
        "question": "How many runs has V Kohli scored at Eden Gardens?",
        "gold_sql": "SELECT SUM(d.batsman_runs) AS runs FROM deliveries d JOIN matches m ON d.match_id = m.id WHERE d.batter = 'V Kohli' AND m.venue = 'Eden Gardens'",
    },
]

EVAL_SET += [
    {
        "question": "What is Mumbai Indians' win percentage across all their matches?",
        "gold_sql": "SELECT ROUND(100 * SUM(winner = 'Mumbai Indians') / COUNT(*), 2) AS win_pct FROM matches WHERE team1 = 'Mumbai Indians' OR team2 = 'Mumbai Indians'",
    },
    {
        "question": "How many times has Chennai Super Kings won the toss and chosen to field?",
        "gold_sql": "SELECT COUNT(*) AS times FROM matches WHERE toss_winner = 'Chennai Super Kings' AND toss_decision = 'field'",
    },
    {
        "question": "Which batter has scored the most runs against Chennai Super Kings?",
        "gold_sql": "SELECT batter, SUM(batsman_runs) AS runs FROM deliveries WHERE bowling_team = 'Chennai Super Kings' GROUP BY batter ORDER BY runs DESC LIMIT 1",
    },
    {
        "question": "What is V Kohli's career strike rate? Exclude wides from balls faced.",
        "gold_sql": "SELECT ROUND(100 * SUM(batsman_runs) / COUNT(*), 2) AS strike_rate FROM deliveries WHERE batter = 'V Kohli' AND (extras_type IS NULL OR extras_type <> 'wides')",
    },
    {
        "question": "Who has scored the most runs in the powerplay (the first 6 overs of an innings)?",
        "gold_sql": "SELECT batter, SUM(batsman_runs) AS runs FROM deliveries WHERE over_number BETWEEN 0 AND 5 GROUP BY batter ORDER BY runs DESC LIMIT 1",
    },
    {
        "question": "What is the highest team total in a single innings, and which team scored it?",
        "gold_sql": "SELECT batting_team, score FROM (SELECT match_id, inning, batting_team, SUM(total_runs) AS score FROM deliveries GROUP BY match_id, inning, batting_team) t ORDER BY score DESC LIMIT 1",
    },
    {
        "question": "Which bowler has bowled the most dot balls?",
        "gold_sql": "SELECT bowler, COUNT(*) AS dots FROM deliveries WHERE total_runs = 0 GROUP BY bowler ORDER BY dots DESC LIMIT 1",
    },
    {
        "question": "How many times has MS Dhoni won the player of the match award?",
        "gold_sql": "SELECT COUNT(*) AS awards FROM matches WHERE player_of_match = 'MS Dhoni'",
    },
]

EVAL_SET += [
    {
        "question": "Which bowler has taken the most wickets? Do not count run outs or retirements.",
        "gold_sql": "SELECT bowler, COUNT(*) AS wickets FROM deliveries WHERE is_wicket = 1 AND dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field') GROUP BY bowler ORDER BY wickets DESC LIMIT 1",
    },
    {
        "question": "What is the highest individual score by a batter in a single match?",
        "gold_sql": "SELECT batter, SUM(batsman_runs) AS runs FROM deliveries GROUP BY match_id, batter ORDER BY runs DESC LIMIT 1",
    },
    {
        "question": "How many matches were played in the 2020 season?",
        "gold_sql": "SELECT COUNT(*) AS matches_played FROM matches WHERE season LIKE '2020%'",
    },
    {
        "question": "Which batter has the highest strike rate among those who faced at least 1000 balls? Exclude wides from balls faced.",
        "gold_sql": "SELECT batter, ROUND(100 * SUM(batsman_runs) / COUNT(*), 2) AS strike_rate FROM deliveries WHERE extras_type IS NULL OR extras_type <> 'wides' GROUP BY batter HAVING COUNT(*) >= 1000 ORDER BY strike_rate DESC LIMIT 1",
    },
    {
        "question": "How many matches has Mumbai Indians won by more than 50 runs?",
        "gold_sql": "SELECT COUNT(*) AS wins FROM matches WHERE winner = 'Mumbai Indians' AND result = 'runs' AND result_margin > 50",
    },
]

EVAL_SET += [
    {
        "question": "How many matches were played in the 2010 season?",
        "gold_sql": "SELECT COUNT(*) AS matches_played FROM matches WHERE season = '2009/10'",
    },
    {
        "question": "How many matches were played in the 2008 season?",
        "gold_sql": "SELECT COUNT(*) AS matches_played FROM matches WHERE season = '2007/08'",
    },
]

if __name__ == "__main__":
    for item in EVAL_SET:
        print("\nQ:", item["question"])
        print(run_query(item["gold_sql"]).to_string(index=False))