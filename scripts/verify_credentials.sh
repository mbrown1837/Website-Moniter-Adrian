#!/bin/bash

# Credentials Verification Script
# Verifies that credentials are properly loaded in container

echo "🔍 Verifying Credentials Setup..."
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check environment variable
check_env_var() {
    local var_name=$1
    local var_value=$(printenv $var_name)
    
    if [ -z "$var_value" ]; then
        echo -e "${RED}❌ $var_name: NOT SET${NC}"
        return 1
    else
        # Mask password for security
        if [[ $var_name == *"PASSWORD"* ]]; then
            echo -e "${GREEN}✅ $var_name: ••••••••${NC}"
        else
            echo -e "${GREEN}✅ $var_name: $var_value${NC}"
        fi
        return 0
    fi
}

# Check critical environment variables
echo "📋 Checking Environment Variables:"
echo "-----------------------------------"

check_env_var "FLASK_ENV"
check_env_var "PORT"
check_env_var "SMTP_SERVER"
check_env_var "SMTP_PORT"
check_env_var "SMTP_USERNAME"
check_env_var "SMTP_PASSWORD"
check_env_var "EMAIL_FROM"
check_env_var "NOTIFICATION_EMAIL_FROM"
check_env_var "NOTIFICATION_EMAIL_TO"

echo ""
echo "=================================="

# Count results
total=9
passed=$(printenv | grep -E "^(FLASK_ENV|PORT|SMTP_SERVER|SMTP_PORT|SMTP_USERNAME|SMTP_PASSWORD|EMAIL_FROM|NOTIFICATION_EMAIL_FROM|NOTIFICATION_EMAIL_TO)=" | wc -l)

echo ""
echo "📊 Results: $passed/$total variables set"

if [ $passed -eq $total ]; then
    echo -e "${GREEN}✅ All credentials properly configured!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some credentials missing!${NC}"
    echo -e "${YELLOW}⚠️  Check Dockerfile ENV statements or Dokploy environment variables${NC}"
    exit 1
fi
