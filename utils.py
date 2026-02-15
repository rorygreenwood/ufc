import requests

def send_ntfy_pass(message: str) -> None:
    url = 'https://ntfy.sh/rg410_ufc'
    requests.post(url, data=message.encode('utf-8'))