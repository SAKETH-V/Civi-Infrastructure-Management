#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# Civic Echo — Java Admin Tool Runner
# Usage: ./run.sh
# ─────────────────────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo "  Building Civic Echo Java Admin Tool..."

mvn -q package -DskipTests 2>&1

if [ $? -ne 0 ]; then
    echo ""
    echo "  [ERROR] Build failed. Check Maven output above."
    exit 1
fi

echo "  Build complete. Starting tool..."
echo ""

java -jar target/java-admin-1.0.0-jar-with-dependencies.jar
