from typing import Literal

from mariadb import Connection

q_event_status_new = """insert into ufc_stats.event_status ("event_url", "status") values( %(event_url)s, 'pending')"""

q_event_status_updating = """update ufc_stats.event_status set status = 'processing' where event_url = %(event_url)s"""

q_event_status_fin = """update ufc_stats.event_status set status = 'finished' where event_url = %(event_url)s"""

eventStatus = Literal['pending', 'processing', 'finished', 'failed']

q_insert_event_fight = """
    insert into 
    ufc_stats.event_fights 
        ( 
         event_name, 
         event_url, 
         event_dt, 
         fight_url)
        
    values 
        (%(event_name)s, %(event_url)s, %(event_dt)s, %(fight_url)s)
    on duplicate key update 
        event_name = %(event_name)s, 
        event_dt = %(event_dt)s, 
        fight_url= %(fight_url)s
                       """

q_collect_all_fights = """select event_dt, fight_url from ufc_stats.event_fights"""


q_insert_fight_details = """insert into 
                                ufc_stats.fights 
                            (fight_url,
                             fighter_1, 
                             fighter_2, 
                             result, 
                             weightclass, 
                             fighter_1_stats, 
                             fighter_2_stats) 
                            values 
                                (%(fight_url)s, %(fighter_1)s, %(fighter_2)s, %(result)s, %(weightclass)s, %(fighter_1_stats)s, %(fighter_2_stats)s)
                                on duplicate key update 
                                   fighter_1 = %(fighter_1)s, 
                                   fighter_2 = %(fighter_2)s, 
                                   result = %(result)s, 
                                   weightclass = %(weightclass)s, 
                                   fighter_1_stats = %(fighter_1_stats)s, 
                                   fighter_2_stats = %(fighter_2_stats)s"""

q_is_event_in_db = """select 
                        * 
                    from ufc_stats.event_fights 
                    where fight_url = %(event_url)s"""

def insert_new_event(event_url, db: Connection):
    with db.cursor() as cur:
        cur.execute(q_event_status_new, {'event_url': event_url})


def update_event_status(event_url, status: eventStatus, db: Connection):
    with db.cursor() as cur:
        cur.execute(q_event_status_updating, {'event_url': event_url, 'status': status})


def insert_event_fight(fight_data: dict, db: Connection):
    db.cursor().execute(q_insert_event_fight, fight_data)
    db.commit()


def insert_fight_data(fight_data: dict, db: Connection):
    db.cursor().execute(q_insert_fight_details, fight_data)
    db.commit()


# TODO include params such as lookback period
def select_fights(db: Connection) -> list[tuple]:
    with db.cursor() as cur:
        cur.execute(q_collect_all_fights)
        fights = cur.fetchall()
        return fights


def is_event_in_db(db: Connection, event_url: str) -> bool:
    with db.cursor() as cur:
        cur.execute(q_is_event_in_db, {'event_url': event_url})
        result = cur.fetchall()
    return True if result else False
