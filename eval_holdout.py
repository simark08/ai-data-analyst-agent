EVAL_SET = [
    {
        "question": "Which city has hosted the most matches?",
        "gold_sql": "SELECT city, COUNT(*) AS matches_hosted FROM matches WHERE city IS NOT NULL AND city <> '' GROUP BY city ORDER BY matches_hosted DESC LIMIT 1",
    },
    {
        "question": "How many matches ended in a super over?",
        "gold_sql": "SELECT COUNT(*) AS super_over_matches FROM matches WHERE super_over = 'Y'",
    },
    {
        "question": "How many matches were decided using the D/L method?",
        "gold_sql": "SELECT COUNT(*) AS dl_matches FROM matches WHERE method = 'D/L'",
    },
    {
        "question": "What is the average first-innings total across all matches?",
        "gold_sql": "SELECT ROUND(AVG(score), 2) AS avg_first_innings FROM (SELECT match_id, SUM(total_runs) AS score FROM deliveries WHERE inning = 1 GROUP BY match_id) t",
    },
    {
        "question": "Which bowler has taken the most wickets in the powerplay (first 6 overs)? Do not count run outs or retirements.",
        "gold_sql": "SELECT bowler, COUNT(*) AS wickets FROM deliveries WHERE is_wicket = 1 AND over_number BETWEEN 0 AND 5 AND dismissal_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field') GROUP BY bowler ORDER BY wickets DESC LIMIT 1",
    },
    {
        "question": "How many runs did Rohit Sharma score in the 2019 season?",
        "gold_sql": "SELECT SUM(d.batsman_runs) AS runs FROM deliveries d JOIN matches m ON d.match_id = m.id WHERE d.batter = 'RG Sharma' AND m.season = '2019'",
    },
]

if __name__ == "__main__":
    from db import run_query

    for item in EVAL_SET:
        print("\nQ:", item["question"])
        print(run_query(item["gold_sql"]).to_string(index=False))