
import base64
import json
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, unquote, quote

CHANNEL = "@vpnclientpro3"

SOURCES = [
    "https://raw.githubusercontent.com/zieng2/wl/refs/heads/main/vless_lite.txt",
    "https://raw.githubusercontent.com/mhcfpTopic/config/main/xray_final.txt",
]

OUTPUT = Path("subscribe.txt")
CONFIGS_OUTPUT = Path("configs.txt")
STATUS_OUTPUT = Path("update-status.json")

PROTOCOLS = (
    "vless|vmess|trojan|ss|hysteria2|hy2|tuic|anytls"
)

LINK_PATTERN = re.compile(
    r"(?i)(?:vless|vmess|trojan|ss|hysteria2|hy2|tuic|anytls)://[^\s\"'<>]+"
)

COUNTRIES = {
    "GERMANY": "🇩🇪", "DE": "🇩🇪",
    "FRANCE": "🇫🇷", "FR": "🇫🇷",
    "UNITED STATES": "🇺🇸", "USA": "🇺🇸", "US": "🇺🇸",
    "UNITED KINGDOM": "🇬🇧", "UK": "🇬🇧", "GB": "🇬🇧",
    "NETHERLANDS": "🇳🇱", "NL": "🇳🇱",
    "TURKEY": "🇹🇷", "TÜRKIYE": "🇹🇷", "TR": "🇹🇷",
    "FINLAND": "🇫🇮", "FI": "🇫🇮",
    "SWEDEN": "🇸🇪", "SE": "🇸🇪",
    "CANADA": "🇨🇦", "CA": "🇨🇦",
    "JAPAN": "🇯🇵", "JP": "🇯🇵",
    "SINGAPORE": "🇸🇬", "SG": "🇸🇬",
    "RUSSIA": "🇷🇺", "RU": "🇷🇺",
    "POLAND": "🇵🇱", "PL": "🇵🇱",
    "ITALY": "🇮🇹", "IT": "🇮🇹",
    "SPAIN": "🇪🇸", "ES": "🇪🇸",
    "BELGIUM": "🇧🇪", "BE": "🇧🇪",
    "SWITZERLAND": "🇨🇭", "CH": "🇨🇭",
    "AUSTRIA": "🇦🇹", "AT": "🇦🇹",
    "ROMANIA": "🇷🇴", "RO": "🇷🇴",
    "UKRAINE": "🇺🇦", "UA": "🇺🇦",
    "HONG KONG": "🇭🇰", "HK": "🇭🇰",
    "INDIA": "🇮🇳", "IN": "🇮🇳",
    "AUSTRALIA": "🇦🇺", "AU": "🇦🇺",
    "BRAZIL": "🇧🇷", "BR": "🇧🇷",
    "IRAN": "🇮🇷", "IR": "🇮🇷",
    "ARMENIA": "🇦🇲", "AM": "🇦🇲",
    "SERBIA": "🇷🇸", "RS": "🇷🇸",
    "MOLDOVA": "🇲🇩", "MD": "🇲🇩",
    "BAHRAIN": "🇧🇭", "BH": "🇧🇭",
    "UAE": "🇦🇪", "UNITED ARAB EMIRATES": "🇦🇪",
    "ESTONIA": "🇪🇪", "EE": "🇪🇪",
    "DENMARK": "🇩🇰", "DK": "🇩🇰",
    "AZERBAIJAN": "🇦🇿", "AZ": "🇦🇿",
    "KAZAKHSTAN": "🇰🇿", "KZ": "🇰🇿",
}


def decode_base64(value):
    value = re.sub(r"\s+", "", value)

    if not value:
        return ""

    value += "=" * (-len(value) % 4)

    try:
        return base64.urlsafe_b64decode(value).decode(
            "utf-8", "ignore"
        )
    except Exception:
        return ""


def fetch_source(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 VPNCLIENTPRO3"}
    )

    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read().decode("utf-8", "replace")


def extract_links(raw):
    texts = [raw]

    decoded = decode_base64(raw)

    if decoded and decoded != raw:
        texts.append(decoded)

    found = []

    for text in texts:
        found.extend(LINK_PATTERN.findall(text))

    result = []

    for link in found:
        link = link.rstrip(".,;)]}")

        if link:
            result.append(link)

    return result


def add_country_flag(name):
    name = unquote(name).strip()

    if not name:
        return "VPNCLIENTPRO3"

    if any(ord(char) > 127 for char in name):
        return name

    upper = name.upper()

    for country in sorted(COUNTRIES, key=len, reverse=True):
        if re.search(
            r"(?<![A-Z])" + re.escape(country) + r"(?![A-Z])",
            upper
        ):
            flag = COUNTRIES[country]

            if flag not in name:
                name = name + " " + flag

            break

    return name


def make_name(old_name):
    name = add_country_flag(old_name)

    suffix = " | " + CHANNEL

    if name.endswith(suffix) or name == CHANNEL:
        return name

    return name + suffix


def rename_link(link):
    link = link.strip()

    try:
        scheme = link.split("://", 1)[0].lower()

        if scheme not in PROTOCOLS.split("|"):
            return None

        if scheme == "vmess":
            payload = link.split("://", 1)[1]
            data = decode_base64(payload)

            obj = json.loads(data)

            old_name = str(obj.get("ps", ""))
            obj["ps"] = make_name(old_name)

            encoded = base64.urlsafe_b64encode(
                json.dumps(
                    obj,
                    ensure_ascii=False
                ).encode("utf-8")
            ).decode("ascii").rstrip("=")

            return "vmess://" + encoded

        parts = urlsplit(link)

        old_name = unquote(parts.fragment)
        new_name = make_name(old_name)

        return urlunsplit((
            parts.scheme,
            parts.netloc,
            parts.path,
            parts.query,
            quote(new_name, safe="")
        ))

    except Exception:
        return None


def main():
    unique = {}
    report = []

    for source in SOURCES:
        try:
            raw = fetch_source(source)
            links = extract_links(raw)

            renamed = 0

            for link in links:
                result = rename_link(link)

                if result:
                    unique[result] = True
                    renamed += 1

            report.append({
                "source": source,
                "found": len(links),
                "processed": renamed,
                "status": "success"
            })

            print("SOURCE:", source)
            print("FOUND:", len(links))
            print("PROCESSED:", renamed)

        except Exception as error:
            report.append({
                "source": source,
                "status": "error",
                "error": str(error)
            })

            print("SOURCE ERROR:", source, error)

    configs = list(unique.keys())

    if not configs:
        raise SystemExit(
            "ERROR: No configs found. Previous output preserved."
        )

    content = "\n".join(configs) + "\n"

    encoded = base64.b64encode(
        content.encode("utf-8")
    ).decode("ascii")

    CONFIGS_OUTPUT.write_text(
        content,
        encoding="utf-8"
    )

    OUTPUT.write_text(
        encoded + "\n",
        encoding="utf-8"
    )

    STATUS_OUTPUT.write_text(
        json.dumps({
            "total": len(configs),
            "channel": CHANNEL,
            "sources": report
        }, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("--------------------------------")
    print("VPNCLIENTPRO3 UPDATE SUCCESSFUL")
    print("TOTAL CONFIGS:", len(configs))
    print("RENAMED CHANNEL:", CHANNEL)
    print("OUTPUT:", OUTPUT)
    print("PLAIN TEXT:", CONFIGS_OUTPUT)


if __name__ == "__main__":
    main()
