#!/bin/bash

APP_NAME="DiffCompPro"
INSTALL_DIR="$HOME/.local/share/$APP_NAME"
DESKTOP_FILE="$HOME/.local/share/applications/diffcomppro.desktop"
DIST_DIR="$(dirname "$0")/dist/$APP_NAME"

echo "Installing $APP_NAME..."

# 1. Create directory
if [ -d "$INSTALL_DIR" ]; then
    echo "Removing existing installation..."
    rm -rf "$INSTALL_DIR"
fi

mkdir -p "$INSTALL_DIR"
echo "Created $INSTALL_DIR"

# 2. Copy files
if [ ! -d "$DIST_DIR" ]; then
    echo "Error: Build directory '$DIST_DIR' not found. Please run build_app.py first."
    exit 1
fi

cp -r "$DIST_DIR"/* "$INSTALL_DIR"
echo "Copied files."

# 3. Create .desktop file
echo "Creating desktop entry..."
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Name=$APP_NAME
Comment=Compare folders and files
Exec="$INSTALL_DIR/$APP_NAME"
Icon=utilities-terminal
Terminal=false
Type=Application
Categories=Utility;Development;
EOF

chmod +x "$DESKTOP_FILE"
echo "Created $DESKTOP_FILE"

# 4. Create CLI symlink
BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR"
ln -sf "$INSTALL_DIR/$APP_NAME" "$BIN_DIR/$APP_NAME"
echo "Created symlink at $BIN_DIR/$APP_NAME"

# 5. Refresh gnome/desktop database (optional but good practice)
update-desktop-database "$HOME/.local/share/applications" &> /dev/null || true

echo "Installation Complete!"
echo "You can launch it from the menu or type '$APP_NAME' in the terminal."
