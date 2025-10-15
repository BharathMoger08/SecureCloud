import os

APPS_DIR = "apps"

# Iterate through all app folders
for app_name in os.listdir(APPS_DIR):
    app_path = os.path.join(APPS_DIR, app_name)
    if os.path.isdir(app_path):
        apps_py = os.path.join(app_path, "apps.py")
        if os.path.isfile(apps_py):
            with open(apps_py, "r", encoding="utf-8") as f:
                content = f.read()

            # Replace import statements like `import users.signals` -> `import apps.users.signals`
            content_new = content.replace(f"import {app_name}.signals", f"import apps.{app_name}.signals")

            # Write changes back if modified
            if content != content_new:
                with open(apps_py, "w", encoding="utf-8") as f:
                    f.write(content_new)
                print(f"Updated imports in {apps_py}")
