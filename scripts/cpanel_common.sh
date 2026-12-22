#!/usr/bin/env bash

resolve_cpanel_python() {
    local app_root="$1"
    local candidate=""

    if [[ -f "$app_root/.htaccess" ]]; then
        candidate="$(awk '
            tolower($1) == "passengerpython" {
                value = $0
                sub(/^[[:space:]]*[^[:space:]]+[[:space:]]+/, "", value)
                sub(/^[\"\047]/, "", value)
                sub(/[\"\047][[:space:]]*$/, "", value)
                print value
                exit
            }
        ' "$app_root/.htaccess")"

        if [[ -n "$candidate" ]]; then
            if [[ ! -x "$candidate" ]]; then
                echo "PassengerPython is not executable: $candidate" >&2
                return 1
            fi
            printf '%s\n' "$candidate"
            return 0
        fi
    fi

    if [[ -n "${VIRTUAL_ENV:-}" && -x "$VIRTUAL_ENV/bin/python" ]]; then
        printf '%s\n' "$VIRTUAL_ENV/bin/python"
        return 0
    fi

    for candidate in "$app_root/venv/bin/python" "$app_root/.venv/bin/python"; do
        if [[ -x "$candidate" ]]; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done

    echo "Could not find the cPanel app Python. Activate the app virtualenv or update the Python app in cPanel." >&2
    return 1
}
