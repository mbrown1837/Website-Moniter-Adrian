"""
Simplified email alerting system for website monitoring.
Uses plain HTML without complex CSS for better email client compatibility.
"""

import smtplib
import html
import os
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime
from src.config_loader import get_config
from src.logger_setup import setup_logging

logger = setup_logging()

# ── Consolidated success buffer ──────────────────────────────────────────────
# Clear sites are held here instead of sending one email per site.
# Call flush_success_buffer() once per scheduler cycle to drain the buffer
# and send a single consolidated "All Clear" email for all buffered sites.
_success_buffer: list = []          # list of {site_name, site_url, check_results, recipients, dashboard_url}
_success_buffer_lock = threading.Lock()
# ─────────────────────────────────────────────────────────────────────────────


def _detect_issues(check_results: dict) -> dict:
    """
    Analyze check results to detect any errors or issues.
    Returns a dict with:
      - has_issues (bool): True if any problem was found
      - issues (list): List of issue description strings
      - issue_counts (dict): Counts of each issue type
    """
    issues = []
    issue_counts = {}

    # 1. Broken links
    broken_links = check_results.get('broken_links', [])
    if len(broken_links) > 0:
        count = len(broken_links)
        issues.append(f"{count} broken link(s) found")
        issue_counts['broken_links'] = count

    # 2. SSL errors
    ssl_status = check_results.get('ssl_status') or check_results.get('ssl_result', {}).get('status', '')
    ssl_ok = check_results.get('ssl_result', {}).get('ssl_ok', True)
    if ssl_status and 'OK' not in str(ssl_status):
        issues.append(f"SSL issue: {ssl_status}")
        issue_counts['ssl_error'] = 1
    elif not ssl_ok:
        issues.append("SSL certificate issue detected")
        issue_counts['ssl_error'] = 1

    # 3. Blur issues
    blur_summary = check_results.get('blur_detection_summary', {})
    blurry_images = blur_summary.get('blurry_images', 0)
    if blurry_images > 0:
        issues.append(f"{blurry_images} blurry image(s) detected")
        issue_counts['blurry_images'] = blurry_images

    # 4. Performance issues (score < 50)
    perf_summary = check_results.get('performance_check', {}).get('performance_check_summary', {})
    avg_mobile = perf_summary.get('avg_mobile_score', 0)
    avg_desktop = perf_summary.get('avg_desktop_score', 0)
    pages_analyzed = perf_summary.get('pages_analyzed', 0)
    if pages_analyzed > 0 and (avg_mobile < 50 or avg_desktop < 50):
        issues.append(f"Performance issues: Mobile {avg_mobile}/100, Desktop {avg_desktop}/100")
        issue_counts['performance_low'] = 1

    # 5. Visual changes above threshold
    visual_diff = check_results.get('visual_diff_percent', 0)
    significant_change = check_results.get('significant_change_detected', False)
    if significant_change or visual_diff > 5.0:
        issues.append(f"Visual changes detected ({visual_diff:.1f}% difference)")
        issue_counts['visual_changes'] = 1

    # 6. Check-level errors
    if check_results.get('status') == 'Error' or check_results.get('status') == 'error':
        error_msg = check_results.get('error_message') or check_results.get('error', 'Unknown error')
        issues.append(f"Check error: {error_msg}")
        issue_counts['check_error'] = 1

    # 7. Missing meta tags
    missing_meta = check_results.get('missing_meta_tags', [])
    if len(missing_meta) > 0:
        issues.append(f"{len(missing_meta)} missing meta tag(s)")
        issue_counts['missing_meta'] = len(missing_meta)

    return {
        'has_issues': len(issues) > 0,
        'issues': issues,
        'issue_counts': issue_counts
    }


def _create_error_email_content(site_name: str, site_url: str, check_results: dict, issues_info: dict, dashboard_url: str) -> str:
    """
    Create HTML email content for error/issues found scenario.
    Red header with detailed issue listing.
    """
    site_id = check_results.get('site_id', check_results.get('website_id', ''))
    issues_html = ""
    for issue in issues_info['issues']:
        issues_html += f'<li style="padding: 8px 0; border-bottom: 1px solid #fde8e8;">{html.escape(issue)}</li>'

    # Build detailed sections for each issue type
    detail_sections = ""

    # Broken links detail
    broken_links = check_results.get('broken_links', [])
    if broken_links:
        links_list = broken_links[:10]
        rows = "".join([f"<tr><td style='padding: 8px; border-bottom: 1px solid #eee; font-size: 12px;'>{html.escape(str(l.get('url', '')))}</td><td style='padding: 8px; border-bottom: 1px solid #eee; color: #dc3545;'>{l.get('status_code', 'N/A')}</td></tr>" for l in links_list])
        more_text = f"<p style='font-size: 12px; color: #666;'>...and {len(broken_links) - 10} more. See dashboard for full list.</p>" if len(broken_links) > 10 else ""
        detail_sections += f"""
            <div style="background: #fff5f5; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #dc3545;">
                <h3 style="color: #dc3545; margin-top: 0;">🔗 Broken Links ({len(broken_links)})</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="background: #f1f1f1;"><th style="text-align: left; padding: 8px;">URL</th><th style="text-align: left; padding: 8px;">Status</th></tr>
                    {rows}
                </table>
                {more_text}
            </div>
        """

    # SSL detail
    ssl_status = check_results.get('ssl_status') or check_results.get('ssl_result', {}).get('status')
    if ssl_status and 'OK' not in str(ssl_status):
        detail_sections += f"""
            <div style="background: #fff5f5; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #dc3545;">
                <h3 style="color: #dc3545; margin-top: 0;">🔒 SSL Issue</h3>
                <p><strong>Status:</strong> {html.escape(str(ssl_status))}</p>
            </div>
        """

    # Blur detail
    blur_summary = check_results.get('blur_detection_summary', {})
    if blur_summary.get('blurry_images', 0) > 0:
        detail_sections += f"""
            <div style="background: #fff5f5; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #e67e22;">
                <h3 style="color: #e67e22; margin-top: 0;">🔍 Blurry Images ({blur_summary.get('blurry_images', 0)})</h3>
                <p><strong>Images Analyzed:</strong> {blur_summary.get('total_images_processed', 0)}</p>
                <p><strong>Blurry Images:</strong> {blur_summary.get('blurry_images', 0)}</p>
            </div>
        """

    # Performance detail
    perf_summary = check_results.get('performance_check', {}).get('performance_check_summary', {})
    if perf_summary.get('pages_analyzed', 0) > 0 and (perf_summary.get('avg_mobile_score', 100) < 50 or perf_summary.get('avg_desktop_score', 100) < 50):
        detail_sections += f"""
            <div style="background: #fff5f5; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #e67e22;">
                <h3 style="color: #e67e22; margin-top: 0;">⚡ Performance Issues</h3>
                <p><strong>Mobile Score:</strong> <span style="color: #dc3545; font-weight: bold;">{perf_summary.get('avg_mobile_score', 0)}/100</span></p>
                <p><strong>Desktop Score:</strong> <span style="color: {'#dc3545' if perf_summary.get('avg_desktop_score', 0) < 50 else '#28a745'}; font-weight: bold;">{perf_summary.get('avg_desktop_score', 0)}/100</span></p>
            </div>
        """

    # Visual changes detail
    visual_diff = check_results.get('visual_diff_percent', 0)
    if check_results.get('significant_change_detected') or visual_diff > 5.0:
        detail_sections += f"""
            <div style="background: #fff5f5; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #e67e22;">
                <h3 style="color: #e67e22; margin-top: 0;">📸 Visual Changes Detected</h3>
                <p><strong>Visual Difference:</strong> {visual_diff:.2f}%</p>
            </div>
        """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Issues Found - {html.escape(site_name)}</title>
    </head>
    <body style="font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5;">
        <div style="max-width: 800px; margin: 0 auto; background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">

            <!-- Red Header -->
            <div style="background: #dc3545; color: white; padding: 30px 20px; text-align: center;">
                <h1 style="margin: 0; font-size: 28px; font-weight: bold;">🚨 Issues Found</h1>
                <p style="margin: 8px 0 0 0; font-size: 16px; opacity: 0.9;">{html.escape(site_name)}</p>
            </div>

            <div style="padding: 30px;">
                <h2 style="color: #dc3545; border-bottom: 2px solid #dc3545; padding-bottom: 10px;">⚠️ Issues Detected</h2>
                <p>The following issues were found during the check of <strong><a href="{html.escape(site_url)}" style="color: #dc3545;">{html.escape(site_url)}</a></strong>:</p>
                <p><strong>Check Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>

                <ul style="background: #fff5f5; padding: 20px 20px 20px 40px; border-radius: 8px; border-left: 4px solid #dc3545; list-style-type: none; padding-left: 20px;">
                    {issues_html}
                </ul>

                {detail_sections}

                <!-- Quick Actions -->
                <h2 style="color: #333; border-bottom: 2px solid #dc3545; padding-bottom: 10px;">🔗 Quick Actions</h2>
                <div style="text-align: center; margin: 20px 0;">
                    <a href="{dashboard_url}/website/history/{site_id}" style="background: #dc3545; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 5px; display: inline-block; font-weight: bold;">View Details</a>
                    <a href="{dashboard_url}/website/{site_id}/summary" style="background: #4a90e2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 5px; display: inline-block; font-weight: bold;">View Summary</a>
                </div>

                <div style="background: #2c3e50; color: #ecf0f1; padding: 30px; text-align: center; margin-top: 30px; border-radius: 8px;">
                    <p style="margin: 0 0 10px 0;">This is an automated alert from your Website Monitoring System.</p>
                    <p style="margin: 0 0 15px 0;"><a href="{dashboard_url}" style="color: #3498db; text-decoration: none;">Visit Dashboard</a></p>
                    <hr style="border: none; border-top: 1px solid #34495e; margin: 15px 0;">
                    <p style="margin: 0; font-size: 12px; color: #bdc3c7;">Developed by Digital Clics - &copy; {datetime.now().year}</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """


def _create_error_text_content(site_name: str, site_url: str, check_results: dict, issues_info: dict, dashboard_url: str) -> str:
    """Plain text version of error/issues email."""
    site_id = check_results.get('site_id', check_results.get('website_id', ''))
    issues_text = "\n".join([f"  - {issue}" for issue in issues_info['issues']])

    return f"""🚨 ISSUES FOUND - {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}

