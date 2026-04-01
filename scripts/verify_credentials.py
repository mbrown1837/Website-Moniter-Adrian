#!/usr/bin/env python3
"""
Credentials Verification Script
Verifies that credentials are properly loaded in the application
"""

import os
import sys

# Colors for terminal output
class Colors:
    GREEN = '\033[0;32m'
    RED = '\033[0;31m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    NC = '\033[0m'  # No Color

def check_env_var(var_name, mask_value=False):
    """Check if environment variable is set"""
    var_value = os.environ.get(var_name)
    
    if not var_value:
        print(f"{Colors.RED}❌ {var_name}: NOT SET{Colors.NC}")
        return False
    else:
        if mask_value:
            print(f"{Colors.GREEN}✅ {var_name}: ••••••••{Colors.NC}")
        else:
            print(f"{Colors.GREEN}✅ {var_name}: {var_value}{Colors.NC}")
        return True

def main():
    print("🔍 Verifying Credentials Setup...")
    print("=" * 50)
    print()
    
    # Define variables to check
    variables = [
        ("FLASK_ENV", False),
        ("PORT", False),
        ("SMTP_SERVER", False),
        ("SMTP_PORT", False),
        ("SMTP_USERNAME", False),
        ("SMTP_PASSWORD", True),  # Mask password
        ("EMAIL_FROM", False),
        ("NOTIFICATION_EMAIL_FROM", False),
        ("NOTIFICATION_EMAIL_TO", False),
    ]
    
    print("📋 Checking Environment Variables:")
    print("-" * 50)
    
    results = []
    for var_name, mask in variables:
        result = check_env_var(var_name, mask)
        results.append(result)
    
    print()
    print("=" * 50)
    
    # Summary
    total = len(variables)
    passed = sum(results)
    
    print()
    print(f"📊 Results: {passed}/{total} variables set")
    print()
    
    if passed == total:
        print(f"{Colors.GREEN}✅ All credentials properly configured!{Colors.NC}")
        print()
        print("🎉 Your application is ready to:")
        print("   • Send email notifications")
        print("   • Run scheduled checks")
        print("   • Monitor websites")
        return 0
    else:
        print(f"{Colors.RED}❌ Some credentials missing!{Colors.NC}")
        print()
        print(f"{Colors.YELLOW}⚠️  Troubleshooting:{Colors.NC}")
        print("   1. Check Dockerfile ENV statements")
        print("   2. Check Dokploy environment variables")
        print("   3. Verify .env.production file exists")
        print("   4. Rebuild Docker image if needed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
