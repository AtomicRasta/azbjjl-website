#!/bin/bash
# Runs ON the SiteGround server (sent over SSH by the GitHub workflow) after a fresh build
# has been uploaded to ~/www/azbjjl.com/incoming. Safe to run any number of times.
#   1. First run only: WordPress is moved, whole, out of the public folder into an archive folder
#      beside it. Nothing is deleted. .well-known and the old media uploads stay where they are.
#   2. The uploaded build is copied into the public folder.
set -euo pipefail

SITE="$HOME/www/azbjjl.com"
PUB="$SITE/public_html"
NEW="$SITE/incoming"

[ -d "$PUB" ] || { echo "ERROR: public folder not found at $PUB. Nothing changed."; exit 1; }
if [ ! -f "$NEW/index.html" ] || [ ! -f "$NEW/.htaccess" ] || [ ! -f "$NEW/assets/site.css" ] || [ ! -f "$NEW/rules/index.html" ]; then
  echo "ERROR: the uploaded build in $NEW looks incomplete. Nothing changed."; exit 1
fi
command -v rsync >/dev/null || { echo "ERROR: rsync is not available on the server. Nothing changed."; exit 1; }

if [ -f "$PUB/wp-config.php" ]; then
  STAMP="$(date +%Y%m%d-%H%M%S)"
  ARCH="$SITE/wordpress-archive-$STAMP"
  echo "WordPress found in the public folder. Archiving it to $ARCH"
  mkdir "$ARCH"
  chmod 700 "$ARCH"
  # Database copy, taken with WordPress's own command-line tool while WordPress is still in place.
  if command -v wp >/dev/null && ( cd "$PUB" && wp db export "$ARCH/database.sql" --quiet --skip-plugins --skip-themes ) 2>/dev/null; then
    echo "Database exported to the archive ($(du -h "$ARCH/database.sql" | cut -f1))."
  else
    echo "NOTE: database export skipped (WordPress command-line tool unavailable or failed). The database itself is untouched."
  fi
  shopt -s dotglob nullglob
  for item in "$PUB"/*; do
    case "$(basename "$item")" in
      .well-known) continue ;;
    esac
    mv "$item" "$ARCH/"
  done
  shopt -u dotglob nullglob
  if [ -d "$ARCH/wp-content/uploads" ]; then
    mkdir -p "$PUB/wp-content"
    mv "$ARCH/wp-content/uploads" "$PUB/wp-content/uploads"
    echo "Old media uploads kept in place so existing image links keep working."
  fi
  echo "WordPress archived (files moved, not deleted)."
else
  echo "No WordPress in the public folder. Nothing to archive."
fi

# Publish. Anything in the public folder that is not part of the build is removed,
# except .well-known and wp-content (the kept media), which are never touched.
rsync -a --delete --exclude='/.well-known/' --exclude='/wp-content/' "$NEW"/ "$PUB"/

# The kept media folder may only serve files, never run code.
if [ -d "$PUB/wp-content" ]; then
  cat > "$PUB/wp-content/.htaccess" <<'HT'
# Old WordPress media, kept so existing image links keep working. Nothing in here may run as code.
Options -Indexes
<FilesMatch "\.(php\d?|phtml|phar|pl|py|cgi|sh)$">
  Require all denied
</FilesMatch>
HT
fi

echo "Published: $(find "$PUB" -path "$PUB/wp-content" -prune -o -type f -print | wc -l) files in the public folder (not counting kept media)."
ls -d "$SITE"/wordpress-archive-* 2>/dev/null | sed 's/^/Archive: /' || true