ISSUES DETECTED:
================
{issues_text}

QUICK ACTIONS:
==============
- View Details: {dashboard_url}/website/history/{site_id}
- View Summary: {dashboard_url}/website/{site_id}/summary

This is an automated alert from your Website Monitoring System.
Visit Dashboard: {dashboard_url}
"""


def _create_success_email_content(site_name: str, site_url: str, check_results: dict, dashboard_url: str) -> str:
    """
    Create HTML email content for all-clear/success scenario.
    Green header with brief summary.
    """
    site_id = check_results.get('site_id', check_results.get('website_id', ''))

    # Gather brief stats
    pages = check_results.get('crawl_stats', {}).get('pages_crawled', 0)
    total_links = check_results.get('crawl_stats', {}).get('total_links', 0)
    images_analyzed = check_results.get('blur_detection_summary', {}).get('total_images_processed', 0)
    perf_summary = check_results.get('performance_check', {}).get('performance_check_summary', {})
    mobile_score = perf_summary.get('avg_mobile_score', 0)
    desktop_score = perf_summary.get('avg_desktop_score', 0)
    pages_perf = perf_summary.get('pages_analyzed', 0)

    # Build summary items
    summary_items = ""
    if pages > 0:
        summary_items += f'<div style="flex: 1; min-width: 120px; text-align: center; padding: 15px;"><div style="font-size: 24px; font-weight: bold; color: #28a745;">{pages}</div><div style="font-size: 11px; color: #999; text-transform: uppercase;">Pages Crawled</div></div>'
    if total_links > 0:
        summary_items += f'<div style="flex: 1; min-width: 120px; text-align: center; padding: 15px;"><div style="font-size: 24px; font-weight: bold; color: #28a745;">{total_links}</div><div style="font-size: 11px; color: #999; text-transform: uppercase;">Links OK</div></div>'
    if images_analyzed > 0:
        summary_items += f'<div style="flex: 1; min-width: 120px; text-align: center; padding: 15px;"><div style="font-size: 24px; font-weight: bold; color: #28a745;">{images_analyzed}</div><div style="font-size: 11px; color: #999; text-transform: uppercase;">Images Clear</div></div>'
    if pages_perf > 0:
        summary_items += f'<div style="flex: 1; min-width: 120px; text-align: center; padding: 15px;"><div style="font-size: 24px; font-weight: bold; color: #28a745;">{mobile_score}/100</div><div style="font-size: 11px; color: #999; text-transform: uppercase;">Performance</div></div>'

    ssl_status = check_results.get('ssl_status') or check_results.get('ssl_result', {}).get('status', '')
    ssl_section = ""
    if ssl_status and 'OK' in str(ssl_status):
        ssl_section = f"""
            <div style="background: #f0fff4; padding: 15px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #28a745;">
                <strong>🔒 SSL:</strong> {html.escape(str(ssl_status))}
            </div>
        """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>All Clear - {html.escape(site_name)}</title>
    </head>
    <body style="font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5;">
        <div style="max-width: 800px; margin: 0 auto; background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">

            <!-- Green Header -->
            <div style="background: #28a745; color: white; padding: 30px 20px; text-align: center;">
                <h1 style="margin: 0; font-size: 28px; font-weight: bold;">✅ All Checks Passed</h1>
                <p style="margin: 8px 0 0 0; font-size: 16px; opacity: 0.9;">{html.escape(site_name)}</p>
            </div>

            <div style="padding: 30px;">
                <h2 style="color: #28a745; border-bottom: 2px solid #28a745; padding-bottom: 10px;">Site Check Complete</h2>
                <p>All checks have been completed successfully for <strong><a href="{html.escape(site_url)}" style="color: #28a745;">{html.escape(site_url)}</a></strong>. No issues were found.</p>
                <p><strong>Check Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>

                <div style="display: flex; flex-wrap: wrap; margin: 20px -5px; background: #f0fff4; border-radius: 8px;">
                    {summary_items}
                </div>

                {ssl_section}

                <!-- Quick Actions -->
                <div style="text-align: center; margin: 20px 0;">
                    <a href="{dashboard_url}/website/{site_id}/summary" style="background: #28a745; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 5px; display: inline-block; font-weight: bold;">View Summary</a>
                </div>

                <div style="background: #2c3e50; color: #ecf0f1; padding: 30px; text-align: center; margin-top: 30px; border-radius: 8px;">
                    <p style="margin: 0 0 10px 0;">This is an automated report from your Website Monitoring System.</p>
                    <p style="margin: 0 0 15px 0;"><a href="{dashboard_url}" style="color: #3498db; text-decoration: none;">Visit Dashboard</a></p>
                    <hr style="border: none; border-top: 1px solid #34495e; margin: 15px 0;">
                    <p style="margin: 0; font-size: 12px; color: #bdc3c7;">Developed by Digital Clics - &copy; {datetime.now().year}</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """


