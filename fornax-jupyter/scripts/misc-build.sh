#!/bin/bash
# Copyright 2026, University of Maryland, All Rights Reserved


# Cateogry in the JL Launcher
CATEGORY=Tools

## -------------------------------------------------------- ##
# Patch vs-code extnesion so the icon shows up under the specified CATEGORY
# Also, use the standard vscode icon
vsfile=`ls $JUPYTER_DIR/lib/python*/site-packages/jupyter_vscode_proxy/__init__.py`
if [ -f "$vsfile" ] && ! grep -q '"category":' "$vsfile"; then
    # Use awk to insert the line safely and maintain indentation
    awk -v cat_str="            \"category\": \"$CATEGORY\"," '
        /"title": "VS Code",/ {
            print $0
            print cat_str
            next
        }
        { print }
    ' "$vsfile" > "${vsfile}.tmp" && mv "${vsfile}.tmp" "$vsfile"
    # do the icon
    awk '{ gsub(/code-server\.svg/, "vscode.svg"); print }' "$vsfile" > "${vsfile}.tmp" && mv "${vsfile}.tmp" "$vsfile"
    
    echo "Patched category and icon in vs-code extension."
fi
## -------------------------------------------------------- ##

## ------------------------------ ##
## Patch the Firefly category too
# This is done in the js static files
# It has the form: ?="Firefly" -> ?="$CATEGORY"
fname=`grep -rl --include="*.js" '="Firefly"' $JUPYTER_DIR/share/jupyter/labextensions/jupyter_firefly_extensions`
if [ -f "$fname" ]; then
    sed -i "s/\([a-zA-Z]\)=\"Firefly\"/\1=\"$CATEGORY\"/g" "$fname"
fi
## ------------------------------ ##

## ADD HEASARC MCP ##
NBI_DIR=$JUPYTER_DIR/share/jupyter/nbi/
mkdir -p $NBI_DIR
cat <<EOF > $NBI_DIR/mcp.json
{
  "mcpServers": {
    "heasarc": {
      "command": "/opt/jupyter/bin/heasarc-mcp-server",
      "args": [
        "--transport",
        "stdio"
      ],
      "env": {}
    }
  }
}
EOF
cat <<EOF >> $NBI_DIR/config.json
{
  "mcp_server_settings": {
    "heasarc": {
      "disabled": false,
      "disabled_tools": []
    }
  }
}
EOF
## ------- ##

