import json
import statistics

from db.dll_sqlite import db
from queries import Q_GET_FIGHTER_DETAILS_QUERY

round_list = ['1', '2', '3', '4', '5']
FighterStatsRound = dict
FighterStatsFight = list[dict]
FighterStatsMultiFight = list[dict]
FighterAnalytics = list[dict]

# Use this mapper as a template for final stats

def gather_fighter(fighter_name: str) -> FighterStatsMultiFight:
    """Collects all JSON records from fights table for a given fighter"""
    fighter_name = fighter_name.lower()
    params = {
        'fighter_name': fighter_name,
    }
    results = db.cursor().execute(Q_GET_FIGHTER_DETAILS_QUERY, params).fetchall()
    return results


def collect_fighters_avg_stats(fight_list: list,
                               r: int | None = None) -> dict:
    """Gather a full set of averages for a fighter across a pre-determined list of fights."""
    stat_dict = {}
    for fight in fight_list:
        stats, _ = fight
        stats_j = json.loads(stats)


        try:
            fight_totals = stats_j['totals_per_round'][str(r)] if r else stats_j['totals']
        except KeyError:
            continue

        for key, value in fight_totals.items():
            if stat_dict.get(key) is None:
                stat_dict[key] = []
            if value is not None:
                stat_dict[key].append(float(value))

    mean_dict = {}
    for k, v in stat_dict.items():
        mean_dict[k] = round(statistics.mean(v), 2)

    return mean_dict


def collect_windowed_stats(fight_list: list, first_fight_idx: int, last_fight_idx: int):
    assert first_fight_idx <= last_fight_idx

    fight_list_wndw = fight_list[first_fight_idx:last_fight_idx + 1]

# todo total stats load
#  for comprehensive stat loading, we need to be able to specify a range of fights

# todo comprehensive stats
#  after each fight, create a profile of the fighter after that fight and save that record

# todo window stats
#  create a way to see a fighters stats within a n-sized window (avg stats in a 5 fight window)


if __name__ == '__main__':
    fighter_name = 'Jim Miller'
    fighter_data = gather_fighter(fighter_name)
    results_total = collect_fighters_avg_stats(fighter_data)
    results_r1 = collect_fighters_avg_stats(fighter_data, r=1)
    results_r2 = collect_fighters_avg_stats(fighter_data, r=2)
    results_r3 = collect_fighters_avg_stats(fighter_data, r=3)
    results_r4 = collect_fighters_avg_stats(fighter_data, r=4)
    results_r5 = collect_fighters_avg_stats(fighter_data, r=5)
    print(results_total)
    print(results_r2)
