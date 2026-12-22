#!/usr/bin/env bash
# =============================================================================
#  Kitale Capital — Deployment Validation Script
#
#  Checks the live site after every deployment to confirm pages load,
#  static assets are served, and no critical routes are broken.
#
#  Usage:
#    # Against live site:
#    bash scripts/validate_deployment.sh https://www.kitalecapital.co.ke
#
#    # Against local dev server:
#    bash scripts/validate_deployment.sh http://localhost:8000
#
#    # Default (uses SITE_URL env var or falls back to localhost):
#    bash scripts/validate_deployment.sh
# =============================================================================

set -euo pipefail

# ── Target URL ────────────────────────────────────────────────────────────────

BASE_URL="${1:-${SITE_URL:-http://localhost:8000}}"
BASE_URL="${BASE_URL%/}"   # strip trailing slash

# ── Colour helpers ────────────────────────────────────────────────────────────

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
BOLD='\033[1m'
RESET='\033[0m'

pass()  { echo -e "  ${GREEN}✓${RESET}  $*"; }
fail()  { echo -e "  ${RED}✗${RESET}  $*"; FAILURES=$((FAILURES + 1)); }
warn()  { echo -e "  ${YELLOW}!${RESET}  $*"; WARNINGS=$((WARNINGS + 1)); }
info()  { echo -e "  ${BLUE}→${RESET}  $*"; }
title() { echo -e "\n${BOLD}── $* ──${RESET}"; }

FAILURES=0
WARNINGS=0
TOTAL=0

# ── HTTP check helper ─────────────────────────────────────────────────────────

check_url() {
    local label="$1"
    local url="$2"
    local expected="${3:-200}"
    local must_contain="${4:-}"

    TOTAL=$((TOTAL + 1))

    HTTP_CODE=$(curl -s -o /tmp/kc_validate_body.txt \
        -w "%{http_code}" \
        --max-time 15 \
        --compressed \
        -L \
        "$url" 2>/dev/null) || HTTP_CODE="000"

    if [[ "$HTTP_CODE" == "$expected" ]]; then
        if [[ -n "$must_contain" ]]; then
            if grep -q "$must_contain" /tmp/kc_validate_body.txt 2>/dev/null; then
                pass "${label} → ${HTTP_CODE} (content verified)"
            else
                fail "${label} → ${HTTP_CODE} but missing expected content: '${must_contain}'"
            fi
        else
            pass "${label} → ${HTTP_CODE}"
        fi
    elif [[ "$HTTP_CODE" == "000" ]]; then
        fail "${label} → CONNECTION REFUSED or TIMEOUT (${url})"
    else
        fail "${label} → Expected ${expected}, got ${HTTP_CODE} (${url})"
    fi
}

check_redirect() {
    local label="$1"
    local url="$2"
    local expected_location="$3"

    TOTAL=$((TOTAL + 1))

    LOCATION=$(curl -s -o /dev/null \
        -w "%{redirect_url}" \
        --max-time 10 \
        "$url" 2>/dev/null) || LOCATION=""

    if echo "$LOCATION" | grep -q "$expected_location"; then
        pass "${label} → redirects to ${LOCATION}"
    else
        warn "${label} → redirect target '${LOCATION}' (expected to contain '${expected_location}')"
    fi
}

check_header() {
    local label="$1"
    local url="$2"
    local header="$3"
    local expected_value="$4"

    TOTAL=$((TOTAL + 1))

    VALUE=$(curl -s -o /dev/null \
        -D - \
        --max-time 10 \
        "$url" 2>/dev/null | grep -i "^${header}:" | head -1 | cut -d' ' -f2- | tr -d '\r') || VALUE=""

    if echo "$VALUE" | grep -qi "$expected_value"; then
        pass "${label} → ${header}: ${VALUE}"
    else
        warn "${label} → ${header} = '${VALUE}' (expected '${expected_value}')"
    fi
}

# =============================================================================
echo -e "\n${BOLD}╔══════════════════════════════════════════════╗${RESET}"
echo -e "${BOLD}║   Kitale Capital — Deployment Validation     ║${RESET}"
echo -e "${BOLD}╚══════════════════════════════════════════════╝${RESET}"
echo -e "\n${BOLD}Target:${RESET} ${BASE_URL}\n"

# =============================================================================
# 1. PUBLIC WEBSITE PAGES
# =============================================================================
title "1. Public Website Pages"

check_url "Homepage"               "${BASE_URL}/"                   200 "Kitale Capital"
check_url "Loan Products"          "${BASE_URL}/loans/"             200 ""
check_url "Loan Calculator"        "${BASE_URL}/loan-calculator/"   200 "calculator"
check_url "Branches"               "${BASE_URL}/branches/"          200 ""
check_url "Contact Us"             "${BASE_URL}/contact/"           200 ""
check_url "FAQs"                   "${BASE_URL}/faqs/"              200 ""
check_url "Resources / Blog"       "${BASE_URL}/resources/"         200 ""
check_url "Apply"                  "${BASE_URL}/apply/"             200 ""

# =============================================================================
# 2. STATIC ASSETS
# =============================================================================
title "2. Static Assets"

