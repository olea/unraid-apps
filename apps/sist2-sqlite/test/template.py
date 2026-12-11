import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path


app = Path(__file__).resolve().parents[1]
root = app.parents[1]
repository_url = "https://github.com/olea/unraid-apps"
raw_url = "https://raw.githubusercontent.com/olea/unraid-apps/main"
template = ET.parse(root / "templates/sist2-sqlite.xml").getroot()
profile = ET.parse(root / "ca_profile.xml").getroot()
assert template.tag == "Container" and template.attrib["version"] == "2"
assert template.findtext("Name") == "sist2-sqlite"
assert template.findtext("MinVer") == "7.1.4"
assert template.findtext("Privileged") == "false"
assert template.findtext("License") == "GPLv3.0+"
image = template.findtext("Repository", "")
prefix = "ghcr.io/olea/unraid-sist2-sqlite:"
assert image.startswith(prefix), image
version = image.removeprefix(prefix)
assert re.fullmatch(r"[0-9]{8}", version), "The image requires a YYYYMMDD release date."
datetime.strptime(version, "%Y%m%d")
if len(sys.argv) > 1:
    assert image == sys.argv[1], "The Git release tag must match the template image tag."
assert template.findtext("TemplateURL") == f"{raw_url}/templates/sist2-sqlite.xml"
assert template.findtext("ReadMe") == f"{raw_url}/apps/sist2-sqlite/README.md"
assert (app / "README.md").is_file()
assert template.findtext("Support") == f"{repository_url}/issues"
assert template.findtext("Project") == "https://github.com/sist2app/sist2"
assert template.findtext("Registry") == f"{repository_url}/pkgs/container/unraid-sist2-sqlite"
assert template.findtext("WebUI") == "http://[IP]:[PORT:4090]/"
assert template.findtext("Network") == "bridge"
settings = {item.attrib["Target"]: item.attrib for item in template.findall("Config")}
assert settings["/archive"]["Mode"] == "ro" and settings["/archive"]["Required"] == "true"
assert settings["/archive"]["Default"] == "/var/empty"
assert settings["/archive"]["Type"] == "Path" and settings["/archive"]["Display"] == "advanced"
assert not (template.find("Config[@Target='/archive']").text or "").strip()
assert not any(target.startswith("/archives/") for target in settings)
assert settings["/sist2-admin"]["Mode"] == "rw"
assert settings["/sist2-admin"]["Default"] == "/mnt/user/appdata/sist2-sqlite"
assert settings["SIST2_OCR_LANGUAGE"]["Default"] == "spa+eng"
assert settings["SIST2_SCAN_THREADS"]["Default"] == "4"
assert {key: item["Default"] for key, item in settings.items() if item["Type"] == "Port"} == {
    "4090": "4090", "8080": "4091",
}
assert profile.tag == "CommunityApplications" and profile.findtext("Profile").strip()
assert profile.findtext("WebPage") == repository_url
assert profile.findtext("Icon") == "https://github.com/olea.png"
assert template.findtext("Icon") == f"{raw_url}/apps/sist2-sqlite/icon.png"
assert (app / "icon.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
print("Community Applications profile, image reference, ports, icon, and volume defaults passed.")
