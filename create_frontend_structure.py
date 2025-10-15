import os

# Define folder and file structure
structure = {
    "frontend": {
        "assets": {
            "icons": ["upload.svg", "folder.svg", "logout.svg"],
            "images": ["logo.png", "background.jpg"],
            "fonts": []
        },
        "css": [
            "main.css",
            "layout.css",
            "components.css",
            "forms.css",
            "dashboard.css",
            "responsive.css",
            "animations.css"
        ],
        "js": {
            "api": [
                "auth.js",
                "user.js",
                "files.js",
                "folders.js",
                "activity.js",
                "utils.js"
            ],
            "components": [
                "navbar.js",
                "sidebar.js",
                "modal.js",
                "loader.js",
                "toast.js",
                "card.js"
            ],
            "pages": [
                "login.js",
                "register.js",
                "mfa.js",
                "dashboard.js",
                "folders.js",
                "files.js",
                "editFile.js",
                "share.js",
                "activityLog.js",
                "settings.js",
                "logout.js"
            ],
            "utils": [
                "dom.js",
                "storage.js",
                "validation.js",
                "encryption.js",
                "config.js",
                "theme.js"
            ],
            "router.js": None,
            "main.js": None
        },
        "views": [
            "login.html",
            "register.html",
            "mfa.html",
            "dashboard.html",
            "folders.html",
            "files.html",
            "editFile.html",
            "share.html",
            "activityLog.html",
            "settings.html",
            "notfound.html"
        ],
        "data": [
            "sampleFiles.json",
            "sampleActivity.json"
        ],
        "lib": [
            "crypto-js/",
            "qrcode/",
            "chart.js/"
        ],
        # Root-level frontend files
        "_files": [
            "index.html",
            "manifest.json",
            "favicon.ico",
            "service-worker.js",
            "README.md"
        ]
    }
}

def create_structure(base_path, struct):
    """Recursively create folders and files from dict structure"""
    for name, content in struct.items():
        path = os.path.join(base_path, name)

        # Handle special "_files" key (root-level files)
        if name == "_files":
            for f in content:
                f_path = os.path.join(base_path, f)
                open(f_path, "a").close()
                print(f"Created file: {f_path}")
            continue

        # Create folder
        os.makedirs(path, exist_ok=True)
        print(f"Created folder: {path}")

        if isinstance(content, dict):
            # Recursively create nested structure
            create_structure(path, content)
        elif isinstance(content, list):
            # Create files inside this folder
            for item in content:
                if item.endswith("/"):  # Subfolder
                    os.makedirs(os.path.join(path, item[:-1]), exist_ok=True)
                    print(f"Created subfolder: {os.path.join(path, item[:-1])}")
                else:
                    file_path = os.path.join(path, item)
                    open(file_path, "a").close()
                    print(f"Created file: {file_path}")
        elif content is None:
            # Create single file
            open(path, "a").close()
            print(f"Created file: {path}")

# Run script
if __name__ == "__main__":
    base_dir = os.getcwd()  # current directory
    create_structure(base_dir, structure)
    print("\n✅ Frontend folder structure created successfully!")
