import json

import bs4

from db.connector import connect
from parser.utils import request_page
from .utils import rename_keys, clean_stats

db = connect()

def parse_fight_totals(table_contents: bs4.Tag):
    table_data_totals_body = table_contents.select_one('tbody')
    table_data_totals_cells = table_data_totals_body.select('td')[1:]

    totals_headers = [header.text.strip() for header in table_contents.select('th')][1:]

    fighter_1_data = {}
    fighter_2_data = {}
    for i, col in enumerate(table_data_totals_cells):
        # The text for each stat is within a <p> tag
        p_tags = col.find_all('p')
        fighter_1_data[totals_headers[i].lower()] = p_tags[0].text.strip()
        fighter_2_data[totals_headers[i].lower()] = p_tags[1].text.strip()
    fighter_1_data = rename_keys(fighter_1_data)
    fighter_2_data = rename_keys(fighter_2_data)

    fighter_1_data = clean_stats(fighter_1_data)
    fighter_2_data = clean_stats(fighter_2_data)
    return fighter_1_data, fighter_2_data


def parse_totals_by_round(table_contents: bs4.Tag):
    rounds = table_contents.select('tr')
    totals_headers = [header.text.strip() for header in table_contents.select('th')][1:]
    round_num = 0

    fighter_1_round_data = {}
    fighter_2_round_data = {}
    for round_data in rounds[1:]:
        # Some empty tr values here, can be omitted with this
        if not round_data:
            continue

        round_num += 1
        fighter_1_rounds_data = {}
        fighter_2_rounds_data = {}
        for i, td in enumerate(round_data.select('td')[1:]):
            p_tags = td.select('p')
            fighter_1_rounds_data[totals_headers[i].lower()] = p_tags[0].text.strip()
            fighter_2_rounds_data[totals_headers[i].lower()] = p_tags[1].text.strip()
        fighter_1_rounds_data = rename_keys(fighter_1_rounds_data)
        fighter_2_rounds_data = rename_keys(fighter_2_rounds_data)

        fighter_1_rounds_data = clean_stats(fighter_1_rounds_data)
        fighter_2_rounds_data = clean_stats(fighter_2_rounds_data)

        fighter_1_round_data[round_num] = fighter_1_rounds_data
        fighter_2_round_data[round_num] = fighter_2_rounds_data
    return fighter_1_round_data, fighter_2_round_data


def parse_sig_strikes_total(table_contents: bs4.Tag):
    # SIG. STRIKES TOTAL
    sig_strikes_headers = [header.text.strip() for header in table_contents.select('th')][1:]
    strikes_totals_cells = table_contents.select('td')[1:]

    fighter_1_strike_data = {}
    fighter_2_strike_data = {}
    for i, col in enumerate(strikes_totals_cells):
        # The text for each stat is within a <p> tag
        p_tags = col.find_all('p')
        fighter_1_strike_data[sig_strikes_headers[i].lower()] = p_tags[0].text.strip()
        fighter_2_strike_data[sig_strikes_headers[i].lower()] = p_tags[1].text.strip()
    fighter_1_strike_data = rename_keys(fighter_1_strike_data)
    fighter_2_strike_data = rename_keys(fighter_2_strike_data)

    fighter_1_strike_data = clean_stats(fighter_1_strike_data)
    fighter_2_strike_data = clean_stats(fighter_2_strike_data)
    return fighter_1_strike_data, fighter_2_strike_data


def parse_sig_strikes_by_round(table_contents: bs4.Tag):
    sig_strikes_rounds = table_contents.select('tr')
    sig_strikes_headers = [header.text.strip() for header in table_contents.select('th')][1:]
    strikes_round_num = 0

    fighter_1_sig_strikes_data = {}
    fighter_2_sig_strikes_data = {}

    for round_data in sig_strikes_rounds[1:]:
        if round_data is None:
            continue

        strikes_round_num += 1
        fighter_1_round_data = {}
        fighter_2_round_data = {}
        for i, td in enumerate(round_data.select('td')[1:]):
            p_tags = td.select('p')
            fighter_1_round_data[sig_strikes_headers[i].lower()] = p_tags[0].text.strip()
            fighter_2_round_data[sig_strikes_headers[i].lower()] = p_tags[1].text.strip()

        fighter_2_round_data = rename_keys(fighter_1_round_data)
        fighter_2_round_data = rename_keys(fighter_2_round_data)

        fighter_1_round_data = clean_stats(fighter_1_round_data)
        fighter_2_round_data = clean_stats(fighter_2_round_data)

        fighter_1_sig_strikes_data[strikes_round_num] = fighter_1_round_data
        fighter_2_sig_strikes_data[strikes_round_num] = fighter_2_round_data
    return fighter_1_sig_strikes_data, fighter_2_sig_strikes_data


