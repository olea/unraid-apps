import sys
import xml.etree.ElementTree as ET
from pathlib import Path


app = Path(__file__).resolve().parents[1]
root = app.parents[1]
repository_url = "https://github.com/olea/unraid-apps"
raw_url = "https://raw.githubusercontent.com/olea/unraid-apps/main"
template = ET.parse(root / "templates/sist2.xml").getroot()
profile = ET.parse(root / "ca_profile.xml").getroot()
assert template.tag == "Container" and template.attrib["version"] == "2"
assert template.findtext("MinVer") == "7.1.4"
assert template.findtext("Privileged") == "false"
expected_image = sys.argv[1] if len(sys.argv) > 1 else "ghcr.io/olea/unraid-sist2:0.3.0"
assert template.findtext("Repository") == expected_image
assert template.findtext("TemplateURL") == f"{raw_url}/templates/sist2.xml"
assert template.findtext("ReadMe") == f"{raw_url}/apps/sist2/README.md"
assert (app / "README.md").is_file()
assert template.findtext("Support") == f"{repository_url}/issues"
assert template.findtext("Project") == f"{repository_url}/tree/main/apps/sist2"
assert template.findtext("Registry") == f"{repository_url}/pkgs/container/unraid-sist2"
assert template.findtext("WebUI") == "http://[IP]:[PORT:4090]/"
assert template.findtext("Network") == "sist2-search_default"
settings = {item.attrib["Target"]: item.attrib for item in template.findall("Config")}
assert settings["/archive"]["Mode"] == "ro" and settings["/archive"]["Required"] == "true"
assert settings["/archive"]["Default"] == ""
assert settings["/sist2-admin"]["Mode"] == "rw"
assert settings["/sist2-admin"]["Default"] == "/mnt/user/appdata/sist2-unraid-es"
assert settings["SIST2_OCR_LANGUAGE"]["Default"] == "spa+eng"
assert settings["SIST2_SCAN_THREADS"]["Default"] == "4"
assert {key: item["Default"] for key, item in settings.items() if item["Type"] == "Port"} == {
    "4090": "4090", "8080": "4091",
}
assert profile.tag == "CommunityApplications" and profile.findtext("Profile").strip()
assert profile.findtext("WebPage") == repository_url
assert profile.findtext("Icon") == "https://github.com/olea.png"
assert template.findtext("Icon") == f"{raw_url}/apps/sist2/icon.png"
assert (app / "icon.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
print("Community Applications profile, image reference, ports, icon, and volume defaults passed.")