check_url "Main CSS"       "${BASE_URL}/static/main.css"   200 ""
check_url "Main JS"        "${BASE_URL}/static/js/main.js" 200 ""
check_url "HTMX"           "${BASE_URL}/static/js/htmx.min.js" 200 ""
check_url "Alpine.js"      "${BASE_URL}/static/js/alpine.min.js" 200 ""

# Verify CSS contains expected Tailwind/DaisyUI classes
CSS_CHECK=$(curl -s --max-time 10 "${BASE_URL}/static/main.css" 2>/dev/null | grep -c "btn" || echo "0")
if [[ "$CSS_CHECK" -gt 0 ]]; then
    pass "CSS content — DaisyUI classes present"
else
    fail "CSS content — DaisyUI classes not found (CSS may be empty or wrong file)"
fi
TOTAL=$((TOTAL + 1))

# =============================================================================
# 3. DASHBOARD ROUTES
# =============================================================================
title "3. Dashboard Routes"

check_url "Administration Login"  "${BASE_URL}/administration/login/" 200 "Administration"
check_url "CMS Login"             "${BASE_URL}/cms/login/"             200 "CMS"
check_url "Administration (auth)" "${BASE_URL}/administration/"        200 "login"

# =============================================================================
# 4. LEGAL PAGES (should return 200 when created, 404 until published)
# =============================================================================
title "4. Legal Pages"

for slug in "privacy-policy" "terms-and-conditions" "cookie-policy"; do
    HTTP=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "${BASE_URL}/${slug}/" 2>/dev/null || echo "000")
    TOTAL=$((TOTAL + 1))
    if [[ "$HTTP" == "200" ]]; then
        pass "/${slug}/ → 200"
    elif [[ "$HTTP" == "404" ]]; then
        warn "/${slug}/ → 404 (page not yet published — expected until content is added)"
    else
        fail "/${slug}/ → ${HTTP}"
    fi
done

# =============================================================================
# 5. HTMX ENDPOINT
# =============================================================================
title "5. HTMX Endpoints"

CALC_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" \
    --max-time 10 \
    -X POST \
    -d "product_id=&amount=100000&months=12" \
    --cookie "csrftoken=test" \
    -H "X-CSRFToken: test" \
    "${BASE_URL}/loan-calculator/estimate/" 2>/dev/null || echo "000")
TOTAL=$((TOTAL + 1))
# 403 is expected without a real CSRF token — just verify it's reachable (not 404/500)
if [[ "$CALC_RESPONSE" == "200" ]] || [[ "$CALC_RESPONSE" == "403" ]]; then
    pass "Calculator HTMX endpoint → ${CALC_RESPONSE} (reachable)"
else
    fail "Calculator HTMX endpoint → ${CALC_RESPONSE} (expected 200 or 403)"
fi

# =============================================================================
# 6. SECURITY HEADERS (production only)
# =============================================================================
if [[ "$BASE_URL" == https://* ]]; then
    title "6. Security Headers"

    check_header "X-Frame-Options"            "${BASE_URL}/" "X-Frame-Options"            "DENY"
    check_header "X-Content-Type-Options"     "${BASE_URL}/" "X-Content-Type-Options"     "nosniff"
    check_header "Strict-Transport-Security"  "${BASE_URL}/" "Strict-Transport-Security"  "max-age"
    check_header "Referrer-Policy"            "${BASE_URL}/" "Referrer-Policy"            "same-origin"
else
    title "6. Security Headers"
    info "Skipped — only validated on HTTPS (production)."
fi

# =============================================================================
# 7. ROBOTS AND SITEMAP
# =============================================================================
title "7. SEO"

ROBOTS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "${BASE_URL}/robots.txt" 2>/dev/null || echo "000")
TOTAL=$((TOTAL + 1))
if [[ "$ROBOTS" == "200" ]]; then
    pass "/robots.txt → 200"
else
    warn "/robots.txt → ${ROBOTS} (not yet configured — add after launch)"
fi

SITEMAP=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "${BASE_URL}/sitemap.xml" 2>/dev/null || echo "000")
TOTAL=$((TOTAL + 1))
if [[ "$SITEMAP" == "200" ]]; then
    pass "/sitemap.xml → 200"
else
    warn "/sitemap.xml → ${SITEMAP} (not yet configured — add after launch)"
fi

# =============================================================================
# RESULTS SUMMARY
# =============================================================================

echo -e "\n${BOLD}══════════════════════════════════════════════${RESET}"
echo -e "${BOLD}Results: ${TOTAL} checks — ${FAILURES} failed — ${WARNINGS} warnings${RESET}"
echo -e "${BOLD}══════════════════════════════════════════════${RESET}\n"

if [[ $FAILURES -gt 0 ]]; then
    echo -e "${RED}${BOLD}✗ Deployment validation FAILED — ${FAILURES} check(s) must be fixed.${RESET}\n"
    exit 1
elif [[ $WARNINGS -gt 0 ]]; then
    echo -e "${YELLOW}${BOLD}! Deployment validation PASSED with ${WARNINGS} warning(s).${RESET}"
    echo -e "${YELLOW}  Warnings are non-blocking but should be resolved before launch.${RESET}\n"
    exit 0
else
    echo -e "${GREEN}${BOLD}✓ Deployment validation PASSED — all checks clear.${RESET}\n"
    exit 0
fi