def _create_success_text_content(site_name: str, site_url: str, check_results: dict, dashboard_url: str) -> str:
    """Plain text version of success/all-clear email."""
    site_id = check_results.get('site_id', check_results.get('website_id', ''))
    pages = check_results.get('crawl_stats', {}).get('pages_crawled', 0)
    images = check_results.get('blur_detection_summary', {}).get('total_images_processed', 0)
    perf = check_results.get('performance_check', {}).get('performance_check_summary', {})

    return f"""✅ ALL CHECKS PASSED - {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: All Clear - No issues found

SUMMARY:
========
- Pages Crawled: {pages}
- Broken Links: 0
- Blurry Images: 0
- Images Analyzed: {images}
{f'- Mobile Performance: {perf.get("avg_mobile_score", 0)}/100' if perf.get('pages_analyzed', 0) > 0 else ''}
{f'- Desktop Performance: {perf.get("avg_desktop_score", 0)}/100' if perf.get('pages_analyzed', 0) > 0 else ''}

QUICK ACTIONS:
==============
- View Summary: {dashboard_url}/website/{site_id}/summary

This is an automated report from your Website Monitoring System.
Visit Dashboard: {dashboard_url}
"""


def _determine_check_type(check_results: dict) -> str:
    """
    Determine what type of check was performed based on the results.
    Returns: 'manual_visual', 'manual_crawl', 'manual_blur', 'manual_performance', 
             'manual_baseline', 'manual_full', 'scheduled_full', 'scheduled_combined'
    """
    # Check if this is a baseline creation (but only if it's truly just a baseline creation)
    if check_results.get('status') == 'Baseline Created':
        # Check if this was a full check that also created baselines
        has_crawl = bool(check_results.get('crawl_stats', {}).get('pages_crawled', 0) > 0)
        has_blur = bool(check_results.get('blur_detection_summary', {}).get('total_images_processed', 0) > 0)
        has_performance = bool(check_results.get('performance_check', {}).get('performance_check_summary', {}).get('pages_analyzed', 0) > 0)
        
        # If it has other checks besides just baseline creation, it's a full check
        if has_crawl or has_blur or has_performance:
            is_manual = check_results.get('is_manual', False)
            return 'manual_full' if is_manual else 'scheduled_full'
        else:
            return 'manual_baseline'
    
    # Check if this is an error (like no baselines for visual check)
    if check_results.get('status') == 'error':
        return 'error'
    
    # Analyze what checks were actually performed
    has_crawl = bool(check_results.get('crawl_stats', {}).get('pages_crawled', 0) > 0)
    has_visual = bool(check_results.get('visual_baselines') or check_results.get('latest_snapshots') or check_results.get('all_baselines'))
    has_blur = bool(check_results.get('blur_detection_summary', {}).get('total_images_processed', 0) > 0)
    has_performance = bool(check_results.get('performance_check', {}).get('performance_check_summary', {}).get('pages_analyzed', 0) > 0)
    
    # Count how many check types were performed
    check_count = sum([has_crawl, has_visual, has_blur, has_performance])
    
    # Determine if this was a manual check or scheduled check
    is_manual = check_results.get('is_manual', False)
    
    if check_count == 1:
        # Single check type
        if has_crawl:
            return 'manual_crawl' if is_manual else 'scheduled_crawl'
        elif has_visual:
            return 'manual_visual' if is_manual else 'scheduled_visual'
        elif has_blur:
            return 'manual_blur' if is_manual else 'scheduled_blur'
        elif has_performance:
            return 'manual_performance' if is_manual else 'scheduled_performance'
    elif check_count > 1:
        # Multiple check types
        if is_manual:
            return 'manual_full'
        else:
            return 'scheduled_combined'
    else:
        # No specific checks detected, assume full check
        return 'manual_full' if is_manual else 'scheduled_full'

def _create_subject(site_name: str, check_type: str, is_change_report: bool, check_results: dict) -> str:
    """
    Create appropriate subject line based on check type and website name.
    """
    # Base subject with website name and timestamp to prevent threading
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
    base_subject = f"[{site_name}] [{timestamp}]"
    
    # Check type specific subjects
    if check_type == 'manual_visual':
        if is_change_report:
            return f"{base_subject} 🔍 Visual Changes Detected - Manual Check"
        else:
            return f"{base_subject} 📸 Visual Check Complete - Manual Check"
    
    elif check_type == 'manual_crawl':
        broken_links = len(check_results.get('broken_links', []))
        if broken_links > 0:
            return f"{base_subject} 🚨 {broken_links} Broken Links Found - Manual Crawl Check"
        else:
            return f"{base_subject} ✅ Crawl Check Complete - Manual Check"
    
    elif check_type == 'manual_blur':
        blur_issues = check_results.get('blur_detection_summary', {}).get('blurry_images', 0)
        if blur_issues > 0:
            return f"{base_subject} 🔍 {blur_issues} Blurry Images Found - Manual Blur Check"
        else:
            return f"{base_subject} 📸 Blur Check Complete - Manual Check"
    
    elif check_type == 'manual_performance':
        avg_score = check_results.get('performance_check', {}).get('performance_check_summary', {}).get('avg_mobile_score', 0)
        if avg_score < 50:
            return f"{base_subject} ⚡ Performance Issues Detected (Score: {avg_score}/100) - Manual Check"
        else:
            return f"{base_subject} ⚡ Performance Check Complete (Score: {avg_score}/100) - Manual Check"
    
    elif check_type == 'manual_baseline':
        return f"{base_subject} 📸 Baseline Created Successfully - Manual Check"
    
    elif check_type == 'manual_full':
        if is_change_report:
            return f"{base_subject} 🚨 Issues Detected - Full Manual Check"
        else:
            return f"{base_subject} ✅ Full Check Complete - Manual Check"
    
    elif check_type == 'scheduled_full':
        if is_change_report:
            return f"{base_subject} 🚨 Issues Detected - Scheduled Full Check"
        else:
            return f"{base_subject} ✅ Scheduled Check Complete"
    
    elif check_type == 'scheduled_combined':
        if is_change_report:
            return f"{base_subject} 🚨 Issues Detected - Scheduled Combined Check"
        else:
            return f"{base_subject} ✅ Scheduled Combined Check Complete"
    
    elif check_type == 'error':
        error_msg = check_results.get('error', 'Unknown error')
        return f"{base_subject} ❌ Check Failed: {error_msg}"
    
    else:
        # Fallback
        if is_change_report:
            return f"{base_subject} 🚨 Changes Detected - Website Check"
        else:
            return f"{base_subject} ✅ Website Check Complete"

def get_config_dynamic():
    """Get config dynamically to ensure environment variables are loaded."""
    from src.config_loader import get_config_path_for_environment
    config_path = get_config_path_for_environment()
    logger.info(f"Loading config from: {config_path}")
    config = get_config(config_path=config_path)
    logger.info(f"Config loaded - keys: {list(config.keys()) if config else 'None'}")
    return config

