import gzip
import re
import requests

SRC_URL = "https://raw.githubusercontent.com/kuke31/xmlgz/main/e.xml.gz"
OUT_FILE = "e.xml.gz"

resp = requests.get(SRC_URL, timeout=60)
resp.raise_for_status()

xml_raw = gzip.decompress(resp.content).decode("utf-8")
# 匹配 channel id="CCTV1" → id="CCTV-1"
xml_raw = re.sub(r'(id="CCTV)(\d+)', r"\1-\2", xml_raw)

with gzip.open(OUT_FILE, "wb") as fp:
    fp.write(xml_raw.encode("utf-8"))

print("✅ EPG 处理完成")
