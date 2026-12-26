"""Load the public data API key locally and fetch a page over HTTPS."""
import os
from http.client import HTTPException
from pathlib import Path
from urllib.parse import unquote, urlencode
from urllib.request import HTTPRedirectHandler, build_opener

from dotenv import dotenv_values


ENDPOINT = "https://apis.data.go.kr/B553748/CertImgListService/getCertImgListService"
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def get_service_key():
    name = "DATA_GO_KR_SERVICE_KEY"
    key = os.environ.get(name)
    if key is None:
        key = dotenv_values(ENV_FILE).get(name)
    if not key or not key.strip():
        raise RuntimeError("Set DATA_GO_KR_SERVICE_KEY in the project .env or environment.")
    # The portal supplies both a percent-encoded key and a raw key.
    return unquote(key.strip())


class _NoKeyRedirect(HTTPRedirectHandler):
    """Keep the query-string credential on the configured HTTPS endpoint."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_page(page_no, num_rows):
    query = urlencode({
        "ServiceKey": get_service_key(),
        "returnType": "xml",
        "pageNo": page_no,
        "numOfRows": num_rows,
    })
    opener = build_opener(_NoKeyRedirect())
    try:
        with opener.open(ENDPOINT + "?" + query, timeout=30) as response:
            return response.read()
    except (OSError, HTTPException, ValueError):
        # Transport errors may include the full URL, including the service key.
        pass
    raise RuntimeError("The public data request failed.")