def _create_email_content(site_name: str, site_url: str, check_type: str, check_results: dict, dashboard_url: str) -> str:
    """
    Create check-type specific email content.
    """
    # Determine header color and icon based on check type
    if check_type.startswith('manual_'):
        header_color = '#28a745'  # Green for manual checks
        header_icon = '🔧'
        check_type_text = 'Manual Check'
    elif check_type.startswith('scheduled_'):
        header_color = '#4a90e2'  # Blue for scheduled checks
        header_icon = '⏰'
        check_type_text = 'Scheduled Check'
    elif check_type == 'error':
        header_color = '#dc3545'  # Red for errors
        header_icon = '❌'
        check_type_text = 'Check Failed'
    else:
        header_color = '#6c757d'  # Gray for unknown
        header_icon = '📊'
        check_type_text = 'Website Check'
    
    # Create check-specific content sections
    content_sections = _create_content_sections(check_type, check_results)
    
    # Create metrics section
    metrics_section = _create_metrics_section(check_type, check_results)
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{check_type_text} - {site_name}</title>
    </head>
    <body style="font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5;">
        <div style="max-width: 800px; margin: 0 auto; background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
            
            <!-- Header -->
            <div style="background: {header_color}; color: white; padding: 30px 20px; text-align: center;">
                <h1 style="margin: 0; font-size: 28px; font-weight: bold;">{header_icon} {check_type_text}</h1>
                <p style="margin: 8px 0 0 0; font-size: 16px; opacity: 0.9;">{html.escape(site_name)}</p>
            </div>
            
            <!-- Content -->
            <div style="padding: 30px;">
                
                <!-- Check Summary -->
                <h2 style="color: #333; border-bottom: 2px solid {header_color}; padding-bottom: 10px;">📊 Check Summary</h2>
                <p>A {check_type_text.lower()} has been completed for <strong><a href="{html.escape(site_url)}" style="color: {header_color};">{html.escape(site_url)}</a></strong></p>
                <p><strong>Check Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
                <p><strong>Status:</strong> {check_results.get('status', 'Completed')}</p>
                
                {metrics_section}
                
                {content_sections}
                
                <!-- Quick Actions -->
                <h2 style="color: #333; border-bottom: 2px solid {header_color}; padding-bottom: 10px;">🔗 Quick Actions</h2>
                <div style="text-align: center; margin: 20px 0;">
                    <a href="{dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}" style="background: #28a745; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 5px; display: inline-block; font-weight: bold;">View History</a>
                    <a href="{dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary" style="background: #4a90e2; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 5px; display: inline-block; font-weight: bold;">View Website Summary</a>
                    <a href="{dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler" style="background: #17a2b8; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 5px; display: inline-block; font-weight: bold;">View Crawler Results</a>
                </div>

                <!-- Footer -->
                <div style="background: #2c3e50; color: #ecf0f1; padding: 30px; text-align: center; margin-top: 30px; border-radius: 8px;">
                    <p style="margin: 0 0 10px 0;">This is an automated report from your Website Monitoring System.</p>
                    <p style="margin: 0 0 15px 0;"><a href="{dashboard_url}" style="color: #3498db; text-decoration: none;">Visit Dashboard</a> | <a href="{dashboard_url}/settings" style="color: #3498db; text-decoration: none;">Settings</a></p>
                    <hr style="border: none; border-top: 1px solid #34495e; margin: 15px 0;">
                    <p style="margin: 0; font-size: 12px; color: #bdc3c7;">Developed by Digital Clics - © {datetime.now().year}</p>
                </div>
                
            </div>
        </div>
    </body>
    </html>
    """

def _create_metrics_section(check_type: str, check_results: dict) -> str:
    """
    Create metrics section with a cleaner, horizontal layout.
    """
    # Extract common stats
    pages = check_results.get('crawl_stats', {}).get('pages_crawled', 0)
    broken = len(check_results.get('broken_links', []))
    blurry = check_results.get('blur_detection_summary', {}).get('blurry_images', 0)
    diff = check_results.get('visual_diff_percent', 0)
    
    stats = [
        ("Pages", pages, "#4a90e2"),
        ("Broken", broken, "#dc3545" if broken > 0 else "#28a745"),
        ("Blur", blurry, "#17a2b8" if blurry > 0 else "#28a745"),
        ("Visual Diff", f"{diff:.1f}%", "#dc3545" if diff > 5 else "#28a745")
    ]
    
    metrics_html = ""
    for label, value, color in stats:
        metrics_html += f"""
            <div style="flex: 1; min-width: 100px; background: #fff; border: 1px solid #eee; padding: 15px; border-radius: 8px; text-align: center; margin: 5px;">
                <div style="font-size: 20px; font-weight: bold; color: {color};">{value}</div>
                <div style="font-size: 11px; color: #999; text-transform: uppercase; margin-top: 5px;">{label}</div>
            </div>
        """
    
    return f"""
        <div style="display: flex; flex-wrap: wrap; margin: 20px -5px;">
            {metrics_html}
        </div>
    """


def _create_content_sections(check_type: str, check_results: dict) -> str:
    """
    Create detailed content sections based on check type.
    """
    sections = []
    
    # 1. SSL Status (if available)
    ssl_status = check_results.get('ssl_status') or check_results.get('ssl_result', {}).get('status')
    if ssl_status:
        color = "#28a745" if "OK" in ssl_status else "#dc3545"
        sections.append(f"""
            <div style="background: #f8f9fa; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid {color};">
                <h3 style="color: {color}; margin-top: 0;">🔒 SSL Certificate Status</h3>
                <p style="font-size: 18px; font-weight: bold;">{ssl_status}</p>
            </div>
        """)

    if check_type == 'manual_visual':
        sections.append(f"""
                <!-- Visual Check Details -->
                <h2 style="color: #333; border-bottom: 2px solid #28a745; padding-bottom: 10px;">🔍 Visual Check Details</h2>
                <div style="background: #f8f9fa; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #28a745;">
                    <h3 style="color: #28a745; margin-top: 0;">📸 Visual Comparison Results</h3>
                    <p><strong>Snapshots Captured:</strong> {len(check_results.get('visual_baselines', []) or check_results.get('latest_snapshots', {}) or check_results.get('all_baselines', {}))}</p>
                    <p><strong>Visual Changes Detected:</strong> {'Yes' if check_results.get('significant_change_detected', False) else 'No'}</p>
                    {f'<p><strong>Visual Difference Score:</strong> {check_results.get("visual_diff_percent", 0):.2f}%</p>' if check_results.get('visual_diff_percent') else ''}
                </div>
        """)
    
    elif check_type == 'manual_crawl':
        broken_links = check_results.get('broken_links', [])
        sections.append(_create_crawl_section(check_results, broken_links))
    
    elif check_type == 'manual_blur':
        sections.append(f"""
                <!-- Blur Check Details -->
                <h2 style="color: #333; border-bottom: 2px solid #17a2b8; padding-bottom: 10px;">🔍 Blur Check Details</h2>
                <div style="background: #f8f9fa; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #17a2b8;">
                    <h3 style="color: #17a2b8; margin-top: 0;">🔍 Blur Detection Results</h3>
                    <p><strong>Images Analyzed:</strong> {check_results.get('blur_detection_summary', {}).get('total_images_processed', 0)}</p>
                    <p><strong>Blur Issues Found:</strong> {check_results.get('blur_detection_summary', {}).get('blurry_images', 0)}</p>
                </div>
        """)
    
    elif check_type == 'manual_performance':
        sections.append(_create_performance_section(check_results))
    
    elif check_type == 'error':
        error_msg = check_results.get('error', 'Unknown error')
        sections.append(f"""
                <div style="background: #fff5f5; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #dc3545;">
                    <h3 style="color: #dc3545; margin-top: 0;">❌ Check Failed</h3>
                    <p><strong>Error Message:</strong> {error_msg}</p>
                </div>
        """)
    
    else:
        # Full check - add all relevant sections
        broken_links = check_results.get('broken_links', [])
        sections.append(_create_crawl_section(check_results, broken_links))
        
        # Visual Summary
        sections.append(f"""
            <div style="background: #f8f9fa; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #28a745;">
                <h3 style="color: #28a745; margin-top: 0;">📸 Visual Summary</h3>
                <p><strong>Difference:</strong> {check_results.get('visual_diff_percent', 0):.2f}%</p>
                <p><strong>Status:</strong> {'⚠️ Changes Detected' if check_results.get('significant_change_detected') else '✅ No significant changes'}</p>
            </div>
        """)
        
        sections.append(_create_performance_section(check_results))

    return "\n".join(sections)

def _create_crawl_section(check_results, broken_links):
    links_html = ""
    if broken_links:
        links_list = broken_links[:10]  # Limit to 10
        rows = "".join([f"<tr><td style='padding: 8px; border-bottom: 1px solid #eee; font-size: 12px;'>{l.get('url')}</td><td style='padding: 8px; border-bottom: 1px solid #eee; color: #dc3545;'>{l.get('status_code')}</td></tr>" for l in links_list])
        links_html = f"""
            <h4 style="margin-bottom: 5px; color: #dc3545;">🚨 Broken Links (Top 10)</h4>
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 10px;">
                <tr style="background: #f1f1f1;"><th style="text-align: left; padding: 8px;">URL</th><th style="text-align: left; padding: 8px;">Status</th></tr>
                {rows}
            </table>
            {f"<p style='font-size: 12px; color: #666;'>...and {len(broken_links) - 10} more. See dashboard for full list.</p>" if len(broken_links) > 10 else ""}
        """
    
    return f"""
        <div style="background: #f8f9fa; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #4a90e2;">
            <h3 style="color: #4a90e2; margin-top: 0;">🌐 Crawl Results</h3>
            <p><strong>Pages Crawled:</strong> {check_results.get('crawl_stats', {}).get('pages_crawled', 0)}</p>
            {links_html}
        </div>
    """

def _create_performance_section(check_results):
    perf = check_results.get('performance_check', {}).get('performance_check_summary', {})
    if not perf: return ""
    return f"""
        <div style="background: #f8f9fa; padding: 20px; margin: 15px 0; border-radius: 8px; border-left: 4px solid #6f42c1;">
            <h3 style="color: #6f42c1; margin-top: 0;">⚡ Performance Analysis</h3>
            <p><strong>Mobile Score:</strong> <span style="color: {'#dc3545' if perf.get('avg_mobile_score', 0) < 50 else '#28a745'}; font-weight: bold;">{perf.get('avg_mobile_score', 0)}/100</span></p>
            <p><strong>Desktop Score:</strong> <span style="color: {'#dc3545' if perf.get('avg_desktop_score', 0) < 50 else '#28a745'}; font-weight: bold;">{perf.get('avg_desktop_score', 0)}/100</span></p>
        </div>
    """

def _create_text_content(site_name: str, site_url: str, check_type: str, check_results: dict, dashboard_url: str) -> str:
    """
    Create check-type specific text email content.
    """
    # Determine check type text
    if check_type.startswith('manual_'):
        check_type_text = 'Manual Check'
    elif check_type.startswith('scheduled_'):
        check_type_text = 'Scheduled Check'
    elif check_type == 'error':
        check_type_text = 'Check Failed'
    else:
        check_type_text = 'Website Check'
    
    # Create check-specific content
    if check_type == 'manual_visual':
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: {check_results.get('status', 'Completed')}

📸 VISUAL CHECK RESULTS:
=======================
- Snapshots Captured: {len(check_results.get('visual_baselines', []) or check_results.get('latest_snapshots', {}) or check_results.get('all_baselines', {}))}
- Visual Changes Detected: {'Yes' if check_results.get('significant_change_detected', False) else 'No'}
{f'- Visual Difference Score: {check_results.get("visual_diff_percent", 0):.2f}%' if check_results.get('visual_diff_percent') else ''}
{f'- Baseline Comparison: {"Completed" if check_results.get("baseline_comparison_completed", False) else ("No baseline available" if not check_results.get("visual_baselines") and not check_results.get("all_baselines") else "Comparison attempted")}'}

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
        """
    
    elif check_type == 'manual_crawl':
        broken_links = len(check_results.get('broken_links', []))
        missing_meta = len(check_results.get('missing_meta_tags', []))
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: {check_results.get('status', 'Completed')}

