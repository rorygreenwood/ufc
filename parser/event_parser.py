import time
from datetime import datetime

from typing import Literal

import bs4
import functools

from db.connector import connect
from db.queries import insert_event_fight, is_event_in_db, update_event_status
from .utils import request_page, logger

db = connect()

sortOrder = Literal['oldest', 'newest']
priorityTypes = Literal['all', 'new']

def event_handler(func):

    @functools.wraps(func)
    def wrapper(**kwargs):
        event_url = kwargs.get('event_url')
        print('kwargs: ', kwargs)
        result = None
        if not event_url:
            raise Exception('Event url not found')
        update_event_status(event_url=event_url, db=db, status='processing')

        try:
            result = func(**kwargs)
            update_event_status(event_url=event_url, db=db, status='finished')

        except Exception as e:
            print('failed')
            logger.error(e)
            update_event_status(event_url=event_url, db=db, status='failed')

        return result
    return wrapper


@event_handler
def parse_event(event_url: str, event_dt: datetime, event_name: str) -> list:
    """Parse an event from home page"""
    page = request_page(event_url)
    if not page:
        raise Exception('Page not found')
    soup = bs4.BeautifulSoup(page.content, 'html.parser')
    table = soup.select_one('table')
    table_body = table.select_one('tbody')
    rows = table_body.select('tr')
    output = []
    for i, row in enumerate(rows[1:]):

        fight_url = row.attrs.get('data-link')
        output_dict = {'event_url': event_url,
                       'event_dt': event_dt,
                       'event_name': event_name,
                       'fight_id': i,
                       'fight_url': fight_url}
        output.append(output_dict)

    return output


def gather_all_events(priority: priorityTypes = 'all'):
    """Parse all events found on home page"""
    main_page_url = 'http://ufcstats.com/statistics/events/completed?page=all'
    page = request_page(main_page_url)
    soup = bs4.BeautifulSoup(page.content, 'html.parser')
    table = soup.select_one('table')
    table_body = table.select_one('tbody')
    rows = table_body.select('tr', class_='b-statistics__table-row')

    # Remove the top row (Usually an upcoming event), and then reverse the list to get earliest fights first.
    if priority == 'all':
        ordered_rows = rows[1:][::-1]
    elif priority == 'new':
        ordered_rows = rows[1:]
    else:
        raise Exception(f'Priority {priority} not supported')

    for _, row in enumerate(ordered_rows):
        anchor = row.find('a')
        event_url = anchor['href']
        event_name = anchor.text.strip()
        event_date = row.select_one('span').text.strip()
        event_dt = datetime.strptime(event_date, '%B %d, %Y')
        logger.info(f'Parsing {event_name}: {event_url}')
        if is_event_in_db(db=db, event_url=event_url) and priority == 'new':
            logger.error(f'Event {event_url} not found, reached updated')
            break
        fight_list = parse_event(event_url=event_url, event_dt=event_dt, event_name=event_name)
        for fight in fight_list:
            logger.info(f'inserting fight: {fight.get('fight_url')}')
            insert_event_fight(fight_data=fight, db=db)
        time.sleep(0.5)
