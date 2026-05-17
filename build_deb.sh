#!/bin/bash
# Manual .deb package builder for Two-Player Chess

set -e

PROJECT_DIR="/home/qwertyqwert/Desktop/qwen"
BUILD_DIR="/tmp/twoplayer-chess-build"
PACKAGE_NAME="twoplayer-chess"
VERSION="1.0.0"
RELEASE="1"

echo "Building $PACKAGE_NAME version $VERSION..."

# Clean previous build
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

# Create directory structure
DEBIAN_DIR="$BUILD_DIR/DEBIAN"
mkdir -p "$DEBIAN_DIR"
mkdir -p "$BUILD_DIR/usr/bin"
mkdir -p "$BUILD_DIR/usr/lib/python3/dist-packages/twoplayer_chess"

# Copy source files
cp -r "$PROJECT_DIR/src/"* "$BUILD_DIR/usr/lib/python3/dist-packages/twoplayer_chess/"

# Create wrapper script
cat > "$BUILD_DIR/usr/bin/twoplayer-chess" << 'EOF'
#!/usr/bin/env python3
import sys
sys.path.insert(0, '/usr/lib/python3/dist-packages')
from twoplayer_chess.__main__ import main
if __name__ == '__main__':
    main()
EOF

chmod +x "$BUILD_DIR/usr/bin/twoplayer-chess"

# Create control file
cat > "$DEBIAN_DIR/control" << 'EOF'
Package: twoplayer-chess
Version: 1.0.0-1
Architecture: all
Maintainer: Chess Dev <dev@chess.local>
Depends: python3, python3-pyqt5
Homepage: https://chess.local
Description: Two-player chess application with board flipping
 A desktop chess game for two local players. After each move,
 the board automatically flips 180 degrees to give the next
 player the proper perspective, while the board position
 remains intact. Complete chess rule implementation.
EOF

# Create conffiles
touch "$DEBIAN_DIR/conffiles"

# Calculate installed size (in KB)
INSTALLED_SIZE=$(du -s "$BUILD_DIR/usr" | cut -f1)
sed -i "1s/^/Installed-Size: $INSTALLED_SIZE\n/" "$DEBIAN_DIR/control"

# Build the .deb package
DEB_FILENAME="${PACKAGE_NAME}_${VERSION}-${RELEASE}_all.deb"
dpkg-deb --build "$BUILD_DIR" "/tmp/$DEB_FILENAME"

# Copy to project directory
cp "/tmp/$DEB_FILENAME" "$PROJECT_DIR/$DEB_FILENAME"

echo "✓ Package built successfully: $DEB_FILENAME"
ls -lh "$PROJECT_DIR/$DEB_FILENAME"
