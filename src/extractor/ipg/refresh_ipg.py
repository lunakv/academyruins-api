from datetime import date

from src.db import SessionLocal
from src.extractor.download_doc import download_doc
from src.ipg.service import upload_ipg


def refresh_ipg(link: str, creation_day: date):
    _, file_name = download_doc(link, "ipg", creation_day)
    with SessionLocal() as session:
        with session.begin():
            upload_ipg(session, file_name, creation_day)
