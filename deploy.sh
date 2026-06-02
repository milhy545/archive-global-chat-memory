#!/bin/bash
# Standardized deployment script for archive-global-chat-memory
# Excludes development artifacts like e2e_sandbox and tests/

set -e

TARGET_DIR_PI="$HOME/.pi/skills/archive-global-chat-memory"
TARGET_DIR_GEM="$HOME/.gemini/skills/archive-global-chat-memory"

echo "Deploying archive-global-chat-memory..."

for DIR in "$TARGET_DIR_PI" "$TARGET_DIR_GEM"; do
    echo "Creating structure in $DIR..."
    mkdir -p "$DIR/config"
    mkdir -p "$DIR/scripts"
    mkdir -p "$DIR/state"

    echo "Copying production files to $DIR..."
    cp SKILL.md "$DIR/"
    cp SKILL_cs.md "$DIR/" 2>/dev/null || true
    cp -r config/* "$DIR/config/"
    cp -r scripts/* "$DIR/scripts/"
    
    echo "Initializing clean state in $DIR..."
    echo "[]" > "$DIR/state/archive_state.json"
    echo "[]" > "$DIR/state/pending_mcp_sync.json"
    rm -f "$DIR/state/archive_state.lock"
done

echo "Deployment completed successfully! The skill is now ready for use in Pi and Gemini."
