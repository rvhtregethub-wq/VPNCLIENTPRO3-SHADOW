
import base64
import json
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, unquote, quote

SOURCE_URL = (
    "https://api.shadowsharing.com/f/"
    "57168a6d-0ac9-486d-970f-472c47271588/"
    "j9AXCSvyI9b1kbv9ccMbi2f8g_rh91sHpDGMcKa4WsY?locale=en"
)

CHANNEL = "@vpnclientpro3"
OUTPUT = Path("subscribe.txt")

COUNTRIES = {
    "UK": ("UK", "🇬🇧"),
    "GB": ("UK", "🇬🇧"),
    "UNITED KINGDOM": ("UK", "🇬🇧"),
    "ENGLAND": ("UK", "🇬🇧"),
    "US": ("US", "🇺🇸"),
    "USA": ("US", "🇺🇸"),
    "UNITED STATES": ("US", "🇺🇸"),
    "GERMANY": ("Germany", "🇩🇪"),
    "DE": ("Germany", "🇩🇪"),
    "FRANCE": ("France", "🇫🇷"),
    "FR": ("France", "🇫🇷"),
    "TURKEY": ("Turkey", "🇹🇷"),
    "TR": ("Turkey", "🇹🇷"),
    "NETHERLANDS": ("Netherlands", "🇳🇱"),
    "NL": ("Netherlands", "🇳🇱"),
    "FINLAND": ("Finland", "🇫🇮"),
    "FI": ("Finland", "🇫🇮"),
    "RUSSIA": ("Russia", "🇷🇺"),
    "RU": ("Russia", "🇷🇺"),
    "CANADA": ("Canada", "🇨🇦"),
    "CA": ("Canada", "🇨🇦"),
    "JAPAN": ("Japan", "🇯🇵"),
    "JP": ("Japan", "🇯🇵"),
    "SINGAPORE": ("Singapore", "🇸🇬"),
    "SG": ("Singapore", "🇸🇬"),
    "SWEDEN": ("Sweden", "🇸🇪"),
    "SE": ("Sweden", "🇸🇪"),
    "POLAND": ("Poland", "🇵🇱"),
    "PL": ("Poland", "🇵🇱"),
    "ROMANIA": ("Romania", "🇷🇴"),
    "RO": ("Romania", "🇷🇴"),
    "ITALY": ("Italy", "🇮🇹"),
    "IT": ("Italy", "🇮🇹"),
    "SPAIN": ("Spain", "🇪🇸"),
    "ES": ("Spain", "🇪🇸"),
    "BELGIUM": ("Belgium", "🇧🇪"),
    "BE": ("Belgium", "🇧🇪"),
    "SWITZERLAND": ("Switzerland", "🇨🇭"),
    "CH": ("Switzerland", "🇨🇭"),
    "AUSTRIA": ("Austria", "🇦🇹"),
    "AT": ("Austria", "🇦🇹"),
    "UKRAINE": ("Ukraine", "🇺🇦"),
    "UA": ("Ukraine", "🇺🇦"),
    "HONG KONG": ("Hong Kong", "🇭🇰"),
    "HK": ("Hong Kong", "🇭🇰"),
    "INDIA": ("India", "🇮🇳"),
    "IN": ("India", "🇮🇳"),
    "AUSTRALIA": ("Australia", "🇦🇺"),
    "AU": ("Australia", "🇦🇺"),
    "BRAZIL": ("Brazil", "🇧🇷"),
    "BR": ("Brazil", "🇧🇷"),
    "IRAN": ("Iran", "🇮🇷"),
    "IR": ("Iran", "🇮🇷"),
}