🌐 CRAWL CHECK RESULTS:
=======================
- Pages Crawled: {check_results.get('crawl_stats', {}).get('pages_crawled', 0)}
- Total Links Found: {check_results.get('crawl_stats', {}).get('total_links', 0)}
- Total Images Found: {check_results.get('crawl_stats', {}).get('total_images', 0)}
- Sitemap Found: {'Yes' if check_results.get('crawl_stats', {}).get('sitemap_found', False) else 'No'}
{f'- Broken Links: {broken_links} found' if broken_links > 0 else ''}
{f'- Missing Meta Tags: {missing_meta} found' if missing_meta > 0 else ''}

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
        """
    
    elif check_type == 'manual_blur':
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: {check_results.get('status', 'Completed')}

🔍 BLUR DETECTION RESULTS:
==========================
- Images Analyzed: {check_results.get('blur_detection_summary', {}).get('total_images_processed', 0)}
- Blur Issues Found: {check_results.get('blur_detection_summary', {}).get('blurry_images', 0)}
{f'- Blur Percentage: {check_results.get("blur_detection_summary", {}).get("blur_percentage", 0)}%' if check_results.get('blur_detection_summary', {}).get('blur_percentage') else ''}
{f'- Total Images Found: {check_results.get("blur_detection_summary", {}).get("total_images_found", 0)}' if check_results.get('blur_detection_summary', {}).get('total_images_found') else ''}

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
        """
    
    elif check_type == 'manual_performance':
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: {check_results.get('status', 'Completed')}

⚡ PERFORMANCE CHECK RESULTS:
=============================
- Pages Checked: {check_results.get('performance_check', {}).get('performance_check_summary', {}).get('pages_analyzed', 0)}
{f'- Average Mobile Score: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("avg_mobile_score", 0)}/100' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('avg_mobile_score') else ''}
{f'- Average Desktop Score: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("avg_desktop_score", 0)}/100' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('avg_desktop_score') else ''}
{f'- Slowest Page: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("slowest_page", "N/A")}' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('slowest_page') else ''}
{f'- Performance Issues: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("total_issues", 0)} found' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('total_issues', 0) > 0 else ''}

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
        """
    
    elif check_type == 'manual_baseline':
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: {check_results.get('status', 'Completed')}

📸 BASELINE CREATION RESULTS:
=============================
- Baselines Created: {len(check_results.get('visual_baselines', []) or check_results.get('latest_snapshots', {}) or check_results.get('all_baselines', {}))}
- Status: ✅ Successfully completed
- Next Steps: You can now run visual checks to compare against these baselines.

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
        """
    
    elif check_type == 'error':
        error_msg = check_results.get('error', 'Unknown error')
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: Failed

❌ ERROR DETAILS:
=================
- Error Message: {error_msg}
- Status: Failed
- Recommendation: Please check the website configuration and try again.

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
        """
    
    else:
        # Full check or combined check - show all results
        return f"""
{check_type_text} Report for {site_name}
========================================

Website: {site_url}
Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
Status: {check_results.get('status', 'Completed')}

CHECK RESULTS SUMMARY:
======================
- Pages Crawled: {check_results.get('crawl_stats', {}).get('pages_crawled', 0)}
- Broken Links: {len(check_results.get('broken_links', []))}
- Missing Meta Tags: {len(check_results.get('missing_meta_tags', []))}
- Visual Snapshots: {len(check_results.get('visual_baselines', []) or check_results.get('latest_snapshots', {}) or check_results.get('all_baselines', {}))}
- Blur Issues: {check_results.get('blur_detection_summary', {}).get('blurry_images', 0)}
- Performance Checks: {check_results.get('performance_check', {}).get('performance_check_summary', {}).get('pages_analyzed', 0)}