def parse_fight(event_dt, fight_url) -> dict:
    res = request_page(url=fight_url)
    if res.status_code != 200:
        quit()
    soup = bs4.BeautifulSoup(res.text, 'html.parser')

    # Collect fighter names
    fighters_div = soup.css.select('div.b-fight-details__person')
    result = None  # Result is the name of the fighter that won, or left as null if draw/NC.
    fighters = []
    for fighter in fighters_div:
        fighter_name = fighter.select_one('h3').text.strip()
        is_winner = fighter.select_one('i').text.strip()
        if is_winner == 'W':
            result = fighter_name
        fighters.append(fighter_name)

    # Details on Round, Time, Referee and details
    fight_content = soup.css.select_one('div.b-fight-details__fight')

    # Weight Class
    weight_class = fight_content.select_one('i.b-fight-details__fight-title').text.strip() if fight_content else None

    # Details
    fight_details_div = fight_content.select_one('div.b-fight-details__content') if fight_content else None
    fight_details = fight_details_div.select('i.b-fight-details__label') if fight_details_div else None
    details_dict = {}
    for detail in fight_details:
        detail_txt = detail.text.strip()
        detail_txt_key = detail_txt.replace(':', '') if detail_txt else None
        detail_content = None
        match detail_txt:

            case 'Method:':
                parent = detail.parent
                detail_content = parent.select_one('i[style="font-style: normal"]').get_text(strip=True)

            case 'Round:' | 'Time:'| 'Time format:':
                detail_content = detail.next_sibling.text.strip()

            case 'Referee:':
                parent = detail.parent
                span = parent.select_one('span')
                detail_content = span.text.strip()

            case 'Details:':
                parent = detail.parent.parent
                detail.decompose()
                detail_content = parent.get_text(strip=True)

            case _:
                continue

        details_dict[detail_txt_key] = detail_content if detail_content else ''

    # Use JSON for round details and stats
    # This selects all the tables on the page.
    table_data = soup.select('table')

    if not table_data or len(table_data) == 0:
        output_dict = {
            'event_dt': event_dt,
            'fighter_1': fighters[0],
            'fighter_2': fighters[1],
            'fight_url': fight_url,
            'result': result,
            'weightclass': weight_class,
            'fighter_1_stats': None,
            'fighter_2_stats': None,
        }
        return output_dict

    # TOTALS
    table_data_totals = table_data[0]
    totals_data = parse_fight_totals(table_data_totals)

    # TOTALS PER ROUND
    totals_per_round = table_data[1]
    totals_data_by_round = parse_totals_by_round(totals_per_round)

    # SIG. STRIKES TOTAL
    sig_strikes_total_table = table_data[2]
    sig_strikes_total_data = parse_sig_strikes_total(sig_strikes_total_table)

    # SIG. STRIKES PER ROUND
    sig_strikes_by_round_table = table_data[3]
    sig_strikes_by_round_data = parse_sig_strikes_by_round(sig_strikes_by_round_table)


    fighter_1_data = {
        'name': fighters[0],
        'totals': totals_data[0],
        'totals_per_round': totals_data_by_round[0],
        'sig_strikes_total': sig_strikes_total_data[0],
        'sig_strikes_by_round': sig_strikes_by_round_data[0],}

    fighter_2_data = {
        'name': fighters[1],
        'totals': totals_data[1],
        'totals_per_round': totals_data_by_round[1],
        'sig_strikes_total': sig_strikes_total_data[1],
        'sig_strikes_by_round': sig_strikes_by_round_data[1]
    }

    # Add names here
    fighter_1_data['name'] = fighters[0]
    fighter_2_data['name'] = fighters[1]

    output_dict = {
        'event_dt': event_dt,
        'fighter_1': fighters[0],
        'fighter_2': fighters[1],
        'fight_url': fight_url,
        'result': result,
        'weightclass': weight_class,
        'fighter_1_stats': json.dumps(fighter_1_data),
        'fighter_2_stats': json.dumps(fighter_2_data),
    }
    return output_dict
