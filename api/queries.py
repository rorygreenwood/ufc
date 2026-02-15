
Q_GET_FIGHTER_DETAILS_QUERY = """
-- It has to be two separate queries, depending on which column the fighter is in.
select 
    fighter_1_stats as fighter_stats, fight_id
from fights where lower(fighter_1) = :fighter_name
    union 
select
    fighter_2_stats, fight_id
from fights where lower(fighter_2) = :fighter_name
"""