DETAILED CHECK RESULTS:
=======================

🌐 CRAWL CHECK RESULTS:
- Pages Crawled: {check_results.get('crawl_stats', {}).get('pages_crawled', 0)}
- Total Links Found: {check_results.get('crawl_stats', {}).get('total_links', 0)}
- Total Images Found: {check_results.get('crawl_stats', {}).get('total_images', 0)}
- Sitemap Found: {'Yes' if check_results.get('crawl_stats', {}).get('sitemap_found', False) else 'No'}
{f'- Broken Links: {len(check_results.get("broken_links", []))} found' if len(check_results.get('broken_links', [])) > 0 else ''}
{f'- Missing Meta Tags: {len(check_results.get("missing_meta_tags", []))} found' if len(check_results.get('missing_meta_tags', [])) > 0 else ''}

📸 VISUAL CHECK RESULTS:
- Snapshots Captured: {len(check_results.get('visual_baselines', []) or check_results.get('latest_snapshots', {}) or check_results.get('all_baselines', {}))}
- Visual Changes Detected: {'Yes' if check_results.get('significant_change_detected', False) else 'No'}
{f'- Visual Difference Score: {check_results.get("visual_diff_percent", 0):.2f}%' if check_results.get('visual_diff_percent') else ''}
{f'- Baseline Comparison: {"Completed" if check_results.get("baseline_comparison_completed", False) else ("No baseline available" if not check_results.get("visual_baselines") and not check_results.get("all_baselines") else "Comparison attempted")}'}

🔍 BLUR DETECTION RESULTS:
- Images Analyzed: {check_results.get('blur_detection_summary', {}).get('total_images_processed', 0)}
- Blur Issues Found: {check_results.get('blur_detection_summary', {}).get('blurry_images', 0)}
{f'- Blur Percentage: {check_results.get("blur_detection_summary", {}).get("blur_percentage", 0)}%' if check_results.get('blur_detection_summary', {}).get('blur_percentage') else ''}
{f'- Total Images Found: {check_results.get("blur_detection_summary", {}).get("total_images_found", 0)}' if check_results.get('blur_detection_summary', {}).get('total_images_found') else ''}

⚡ PERFORMANCE CHECK RESULTS:
- Pages Checked: {check_results.get('performance_check', {}).get('performance_check_summary', {}).get('pages_analyzed', 0)}
{f'- Average Mobile Score: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("avg_mobile_score", 0)}/100' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('avg_mobile_score') else ''}
{f'- Average Desktop Score: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("avg_desktop_score", 0)}/100' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('avg_desktop_score') else ''}
{f'- Slowest Page: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("slowest_page", "N/A")}' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('slowest_page') else ''}
{f'- Performance Issues: {check_results.get("performance_check", {}).get("performance_check_summary", {}).get("total_issues", 0)} found' if check_results.get('performance_check', {}).get('performance_check_summary', {}).get('total_issues', 0) > 0 else ''}

QUICK ACTIONS:
==============
- View History: {dashboard_url}/website/history/{check_results.get('site_id', check_results.get('website_id'))}
- View Website Summary: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/summary
- View Crawler Results: {dashboard_url}/website/{check_results.get('site_id', check_results.get('website_id'))}/crawler

This is an automated report from your Website Monitoring System.

Visit Dashboard: {dashboard_url}
    """

def _get_dashboard_url(config: dict) -> str:
    """Get the dashboard URL from environment or config with proper fallbacks."""
    dashboard_url = os.environ.get('DASHBOARD_URL') or config.get('dashboard_url', 'http://localhost:5001')
    if dashboard_url and '${DASHBOARD_URL:-' in dashboard_url:
        fallback_url = dashboard_url.split(':-')[1].rstrip('}')
        dashboard_url = os.environ.get('DASHBOARD_URL', fallback_url)
    if not dashboard_url or dashboard_url == 'http://localhost:5001':
        logger.warning("No valid DASHBOARD_URL environment variable set. Using localhost fallback.")
        dashboard_url = 'http://localhost:5001'
    return dashboard_url


def _get_recipients(website: dict, config: dict) -> list:
    """Get email recipients from website config or defaults."""
    recipient_emails = website.get('notification_emails', [])
    target_recipients = recipient_emails if recipient_emails else []
    if not target_recipients:
        default_email = config.get('default_notification_email')
        if default_email:
            target_recipients = [default_email]
        else:
            return []
    return target_recipients


def send_report(website: dict, check_results: dict):
    """
    Smart email report:
    - ERROR sites  → immediate individual email (red, detailed) per site
    - SUCCESS sites → buffered; call flush_success_buffer() at end of cycle
                      to send ONE consolidated "All Clear" email listing all
                      healthy sites.  If email_on_success=false, buffer is
                      silently discarded on flush.
    """
    logger.info(f"EMAIL DEBUG - send_report called for {website.get('name', 'N/A')}")

    site_name = website.get('name', 'N/A')
    site_url  = website.get('url', 'N/A')

    logger.info(f"EMAIL DEBUG - Site: {site_name}")
    logger.info(f"EMAIL DEBUG - Check results keys: {list(check_results.keys())}")

    config          = get_config_dynamic()
    dashboard_url   = _get_dashboard_url(config)
    target_recipients = _get_recipients(website, config)

    if not target_recipients:
        logger.warning(f"No recipient emails configured for {site_name} and no default email set")
        return False

    # Detect issues
    issues_info = _detect_issues(check_results)

    if issues_info['has_issues']:
        # ── ERROR: send immediately, one email per site ──────────────────
        issue_count = sum(issues_info['issue_counts'].values())
        timestamp   = datetime.now().strftime('%Y-%m-%d %H:%M')
        subject     = f"[{site_name}] [{timestamp}] 🚨 {issue_count} Issue(s) Found - Immediate Attention Required"
        html_body   = _create_error_email_content(site_name, site_url, check_results, issues_info, dashboard_url)
        text_body   = _create_error_text_content(site_name, site_url, check_results, issues_info, dashboard_url)
        logger.info(f"Sending ERROR email for {site_name} - {len(issues_info['issues'])} issues detected")
        try:
            result = send_email_alert(subject, html_body, text_body, target_recipients)
            logger.debug(f"EMAIL DEBUG - Error email result: {result}")
            return result
        except Exception as e:
            logger.error(f"Failed to send error email for {site_name}: {e}")
            return False
    else:
        # ── SUCCESS: add to buffer, do NOT send yet ──────────────────────
        email_on_success = config.get('email_on_success', True)
        if not email_on_success:
            logger.info(f"Success email suppressed for {site_name} (email_on_success=false)")
            return True

        with _success_buffer_lock:
            _success_buffer.append({
                'site_name':    site_name,
                'site_url':     site_url,
                'check_results': check_results,
                'recipients':   target_recipients,
                'dashboard_url': dashboard_url,
            })
        logger.info(f"SUCCESS buffered for {site_name} - will be included in consolidated email")
        return True


def flush_success_buffer():
    """
    Send ONE consolidated 'All Clear' email for every site that was buffered
    as healthy during this scheduler cycle, then clear the buffer.

    Call this once after all per-site checks in a cycle are done.
    Returns True if email was sent (or buffer was empty), False on send error.
    """
    with _success_buffer_lock:
        if not _success_buffer:
            logger.info("flush_success_buffer: buffer empty, nothing to send")
            return True

        sites = list(_success_buffer)
        _success_buffer.clear()

    logger.info(f"flush_success_buffer: sending consolidated email for {len(sites)} healthy site(s)")

    # Collect all unique recipients across buffered sites
    all_recipients: list = []
    for entry in sites:
        for r in entry['recipients']:
            if r not in all_recipients:
                all_recipients.append(r)

    if not all_recipients:
        logger.warning("flush_success_buffer: no recipients found in buffer")
        return False

    # Use dashboard_url from first entry (same config for all)
    dashboard_url = sites[0]['dashboard_url']
    timestamp     = datetime.now().strftime('%Y-%m-%d %H:%M')

    subject = f"[{timestamp}] ✅ All Clear — {len(sites)} Site(s) Healthy"

    html_body = _create_consolidated_success_html(sites, dashboard_url, timestamp)
    text_body = _create_consolidated_success_text(sites, dashboard_url, timestamp)

    try:
        result = send_email_alert(subject, html_body, text_body, all_recipients)
        logger.info(f"flush_success_buffer: consolidated email sent → {result}")
        return result
    except Exception as e:
        logger.error(f"flush_success_buffer: failed to send consolidated email: {e}")
        return False


def _create_consolidated_success_html(sites: list, dashboard_url: str, timestamp: str) -> str:
    """HTML body for the consolidated all-clear email."""
    rows_html = ""
    for entry in sites:
        name = html.escape(entry['site_name'])
        url  = html.escape(entry['site_url'])
        cr   = entry['check_results']
        pages   = cr.get('crawl_stats', {}).get('pages_crawled', '—')
        links   = cr.get('crawl_stats', {}).get('total_links', '—')
        images  = cr.get('blur_detection_summary', {}).get('total_images_processed', '—')
        perf    = cr.get('performance_check', {}).get('performance_check_summary', {})
        mobile  = perf.get('avg_mobile_score', '—') if perf.get('pages_analyzed', 0) > 0 else '—'
        rows_html += f"""
        <tr>
          <td style="padding:10px 12px; border-bottom:1px solid #e9f5e9; font-weight:600; color:#155724;">
            <a href="{url}" style="color:#155724; text-decoration:none;">{name}</a>
          </td>
          <td style="padding:10px 12px; border-bottom:1px solid #e9f5e9; color:#155724; text-align:center;">{pages}</td>
          <td style="padding:10px 12px; border-bottom:1px solid #e9f5e9; color:#155724; text-align:center;">0</td>
          <td style="padding:10px 12px; border-bottom:1px solid #e9f5e9; color:#155724; text-align:center;">{images}</td>
          <td style="padding:10px 12px; border-bottom:1px solid #e9f5e9; color:#155724; text-align:center;">{mobile}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>All Clear — {len(sites)} Site(s) Healthy</title>
