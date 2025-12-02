#!/bin/bash
#
# Sync marathon photos website to remote server via rsync over SSH
#
# Usage:
#   ./sync_to_server.sh -k <key_file> -u <username> -h <host> -p <remote_path>
#
# Arguments:
#   -k, --key       Path to SSH private key file
#   -u, --user      Remote username
#   -h, --host      Remote host address
#   -p, --path      Remote destination path
#   -d, --dry-run   Show what would be transferred without actually syncing
#   --help          Show this help message
#
# Example:
#   ./sync_to_server.sh -k ~/.ssh/id_rsa -u webuser -h example.com -p /var/www/photos
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
DRY_RUN=""
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Function to print usage
usage() {
    echo "Usage: $0 -k <key_file> -u <username> -h <host> -p <remote_path>"
    echo ""
    echo "Arguments:"
    echo "  -k, --key       Path to SSH private key file"
    echo "  -u, --user      Remote username"
    echo "  -h, --host      Remote host address"
    echo "  -p, --path      Remote destination path"
    echo "  -d, --dry-run   Show what would be transferred without actually syncing"
    echo "  --help          Show this help message"
    echo ""
    echo "Example:"
    echo "  $0 -k ~/.ssh/id_rsa -u webuser -h example.com -p /var/www/photos"
    exit 1
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -k|--key)
            KEY_FILE="$2"
            shift 2
            ;;
        -u|--user)
            USERNAME="$2"
            shift 2
            ;;
        -h|--host)
            HOST="$2"
            shift 2
            ;;
        -p|--path)
            REMOTE_PATH="$2"
            shift 2
            ;;
        -d|--dry-run)
            DRY_RUN="--dry-run"
            shift
            ;;
        --help)
            usage
            ;;
        *)
            echo -e "${RED}Error: Unknown option $1${NC}"
            usage
            ;;
    esac
done

# Validate required arguments
if [[ -z "$KEY_FILE" ]]; then
    echo -e "${RED}Error: SSH key file is required (-k)${NC}"
    usage
fi

if [[ -z "$USERNAME" ]]; then
    echo -e "${RED}Error: Username is required (-u)${NC}"
    usage
fi

if [[ -z "$HOST" ]]; then
    echo -e "${RED}Error: Host is required (-h)${NC}"
    usage
fi

if [[ -z "$REMOTE_PATH" ]]; then
    echo -e "${RED}Error: Remote path is required (-p)${NC}"
    usage
fi

# Validate key file exists
if [[ ! -f "$KEY_FILE" ]]; then
    echo -e "${RED}Error: SSH key file not found: $KEY_FILE${NC}"
    exit 1
fi

# Validate project directory
if [[ ! -f "$PROJECT_DIR/index.html" ]]; then
    echo -e "${RED}Error: index.html not found in project directory: $PROJECT_DIR${NC}"
    exit 1
fi

# Build remote destination
REMOTE_DEST="${USERNAME}@${HOST}:${REMOTE_PATH}"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Marathon Photos Website Sync${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "Source:      ${YELLOW}$PROJECT_DIR${NC}"
echo -e "Destination: ${YELLOW}$REMOTE_DEST${NC}"
echo -e "SSH Key:     ${YELLOW}$KEY_FILE${NC}"
if [[ -n "$DRY_RUN" ]]; then
    echo -e "Mode:        ${YELLOW}DRY RUN (no changes will be made)${NC}"
fi
echo ""

# Files and folders to sync
# Excluding scripts folder and any hidden files
INCLUDES=(
    "index.html"
    "styles.css"
    "app.js"
    "photos.json"
    "photos/"
    "photos-small/"
)

# Check what exists
echo -e "${GREEN}Checking files to sync...${NC}"
for item in "${INCLUDES[@]}"; do
    if [[ -e "$PROJECT_DIR/$item" ]]; then
        echo -e "  ${GREEN}✓${NC} $item"
    else
        echo -e "  ${YELLOW}⚠${NC} $item (not found, will be skipped)"
    fi
done
echo ""

# Confirm before syncing (unless dry run)
if [[ -z "$DRY_RUN" ]]; then
    read -p "Proceed with sync? (y/N) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}Sync cancelled.${NC}"
        exit 0
    fi
fi

echo ""
echo -e "${GREEN}Starting sync...${NC}"
echo ""

# Run rsync
rsync -avz --progress $DRY_RUN \
    -e "ssh -i $KEY_FILE -o StrictHostKeyChecking=accept-new" \
    --include="index.html" \
    --include="styles.css" \
    --include="app.js" \
    --include="photos.json" \
    --include="photos/***" \
    --include="photos-small/***" \
    --exclude="*" \
    "$PROJECT_DIR/" \
    "$REMOTE_DEST"

echo ""
if [[ -n "$DRY_RUN" ]]; then
    echo -e "${YELLOW}Dry run complete. No files were transferred.${NC}"
else
    echo -e "${GREEN}✓ Sync complete!${NC}"
fi
