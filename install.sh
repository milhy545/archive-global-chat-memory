#!/bin/bash
# Online installer pro archive-global-chat-memory
# Spuštění: curl -LsSf https://raw.githubusercontent.com/milhy545/archive-global-chat-memory/master/install.sh | bash

set -e

echo "🚀 Zahajuji online instalaci archivačního skillu..."

# Vytvoření dočasné složky
TEMP_DIR=$(mktemp -d)
cd "$TEMP_DIR"

echo "📥 Stahuji nejnovější verzi z GitHubu..."
git clone --quiet https://github.com/milhy545/archive-global-chat-memory.git .

echo "⚙️  Spouštím bezpečný deployment..."
chmod +x deploy.sh
./deploy.sh

echo "🧹 Uklízím po sobě..."
cd /
rm -rf "$TEMP_DIR"

echo "✅ Instalace úspěšně dokončena! Pibot má nyní skill plně k dispozici."
