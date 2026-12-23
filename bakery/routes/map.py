# карта пекарни
import urllib.parse
import urllib.request

from fastapi import HTTPException
from fastapi.responses import Response

from core import SETTINGS, app

LON = "56.050715"
LAT = "54.763763"

# сюда сохраняем готовую картинку
cache = {}


# скачивает картинку карты с яндекса, если не получилось то None
def download_map(key):
    params = {"ll": LON + "," + LAT, "z": "16", "size": "650,300",
              "pt": LON + "," + LAT + ",pm2rdm", "lang": "ru_RU", "apikey": key}
    url = "https://static-maps.yandex.ru/v1?" + urllib.parse.urlencode(params)
    try:
        answer = urllib.request.urlopen(url, timeout=5)
        image = answer.read()
        answer.close()
    except Exception:
        return None
    return image


# отдает картинку карты для главной страницы
@app.get("/map")
def map_image():
    key = SETTINGS.get("YANDEX_MAPS_API_KEY", "")
    if key == "":
        raise HTTPException(status_code=404)
    if "image" not in cache:
        image = download_map(key)
        if image is None:
            raise HTTPException(status_code=404)
        cache["image"] = image
    return Response(content=cache["image"], media_type="image/png")
