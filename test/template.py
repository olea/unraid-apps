import sys
import xml.etree.ElementTree as ET
from pathlib import Path


root = Path(__file__).resolve().parents[1]
template = ET.parse(root / "templates/sist2.xml").getroot()
profile = ET.parse(root / "ca_profile.xml").getroot()
assert template.tag == "Container" and template.attrib["version"] == "2"
assert template.findtext("MinVer") == "7.1.4"
assert template.findtext("Privileged") == "false"
expected_image = sys.argv[1] if len(sys.argv) > 1 else "ghcr.io/olea/unraid-sist2:0.2.0"
assert template.findtext("Repository") == expected_image
assert template.findtext("TemplateURL").endswith("/main/templates/sist2.xml")
assert template.findtext("WebUI") == "http://[IP]:[PORT:4090]/"
settings = {item.attrib["Target"]: item.attrib for item in template.findall("Config")}
assert settings["/archive"]["Mode"] == "ro" and settings["/archive"]["Required"] == "true"
assert settings["/archive"]["Default"] == ""
assert settings["/sist2-admin"]["Mode"] == "rw"
assert settings["SIST2_OCR_LANGUAGE"]["Default"] == "spa+eng"
assert settings["SIST2_SCAN_THREADS"]["Default"] == "4"
assert [key for key, item in settings.items() if item["Type"] == "Port"] == ["4090"]
assert profile.tag == "CommunityApplications" and profile.findtext("Profile").strip()
assert profile.findtext("Icon") == template.findtext("Icon")
assert (root / "icon.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
print("Community Applications profile, image reference, ports, icon, and volume defaults passed.")