</head>
<body style="font-family: Arial, sans-serif; margin:0; padding:20px; background-color:#f5f5f5;">
  <div style="max-width:820px; margin:0 auto; background:#fff; border-radius:8px;
              box-shadow:0 2px 10px rgba(0,0,0,0.1); overflow:hidden;">

    <!-- Green Header -->
    <div style="background:#28a745; color:#fff; padding:30px 20px; text-align:center;">
      <h1 style="margin:0; font-size:28px; font-weight:bold;">✅ All Clear</h1>
      <p style="margin:8px 0 0; font-size:16px; opacity:0.9;">
        {len(sites)} site(s) passed all checks &nbsp;·&nbsp; {html.escape(timestamp)}
      </p>
    </div>

    <div style="padding:30px;">
      <p style="color:#555;">No issues were found on any of the sites below during this check cycle.</p>

      <!-- Sites table -->
      <table style="width:100%; border-collapse:collapse; margin-top:20px;">
        <thead>
          <tr style="background:#d4edda;">
            <th style="padding:10px 12px; text-align:left; color:#155724;">Site</th>
            <th style="padding:10px 12px; text-align:center; color:#155724;">Pages</th>
            <th style="padding:10px 12px; text-align:center; color:#155724;">Broken Links</th>
            <th style="padding:10px 12px; text-align:center; color:#155724;">Images</th>
            <th style="padding:10px 12px; text-align:center; color:#155724;">Perf (Mobile)</th>
          </tr>
        </thead>
        <tbody>
          {rows_html}
        </tbody>
      </table>

      <!-- Dashboard link -->
      <div style="text-align:center; margin:30px 0 10px;">
        <a href="{html.escape(dashboard_url)}"
           style="background:#28a745; color:#fff; padding:12px 28px; text-decoration:none;
                  border-radius:6px; font-weight:bold;">Visit Dashboard</a>
      </div>

      <!-- Footer -->
      <div style="background:#2c3e50; color:#ecf0f1; padding:20px; text-align:center;
                  margin-top:20px; border-radius:8px;">
        <p style="margin:0 0 8px;">Automated report — Website Monitoring System</p>
        <p style="margin:0; font-size:12px; color:#bdc3c7;">
          Developed by Digital Clics &nbsp;·&nbsp; &copy; {datetime.now().year}
        </p>
      </div>
    </div>
  </div>
