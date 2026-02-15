import click

from parser.event_parser import gather_all_events, parse_event
from db.queries import select_fights, insert_fight_data
from db.connector import connect
from parser.fight_parser import parse_fight

from utils import send_ntfy_pass

CLICK_CONTEXT_SETTINGS = {
    'help_option_names': ['-h', '--help'],
    'auto_envvar_prefix': 'UFC_PARSER',
}


@click.group(context_settings=CLICK_CONTEXT_SETTINGS)
def cli():
    pass

@cli.command()
@click.option('--priority', prompt='Gather all or just new?', type=click.Choice(['all', 'new']), default='all')
def gather(priority):
    gather_all_events(priority=priority)
    send_ntfy_pass('UFC event collection has completed')

@cli.command()
def parse():
    db = connect()
    fight_list = select_fights(db=db)
    for event_dt, fight_url in fight_list:
        print('parsing fight:', fight_url, 'event_dt:', event_dt)
        output = parse_fight(fight_url=fight_url, event_dt=event_dt)
        insert_fight_data(fight_data=output, db=db)
    send_ntfy_pass('UFC fight collection has completed')

@cli.command()
def lookup():
    pass

if __name__ == '__main__':
    cli()
