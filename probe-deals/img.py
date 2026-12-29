"""Temporary: fetch Drip deal product photos (store's own images), pad to 800x800 white."""
import io, os, urllib.request
from PIL import Image
J = {
 "q-timex-1978-day-date-37-5mm": "https://cdn.shopify.com/s/files/1/0573/1198/5747/files/TW2W44700_81bdd658-a425-4d49-840b-bb2dec2151d6.png",
 "timex-mk1-chronograph-40mm-steel": "https://cdn.shopify.com/s/files/1/0573/1198/5747/files/TW2Y71000.png",
 "fanttik-e1-nex-workstation-screwdriver-kit": "https://cdn.shopify.com/s/files/1/0464/8681/4876/files/2_d7ec9f94-7e22-4829-96fb-dcf85043e5f9.jpg",
}
os.makedirs("probe-deals/img", exist_ok=True)
for k, u in J.items():
    req = urllib.request.Request(u + "?width=1200", headers={"User-Agent": "Mozilla/5.0 (compatible; img-fetch/1.0)"})
    im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read()))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[-1]); im = bg
    im = im.convert("RGB"); im.thumbnail((800, 800))
    c = Image.new("RGB", (800, 800), "white"); c.paste(im, ((800 - im.width) // 2, (800 - im.height) // 2))
    c.save(f"probe-deals/img/{k}.jpg", quality=88); print(k, im.size)
