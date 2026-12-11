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

if __name__ == "__main__":
    for item in EVAL_SET:
        print("\nQ:", item["question"])
        print(run_query(item["gold_sql"]).to_string(index=False))