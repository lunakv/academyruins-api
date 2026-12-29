import requests

from src.utils.notifier import notify_scrape_error


def is_downloadable(link: str) -> bool:
    """Check the actual download URL without reading the entire document."""
    try:
        with requests.get(link, stream=True, timeout=10) as response:
            if response.status_code == requests.codes.ok:
                return True
            reason = f"HTTP {response.status_code}"
    except requests.RequestException as exc:
        reason = str(exc) or type(exc).__name__

    notify_scrape_error(f"Couldn't download {link} ({reason})")
    return False
