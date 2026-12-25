
import base64
import json
import re
import urllib.request
import urllib.parse
from pathlib import Path

# ==========================================
# VPNCLIENTPRO3 MULTI SOURCE SUBSCRIPTION
# ==========================================

CHANNEL = "@vpnclientpro3"
TIMEOUT = 30

SOURCES = [
    "https://raw.githubusercontent.com/0xRadikal/Free-v2ray-Configs/main/all/configs.txt",

    "https://raw.githubusercontent.com/MatinGhanbari/v2ray-configs/main/subscriptions/v2ray/all_sub.txt",

    "https://raw.githubusercontent.com/mrdevmohamed/v2ray-configs/main/Splitted-By-Protocol/vless.txt",

    "https://raw.githubusercontent.com/mrdevmohamed/v2ray-configs/main/Splitted-By-Protocol/vmess.txt",

    "https://raw.githubusercontent.com/mrdevmohamed/v2ray-configs/main/Splitted-By-Protocol/trojan.txt",

    "https://raw.githubusercontent.com/mrdevmohamed/v2ray-configs/main/Splitted-By-Protocol/ss.txt",

    "https://raw.githubusercontent.com/mrdevmohamed/v2ray-configs/main/Splitted-By-Protocol/hy2.txt",

    "https://raw.githubusercontent.com/mrdevmohamed/v2ray-configs/main/Splitted-By-Protocol/tuic.txt",
]

OUTPUT = Path(".")

PROTOCOL_PATTERN = re.compile(
    r"(?:vless|vmess|trojan|ss|hysteria2|hy2|tuic|anytls)://[^\s\"'<>]+",
    re.IGNORECASE
)


# ==========================================
# DOWNLOAD SOURCE
# ==========================================

def download(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 VPNCLIENTPRO3"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=TIMEOUT
    ) as response:

        return response.read().decode(
            "utf-8",
            errors="ignore"
        )


# ==========================================
# BASE64 DETECTION
# ==========================================

def decode_if_base64(content):
    cleaned = re.sub(r"\s+", "", content)

    if not cleaned or "://" in cleaned:
        return content

    try:
        padded = cleaned + "=" * (-len(cleaned) % 4)

        decoded = base64.b64decode(
            padded,
            validate=True
        ).decode(
            "utf-8",
            errors="ignore"
        )

        if "://" in decoded:
            return decoded

    except Exception:
        pass

    return content


# ==========================================
# VMESS NAME PRESERVATION
# ==========================================

def process_vmess(link):
    try:
        encoded = link[8:]

        padded = encoded + "=" * (-len(encoded) % 4)

        data = json.loads(
            base64.b64decode(padded)
        )

        old_name = str(
            data.get("ps", "")
        ).strip()

        # Keep original country / flag / server name
        if CHANNEL not in old_name:
            if old_name:
                data["ps"] = old_name + " | " + CHANNEL
            else:
                data["ps"] = CHANNEL

        result = base64.b64encode(
            json.dumps(
                data,
                ensure_ascii=False
            ).encode("utf-8")
        ).decode("ascii").rstrip("=")

        return "vmess://" + result

    except Exception:
        return link


# ==========================================
# OTHER PROTOCOL NAME PRESERVATION
# ==========================================

def process_other(link):
    link = link.strip().rstrip(",")

    if "#" in link:
        address, old_name = link.split("#", 1)

        try:
            old_name = urllib.parse.unquote(old_name)
        except Exception:
            pass

        # Preserve original location and server name
        if CHANNEL not in old_name:
            if old_name:
                old_name += " | " + CHANNEL
            else:
                old_name = CHANNEL

        return (
            address
            + "#"
            + urllib.parse.quote(old_name, safe="")
        )

    # No original name was provided
    return (
        link
        + "#"
        + urllib.parse.quote(CHANNEL, safe="")
    )


# ==========================================
# PROCESS CONFIG
# ==========================================

def process_config(link):
    link = link.strip().rstrip(",")

    if link.lower().startswith("vmess://"):
        return process_vmess(link)

    return process_other(link)


# ==========================================
# MAIN
# ==========================================

def main():

    all_configs = []
    successful_sources = 0
    failed_sources = []

    print("=" * 45)
    print(" VPNCLIENTPRO3 MULTI SOURCE")
    print(" Channel:", CHANNEL)
    print("=" * 45)

    for index, url in enumerate(SOURCES, 1):

        try:
            print(
                f"\n[{index}/{len(SOURCES)}] Downloading..."
            )

            content = download(url)

            content = decode_if_base64(content)

            found = PROTOCOL_PATTERN.findall(content)

            if found:

                successful_sources += 1

                all_configs.extend(found)

                print(
                    "Found configs:",
                    len(found)
                )

            else:
                print("No configs found")

                failed_sources.append(url)

        except Exception as error:

            print("Source failed:", error)

            failed_sources.append(url)

    # Process names and remove duplicates
    processed = []

    seen = set()

    for config in all_configs:

        result = process_config(config)

        if result not in seen:

            seen.add(result)

            processed.append(result)

    if not processed:

        raise SystemExit(
            "\nERROR: No configs downloaded. "
            "Existing subscription files were not changed."
        )

    # ======================================
    # SAVE RAW CONFIGS
    # ======================================

    raw_text = "\n".join(processed) + "\n"

    (OUTPUT / "configs.txt").write_text(
        raw_text,
        encoding="utf-8"
    )

    # ======================================
    # SAVE BASE64 SUBSCRIPTION
    # ======================================

    encoded_subscription = base64.b64encode(
        raw_text.encode("utf-8")
    ).decode("ascii")

    (OUTPUT / "subscribe.txt").write_text(
        encoded_subscription,
        encoding="utf-8"
    )

    # ======================================
    # UPDATE STATUS
    # ======================================

    status = {
        "project": "VPNCLIENTPRO3",
        "channel": CHANNEL,
        "status": "success",
        "total_configs": len(processed),
        "successful_sources": successful_sources,
        "total_sources": len(SOURCES),
        "failed_sources": failed_sources
    }

    (OUTPUT / "update-status.json").write_text(
        json.dumps(
            status,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    # ======================================
    # FINISH
    # ======================================

    print("\n" + "=" * 45)

    print("UPDATE COMPLETED")

    print("Channel:", CHANNEL)

    print("Successful sources:", successful_sources)

    print("Total configs:", len(processed))

    print("Output: subscribe.txt")

    print("Output: configs.txt")

    print("Output: update-status.json")

    print("=" * 45)


if __name__ == "__main__":
    main()
