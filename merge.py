import json
import urllib.request
from datetime import datetime, timezone

# Add your 10 upstream repo JSON URLs here
SOURCES = [
    "https://repository.apptesters.org",
    "https://cypwn.xyz",
    "https://yippee.rip",
    "https://githubusercontent.com",
    "https://wuxu1.github.io/wuxu-complete-plus.json",
    "https://raw.githubusercontent.com/driftywinds/driftywinds.github.io/master/AltStore/apps.json",
]

REPO_META = {
    "name": "sideload. Repo",
    "identifier": "com.frigg10.repo",
    "subtitle": "Masterclass repository for the sideload. Community.",
    "description": "Auto-updated hub for modded IPAs and tools.",
    "iconURL": "https://githubusercontent.com",
    "website": "https://discord.gg",
    "apps": []
}

seen = set()
merged_apps = []

for url in SOURCES:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            
            for app in data.get("apps", []):
                bundle_id = app.get("bundleIdentifier") or app.get("bundleID") or app.get("name")
                
                # Handle AltStore's nested 'versions' array vs flat ESign structure
                versions = app.get("versions", [])
                latest = versions[0] if versions else app
                
                version = latest.get("version") or app.get("version") or "1.0"
                down_url = latest.get("downloadURL") or app.get("downloadURL") or app.get("down")
                
                if not down_url:
                    continue
                    
                uid = f"{bundle_id}_{version}"
                if uid in seen:
                    continue
                seen.add(uid)
                
                icon = app.get("iconURL") or app.get("icon") or ""
                desc = latest.get("localizedDescription") or app.get("localizedDescription") or app.get("description") or ""
                date = latest.get("date") or app.get("versionDate") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
                size = latest.get("size") or app.get("size") or 0

                # Universal entry supporting AltStore, SideStore, Feather, ESign, and Scarlet
                entry = {
                    "name": app.get("name", "Unknown App"),
                    "bundleIdentifier": bundle_id,
                    "developerName": app.get("developerName", "sideload."),
                    "version": version,
                    "versionDate": date,
                    "versionDescription": desc,
                    "downloadURL": down_url,
                    "down": down_url,
                    "localizedDescription": desc,
                    "iconURL": icon,
                    "icon": icon,
                    "size": size,
                    "versions": versions if versions else [{
                        "version": version,
                        "date": date,
                        "localizedDescription": desc,
                        "downloadURL": down_url,
                        "size": size
                    }]
                }
                merged_apps.append(entry)
    except Exception as e:
        print(f"Skipping {url}: {e}")

REPO_META["apps"] = merged_apps

with open("repo.json", "w", encoding="utf-8") as f:
    json.dump(REPO_META, f, indent=2)
