import requests
import logging

logger = logging.getLogger(__name__)

def request_page(url) -> requests.Response:
    page = requests.get(url)
    if page.status_code != 200:
        raise RuntimeError
    return page

rename_mapping = {
    'kd': 'knockdowns',
    'sig. str.': 'sig_str',
    'sig. str': 'sig_str',
    'sig. str. %': 'sig_str_pct',
    'total str.': 'total_str',
    'td': 'takedowns',
    'td %': 'takedowns_pct',
    'sub. att': 'sub_attempts',
    'rev.': 'reversals',
    'ctrl': 'control'
}

def rename_keys(input_dict) -> dict:
    """Rename dicts according to their """
    renamed_stats = {rename_mapping.get(key, key): value for key, value in input_dict.items()}
    return renamed_stats

def clean_stats(input_dict) -> dict:
    """Iterate over keys and clean the data"""
    output_dict = {}
    for key in input_dict.keys():
        match key:
            case ('sig_str' | 'total_str' | 'takedowns' | 'head' | 'body' |
                  'leg' | 'distance' | 'clinch' | 'ground'):
                attempted_key = str(key) + '_attempted'
                actual_key = str(key) + '_actual'
                split_str = input_dict[key].split(' of ')
                attempted_str = int(split_str[1])
                actual_str = int(split_str[0])
                output_dict[attempted_key] = attempted_str
                output_dict[actual_key] = actual_str
            case 'sig_str_pct' | 'takedowns_pct':
                if input_dict[key] == '---':
                    output_dict[key] = None
                else:
                    pct_value = float(input_dict[key].replace('%', ''))/100
                    output_dict[key] = pct_value
            case 'control':
                if input_dict[key] == '--':
                    output_dict[key] = None
            case _:
                output_dict[key] = input_dict[key]
    return output_dict




class ParseErrorFighter(Exception):
    pass

class ParseErrorFight(Exception):
    pass