CITY_COUNTRIES = {
    "LONDON": "UK", "MANCHESTER": "UK",
    "FRANKFURT": "GERMANY", "BERLIN": "GERMANY",
    "PARIS": "FRANCE", "MARSEILLE": "FRANCE",
    "ISTANBUL": "TURKEY", "ANKARA": "TURKEY",
    "AMSTERDAM": "NETHERLANDS", "HELSINKI": "FINLAND",
    "MOSCOW": "RUSSIA", "TOKYO": "JAPAN",
    "SINGAPORE": "SINGAPORE", "STOCKHOLM": "SWEDEN",
    "WARSAW": "POLAND", "MILAN": "ITALY",
    "MADRID": "SPAIN", "TORONTO": "CANADA",
    "NEW YORK": "US", "LOS ANGELES": "US",
    "CHICAGO": "US", "MIAMI": "US",
}

def fetch_source():
    req = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Mozilla/5.0 VPNCLIENTPRO3"}
    )
    with urllib.request.urlopen(req, timeout=40) as response:
        return response.read().decode("utf-8", "replace")

def decode_base64(text):
    text = re.sub(r"\s+", "", text)
    text += "=" * (-len(text) % 4)
    try:
        return base64.urlsafe_b64decode(text).decode(
            "utf-8", "ignore"
        )
    except Exception:
        return ""

def get_payload(raw):
    if re.search(r"(vless|vmess|trojan|ss)://", raw, re.I):
        return raw

    decoded = decode_base64(raw.strip())
    if re.search(r"(vless|vmess|trojan|ss)://", decoded, re.I):
        return decoded

    # بعضی منابع، لینک‌ها را داخل پاسخ طولانی قرار می‌دهند.
    return raw + "\n" + decoded

def detect_country(name):
    upper = unquote(name).upper()

    # ابتدا نام کامل کشور و شهر را بررسی می‌کنیم.
    for city, country_key in CITY_COUNTRIES.items():
        if city in upper:
            return COUNTRIES[country_key]

    for key in sorted(COUNTRIES, key=len, reverse=True):
        if re.search(r"(?<![A-Z])" + re.escape(key) +
                     r"(?![A-Z])", upper):
            return COUNTRIES[key]

    return None

def make_name(old_name):
    old_name = unquote(old_name).strip()
    country = detect_country(old_name)

    if country:
        country_name, flag = country
        return f"{country_name} {flag} {CHANNEL}"

    if old_name:
        return f"{old_name} {CHANNEL}"

    return f"VPNCLIENTPRO3 {CHANNEL}"

def rename_link(link):
    link = link.strip().rstrip(".,;)")
    if not link:
        return None

    try:
        parts = urlsplit(link)
        scheme = parts.scheme.lower()

        if scheme == "vmess":
            data = decode_base64(parts.netloc or parts.path)
            obj = json.loads(data)
            old = str(obj.get("ps", ""))
            obj["ps"] = make_name(old)
            encoded = base64.urlsafe_b64encode(
                json.dumps(obj, ensure_ascii=False).encode()
            ).decode().rstrip("=")
            return "vmess://" + encoded

        if scheme not in ("vless", "trojan", "ss"):
            return None

        old = parts.fragment
        new_name = make_name(old)

        return urlunsplit((
            parts.scheme,
            parts.netloc,
            parts.path,
            parts.query,
            quote(new_name, safe=""),
        ))

    except Exception:
        return None

def main():
    raw = fetch_source()
    payload = get_payload(raw)

    links = re.findall(
        r"(?:vless|vmess|trojan|ss)://[^\s\"'<>]+",
        payload,
        flags=re.I
    )

    unique = {}
    for link in links:
        result = rename_link(link)
        if result:
            unique[result] = True

    configs = list(unique.keys())

    if not configs:
        raise SystemExit(
            "ERROR: No supported configs found. "
            "Old subscription was not changed."
        )

    # فرمت استاندارد اشتراک Base64 برای V2RayNG و Hiddify
    content = "\n".join(configs)
    encoded = base64.b64encode(content.encode("utf-8")).decode()

    OUTPUT.write_text(encoded + "\n", encoding="utf-8")
    print("VPNCLIENTPRO3 update successful")
    print("Configs:", len(configs))
    print("Output:", OUTPUT)

if __name__ == "__main__":
    main()