</body>
</html>"""


def _create_consolidated_success_text(sites: list, dashboard_url: str, timestamp: str) -> str:
    """Plain-text body for the consolidated all-clear email."""
    lines = [
        f"✅ ALL CLEAR — {len(sites)} Site(s) Healthy",
        "=" * 50,
        f"Check Time: {timestamp}",
        "No issues were found on any monitored site.",
        "",
        "SITES:",
        "-" * 50,
    ]
    for entry in sites:
        cr    = entry['check_results']
        pages = cr.get('crawl_stats', {}).get('pages_crawled', '—')
        lines.append(f"  ✅ {entry['site_name']}  ({entry['site_url']})")
        lines.append(f"     Pages: {pages}  |  Broken Links: 0  |  Blurry Images: 0")
    lines += [
        "",
        f"Dashboard: {dashboard_url}",
        "",
        "Automated report — Website Monitoring System",
    ]
    return "\n".join(lines)


def send_report_legacy(website: dict, check_results: dict):
    """
    Legacy email report function - sends detailed per-check-type emails.
    Kept for backward compatibility. Use send_report() for smart error/success emails.
    """
    logger.info(f"EMAIL DEBUG - send_report_legacy called for {website.get('name', 'N/A')}")
    
    site_name = website.get('name', 'N/A')
    site_url = website.get('url', 'N/A')
    
    config = get_config_dynamic()
    dashboard_url = _get_dashboard_url(config)
    target_recipients = _get_recipients(website, config)
    
    if not target_recipients:
        logger.warning(f"No recipient emails configured for {site_name} and no default email set")
        return False

    check_type = _determine_check_type(check_results)
    is_change_report = check_results.get('significant_change_detected', False)
    subject = _create_subject(site_name, check_type, is_change_report, check_results)
    html_body = _create_email_content(site_name, site_url, check_type, check_results, dashboard_url)
    text_body = _create_text_content(site_name, site_url, check_type, check_results, dashboard_url)

    try:
        result = send_email_alert(subject, html_body, text_body, target_recipients)
        return result
    except Exception as e:
        logger.error(f"Failed to send legacy email report for {site_name}: {e}")
        return False

def send_email_alert(subject: str, body_html: str, body_text: str = None, recipient_emails: list = None, attachments: list = None):
    """
    Sends an email alert using SMTP settings from the configuration.
    Simplified version for better reliability.
    """
    logger.debug(f"EMAIL DEBUG - send_email_alert called with subject: {subject}")
    logger.debug(f"EMAIL DEBUG - Recipients: {recipient_emails}")
    
    try:
        config = get_config_dynamic()
        logger.debug(f"EMAIL DEBUG - Config loaded: {bool(config)}")
        
        # Get email configuration with environment variable overrides
        smtp_server = os.environ.get('SMTP_SERVER') or config.get('smtp_server')
        smtp_port = int(os.environ.get('SMTP_PORT', config.get('smtp_port', 587)))
        smtp_username = os.environ.get('SMTP_USERNAME') or config.get('smtp_username')
        smtp_password = os.environ.get('SMTP_PASSWORD') or config.get('smtp_password')
        from_email = os.environ.get('NOTIFICATION_EMAIL_FROM') or config.get('notification_email_from')
        use_tls = os.environ.get('SMTP_USE_TLS', str(config.get('smtp_use_tls', True))).lower() == 'true'
        use_ssl = os.environ.get('SMTP_USE_SSL', str(config.get('smtp_use_ssl', False))).lower() == 'true'
        
        # Log the SMTP configuration being used
        logger.debug(f"EMAIL DEBUG - SMTP Server: {smtp_server}:{smtp_port}")
        logger.debug(f"EMAIL DEBUG - SMTP Auth: {smtp_username}")
        logger.debug(f"EMAIL DEBUG - SMTP TLS: {use_tls}, SSL: {use_ssl}")
        
        # Validate required configuration
        if not all([smtp_server, smtp_username, smtp_password, from_email]):
            logger.error("Email configuration missing required fields")
            return False

        # Use default recipient if none provided
        if not recipient_emails:
            default_email = config.get('default_notification_email')
            if default_email:
                recipient_emails = [default_email]
                logger.debug(f"Using default email {default_email}")
            else:
                logger.warning("No recipient emails provided and no default email set")
                return False

        if not subject or (not body_html and not body_text):
            logger.error("Email payload invalid: missing subject or body")
            return False

        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = from_email
        msg['To'] = ', '.join(recipient_emails)
        
        # Add text part
        if body_text:
            text_part = MIMEText(body_text, 'plain', 'utf-8')
            msg.attach(text_part)
        
        # Add HTML part
        html_part = MIMEText(body_html, 'html', 'utf-8')
        msg.attach(html_part)
        
        # Add attachments if any
        if attachments:
            for attachment in attachments:
                msg.attach(attachment)

        # Send email with Digital Clics SMTP fallback configurations
        # Only use Digital Clics SMTP with different TLS/SSL combinations
        fallback_servers = [
            (smtp_server, smtp_port, use_tls, use_ssl),  # Primary configuration
            (smtp_server, 465, False, True),             # SSL on port 465
            (smtp_server, 587, True, False),             # TLS on port 587
            (smtp_server, 25, False, False),             # Plain connection on port 25
        ]
        
        logger.debug(f"EMAIL DEBUG - Digital Clics SMTP fallback configurations:")
        for i, (host, port, tls, ssl) in enumerate(fallback_servers):
            logger.debug(f"  {i+1}. {host}:{port} (TLS: {tls}, SSL: {ssl})")
        
        for server_host, server_port, server_tls, server_ssl in fallback_servers:
            server = None
            try:
                logger.debug(f"EMAIL DEBUG - Attempting connection to {server_host}:{server_port}")
                
                if server_ssl:
                    server = smtplib.SMTP_SSL(server_host, server_port, timeout=10)
                else:
                    server = smtplib.SMTP(server_host, server_port, timeout=10)
                    if server_tls:
                        server.starttls()
                
                # Always try to login since we're only using Digital Clics SMTP
                server.login(smtp_username, smtp_password)
                
                server.send_message(msg)
                
                logger.info(f"Email sent successfully to {', '.join(recipient_emails)} via {server_host}:{server_port} (TLS: {server_tls}, SSL: {server_ssl})")
                return True

            except Exception as e:
                logger.warning(f"EMAIL DEBUG - Failed to send via {server_host}:{server_port} (TLS: {server_tls}, SSL: {server_ssl}): {e}")
                continue
            finally:
                if server:
                    try:
                        server.quit()
                    except Exception:
                        # Ignore errors when closing connection (e.g. if already closed)
                        pass

        logger.error("Failed to send email via all Digital Clics SMTP configurations")
        return False
        
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False


def send_email_alert_async(subject: str, body_html: str, body_text: str = None, recipient_emails: list = None, attachments: list = None):
    """
    Sends an email alert asynchronously in a background thread to prevent blocking.
    This prevents email sending from blocking the main application thread.
    """
    def _send_in_thread():
        try:
            send_email_alert(subject, body_html, body_text, recipient_emails, attachments)
        except Exception as e:
            logger.error(f"Error in async email thread: {e}", exc_info=True)
    
    thread = threading.Thread(target=_send_in_thread, daemon=True, name=f"EmailThread-{threading.active_count()}")
    thread.start()
    logger.debug(f"Email sending started in background thread: {thread.name}")


# Simplified versions of other email functions
def _send_visual_check_email(website: dict, check_record: dict):
    """Send visual check email with simple HTML."""
    check_record['is_manual'] = True
    return send_report(website, check_record)

def _send_crawl_check_email(website: dict, check_record: dict):
    """Send crawl check email with simple HTML."""
    check_record['is_manual'] = True
    return send_report(website, check_record)

def _send_blur_check_email(website: dict, check_record: dict):
    """Send blur check email with simple HTML."""
    check_record['is_manual'] = True
    return send_report(website, check_record)

def send_performance_email(website: dict, check_record: dict):
    """Send performance email with simple HTML."""
    check_record['is_manual'] = True
    return send_report(website, check_record)

def _send_baseline_check_email(website: dict, check_record: dict):
    """Send baseline check email with simple HTML."""
    check_record['is_manual'] = True
    return send_report(website, check_record)

def _send_full_check_email(website: dict, check_record: dict):
    """Send full check email with simple HTML."""
    check_record['is_manual'] = True
    return send_report(website, check_record)

def send_ssl_alert(website: dict, ssl_result: dict):
    site_name = website.get('name', 'N/A')
    site_url = website.get('url', 'N/A')
    config = get_config_dynamic()
    dashboard_url = os.environ.get('DASHBOARD_URL') or config.get('dashboard_url', 'http://localhost:5001')
    status_ok = ssl_result.get('ssl_ok', False)
    expiry_date = ssl_result.get('expiry_date', 'Unknown')
    days_left = ssl_result.get('days_left', 'N/A')
    
    subject = f"[{site_name}] {'✅ SSL OK' if status_ok else '❌ SSL Issue'}"
    if status_ok and isinstance(days_left, int) and days_left < 15:
        subject = f"[{site_name}] ⚠️ SSL Expiring Soon ({days_left} days)"

    body_text = f"Website: {site_name}\nURL: {site_url}\nStatus: {ssl_result.get('status', 'Unknown')}\nExpiry: {expiry_date}\nDays Left: {days_left}\n\nVisit Dashboard: {dashboard_url}"
    body_html = f"""
    <!DOCTYPE html>
    <html><body style="font-family: Arial, sans-serif;">
      <h2>{'✅ SSL Status' if status_ok else '❌ SSL/HTTPS Issue'}</h2>
      <p><strong>Website:</strong> {site_name}</p>
      <p><strong>URL:</strong> <a href="{site_url}">{site_url}</a></p>
      <p><strong>Status:</strong> {ssl_result.get('status', 'Unknown')}</p>
      <p><strong>Expiry Date:</strong> {expiry_date}</p>
      <p><strong>Days Remaining:</strong> {days_left}</p>
      <p><a href="{dashboard_url}">Visit Dashboard</a></p>
    </body></html>
    """
    recipients = website.get('notification_emails', [])
    return send_email_alert(subject, body_html, body_text, recipients)
