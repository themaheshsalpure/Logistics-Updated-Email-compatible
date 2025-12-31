"""
Dashboard Builder for Email-Compatible HTML Dashboard
Generates professional HTML email dashboards for TAT-Crossed Shipments analysis
Based on the working email-compatible template
"""
import os
import base64
from pathlib import Path
from datetime import datetime


def get_bosch_logo_base64():
    """Read BOSCH logo and return as base64 string"""
    logo_paths = [
        Path(__file__).parent / "logo" / "Bosch-logo.jpg",
        Path(__file__).parent / "logo" / "Bosch-logo.png",
        Path(__file__).parent / "Bosch-logo.jpg",
    ]
    
    for logo_path in logo_paths:
        if logo_path.exists():
            with open(logo_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    
    # Try to read from bosch_base64.txt
    base64_file = Path(__file__).parent / "bosch_base64.txt"
    if base64_file.exists():
        with open(base64_file, "r") as f:
            return f.read().strip()
    
    return ""


def build_complete_dashboard(status_analysis: dict, lsp_analysis: dict, summary_stats: dict) -> str:
    """
    Build a complete, email-compatible HTML dashboard.
    
    Args:
        status_analysis: Delay analysis data grouped by status
        lsp_analysis: Delay analysis data grouped by LSP
        summary_stats: Summary statistics
        
    Returns:
        Complete HTML string for email dashboard
    """
    # Extract data
    status_data = status_analysis.get("data", [])
    status_totals = status_analysis.get("totals", {})
    lsp_data = lsp_analysis.get("data", [])
    lsp_totals = lsp_analysis.get("totals", {})
    
    total_shipments = summary_stats.get("total_shipments", 0)
    analysis_date = summary_stats.get("analysis_date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # Format date for display
    try:
        dt = datetime.strptime(analysis_date, "%Y-%m-%d %H:%M:%S")
        formatted_date = dt.strftime("%d %b %Y, %I:%M %p")
    except:
        formatted_date = analysis_date
    
    visual_total = status_totals.get("grand_total", 0)

    # Logo
    logo_b64 = get_bosch_logo_base64()
    logo_src = f"data:image/jpeg;base64,{logo_b64}" if logo_b64 else ""

    def safe_val(v):
        return "-" if v is None or v == 0 else str(v)

    # --- HTML Construction (Email Compatible) ---
    html = f"""<!DOCTYPE html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
    <!--[if gte mso 9]>
    <xml>
        <o:OfficeDocumentSettings>
            <o:AllowPNG/>
            <o:PixelsPerInch>96</o:PixelsPerInch>
        </o:OfficeDocumentSettings>
    </xml>
    <![endif]-->
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="format-detection" content="telephone=no">
    <title>TAT-Crossed Shipments Dashboard</title>
    <!--[if !mso]><!-->
    <style type="text/css">
        body {{ margin: 0 !important; padding: 0 !important; }}
        table {{ border-collapse: collapse !important; }}
        @media screen and (max-width: 820px) {{
            .main-container {{ width: 100% !important; max-width: 100% !important; }}
        }}
    </style>
    <!--<![endif]-->
</head>
<body style="margin: 0; padding: 0; background-color: #f0f0f0; font-family: Arial, Helvetica, sans-serif; -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%;">
    
    <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #f0f0f0;">
        <tr>
            <td align="center" style="padding-top: 20px; padding-bottom: 20px; padding-left: 10px; padding-right: 10px;">
                
                <table role="presentation" class="main-container" width="800" border="0" cellspacing="0" cellpadding="0" style="background-color: #ffffff; max-width: 800px; border-radius: 8px; overflow: hidden;">
                    
                    <!-- Logo Section Removed as per request -->
                    
                    <tr>
                        <td style="padding-top: 20px; padding-bottom: 20px; padding-left: 30px; padding-right: 30px;">
                            
                            <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #f5f5f5; border-radius: 8px; overflow: hidden; margin-bottom: 20px;">
                                <tr>
                                    <td>
                                        <!-- Header Bar -->
                                        <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #e0e0e0; border-radius: 8px;">
                                            <tr>
                                                <td style="padding: 12px 20px;">
                                                    <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0">
                                                        <tr>
                                                            <td style="font-size: 16px; font-weight: bold; color: #333333; mso-line-height-rule: exactly; line-height: 24px;">
                                                                Summary of TAT-Crossed Shipments (Total: {visual_total})
                                                            </td>
                                                            <td align="right" width="100">
                                                                <span style="background-color: #ffe5e5; color: #e00420; padding: 6px 15px; font-size: 13px; font-weight: bold; border-radius: 4px; border: 1px solid #ffcccc; display: inline-block;">
                                                                    Total: {visual_total}
                                                                </span>
                                                            </td>
                                                        </tr>
                                                    </table>
                                                </td>
                                            </tr>
                                        </table>
                                        
                                        <!-- List Content -->
                                        <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0">
                                            <tr>
                                                <td style="padding: 20px 30px;">
                                                    
"""
    
    # Sort status data by grand_total descending to show most important first
    sorted_status = sorted(status_data, key=lambda x: x.get('grand_total', 0), reverse=True)
    
    # Take top 4 or all if less than 4
    top_statuses = sorted_status[:4]
    
    # Helper for rich descriptions
    def get_status_description(status_text, count):
        s = status_text.lower()
        if "delivery" in s or "out for" in s:
            return f"{count} Shipments are currently <strong>waiting for delivery</strong> or out for delivery. These are expected to be delivered within the next 24 hours."
        elif "transit" in s:
            return f"{count} Shipments are delayed <strong>In-transit</strong> due to potential network congestion or connection delays at LSP hubs. We are tracking these closely."
        elif "hold" in s or "ccf" in s:
            return f"{count} Shipments are on <strong>HOLD</strong>. Please support on priority by informing customers or providing necessary clearance documents."
        elif "rto" in s or "return" in s:
            return f"{count} Shipments are marked as <strong>Return to Origin</strong>. Immediate action required to verify reason for non-delivery."
        elif "pickup" in s:
            return f"{count} Shipments are pending <strong>Pickup</strong>. Please coordinate with the vendor for immediate handover."
        else:
             return f"{count} Shipments are currently marked as <strong>{status_text}</strong>. Recommend verifying specific reasons for delay with the LSP."

    if not top_statuses:
         html += f"""
                                                    <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="margin-bottom: 0;">
                                                        <tr>
                                                            <td style="font-size: 14px; color: #444444;">
                                                                No TAT crossed shipments found.
                                                            </td>
                                                        </tr>
                                                    </table>
"""
    else:
        for i, row in enumerate(top_statuses):
            count = row.get('grand_total', 0)
            status_text = row.get('status', 'Unknown Status')
            idx_num = f"{i+1:02d}"
            
            description = get_status_description(status_text, count)
            
            # Determine spacer (unless last item)
            spacer_html = ""
            if i < len(top_statuses) - 1:
                spacer_html = """
                                                    <div style="height: 15px; font-size: 15px; line-height: 15px;">&nbsp;</div>
"""
            
            html += f"""                                                    <!-- Item {idx_num} -->
                                                    <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0">
                                                        <tr>
                                                            <td width="40" valign="top">
                                                                <table role="presentation" border="0" cellspacing="0" cellpadding="0">
                                                                    <tr>
                                                                        <!-- Diamond Icon Helper Wrapper -->
                                                                        <td width="30" height="30" align="left" valign="top">
                                                                             <div style="width: 24px; height: 24px; background-color: #e00420; color: #ffffff; font-size: 10px; font-weight: bold; transform: rotate(45deg); display: block; text-align: center; border-radius: 2px;">
                                                                                <div style="transform: rotate(-45deg); width: 24px; height: 24px; line-height: 24px;">{idx_num}</div>
                                                                             </div>
                                                                        </td>
                                                                        <td width="15" style="border-bottom: 2px solid #e00420; vertical-align: middle; height: 24px; padding-top: 5px;"></td>
                                                                    </tr>
                                                                </table>
                                                            </td>
                                                            <td valign="top" style="font-size: 13px; color: #555555; mso-line-height-rule: exactly; line-height: 18px; padding-left: 5px;">
                                                                {description}
                                                            </td>
                                                        </tr>
                                                    </table>
                                                    {spacer_html}
"""

    html += f"""                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                            
                            <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="margin-top: 20px; border-radius: 8px; overflow: hidden; background-color: #FFF5F5;">
                                <tr>
                                    <td style="padding-top: 10px; padding-bottom: 10px; padding-left: 15px; padding-right: 0; border-left: 5px solid #e00420; font-size: 14px; font-weight: bold; color: #333333; mso-line-height-rule: exactly; line-height: 20px;">
                                        Overall Summary
                                    </td>
                                </tr>
                            </table>
                            
                            <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="margin-top: 15px; border-radius: 12px; overflow: hidden; background-color: #ffffff; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
                                <tr style="background-color: #E0E0E0;">
                                    <th align="left" style="padding: 10px 10px 10px 15px; color: #333333; font-size: 11px; font-weight: bold; width: 22%;">Current Status</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">Delay by 1 Day</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">Delay by 2 Days</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">Delay by 3 Days</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">Delay by 4 Days</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">Delay by 5 Days</th>
                                    <th align="center" style="padding: 10px 15px 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">Grand Total</th>
                                </tr>
"""

    # Status Data Rows
    for idx, row in enumerate(status_data):
        row_total = row.get('grand_total', 0)
        
        html += f"""                                <tr style="background-color: #ffffff; border-bottom: 1px solid #f0f0f0;">
                                    <td align="left" style="padding: 8px 10px 8px 15px; color: #333333; font-size: 12px; border-left: 4px solid #e00420;">{row.get('status', '')}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_1_day'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_2_days'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_3_days'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_4_days'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_5_plus_days'))}</td>
                                    <td align="center" style="padding: 8px 15px 8px 5px; color: #333333; font-size: 12px; font-weight: bold;">{row_total}</td>
                                </tr>
"""

    # Status Grand Total Row
    html += f"""                                <tr style="background-color: #e00420;">
                                    <td align="left" style="padding: 10px 10px 10px 15px; color: #ffffff; font-size: 12px; font-weight: bold; border-left: 4px solid #c00318;">Grand Total</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(status_totals.get('delay_by_1_day'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(status_totals.get('delay_by_2_days'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(status_totals.get('delay_by_3_days'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(status_totals.get('delay_by_4_days'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(status_totals.get('delay_by_5_plus_days'))}</td>
                                    <td align="center" style="padding: 10px 15px 10px 5px; color: #ffffff; font-size: 13px; font-weight: bold;">{status_totals.get('grand_total', 0)}</td>
                                </tr>
                            </table>
                            

                            <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="margin-top: 25px; border-radius: 8px; overflow: hidden; background-color: #FFF5F5;">
                                <tr>
                                    <td style="padding-top: 10px; padding-bottom: 10px; padding-left: 15px; padding-right: 0; border-left: 5px solid #e00420; font-size: 14px; font-weight: bold; color: #333333; mso-line-height-rule: exactly; line-height: 20px;">
                                        LSP Wise Summary
                                    </td>
                                </tr>
                            </table>
                            
                            <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0" style="margin-top: 15px; border-radius: 12px; overflow: hidden; background-color: #ffffff; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
                                <tr style="background-color: #E0E0E0;">
                                    <th align="left" style="padding: 10px 10px 10px 15px; color: #333333; font-size: 11px; font-weight: bold; width: 22%;">LSP Name</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">1 Day</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">2 Days</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">3 Days</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">4 Days</th>
                                    <th align="center" style="padding: 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 13%;">5+ Days</th>
                                    <th align="center" style="padding: 10px 15px 10px 5px; color: #333333; font-size: 11px; font-weight: bold; width: 15%;">Total</th>
                                </tr>
"""

    # LSP Data Rows
    for idx, row in enumerate(lsp_data):
        row_total = row.get('grand_total', 0)
        
        html += f"""                                <tr style="background-color: #ffffff; border-bottom: 1px solid #f0f0f0;">
                                    <td align="left" style="padding: 8px 10px 8px 15px; color: #333333; font-size: 12px; border-left: 4px solid #e00420;">{row.get('lsp_name', '')}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_1_day'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_2_days'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_3_days'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_4_days'))}</td>
                                    <td align="center" style="padding: 8px 5px; color: #333333; font-size: 12px;">{safe_val(row.get('delay_by_5_plus_days'))}</td>
                                    <td align="center" style="padding: 8px 15px 8px 5px; color: #333333; font-size: 12px; font-weight: bold;">{row_total}</td>
                                </tr>
"""

    # LSP Grand Total Row
    html += f"""                                <tr style="background-color: #e00420;">
                                    <td align="left" style="padding: 10px 10px 10px 15px; color: #ffffff; font-size: 12px; font-weight: bold; border-left: 4px solid #c00318;">Grand Total</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(lsp_totals.get('delay_by_1_day'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(lsp_totals.get('delay_by_2_days'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(lsp_totals.get('delay_by_3_days'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(lsp_totals.get('delay_by_4_days'))}</td>
                                    <td align="center" style="padding: 10px 5px; color: #ffffff; font-size: 12px; font-weight: bold;">{safe_val(lsp_totals.get('delay_by_5_plus_days'))}</td>
                                    <td align="center" style="padding: 10px 15px 10px 5px; color: #ffffff; font-size: 13px; font-weight: bold;">{lsp_totals.get('grand_total', 0)}</td>
                                </tr>
                            </table>
                            
                        </td>
                    </tr>
                    
                    <tr>
                        <td style="padding-top: 20px; padding-bottom: 20px; padding-left: 30px; padding-right: 30px; background-color: #f5f5f5;">
                            <table role="presentation" width="100%" border="0" cellspacing="0" cellpadding="0">
                                <tr>
                                    <td align="center" style="font-size: 11px; color: #888888; mso-line-height-rule: exactly; line-height: 16px;">
                                        Generated on {formatted_date} | BOSCH Logistics Dashboard
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                    
                </table>
                
            </td>
        </tr>
    </table>
    
</body>
</html>
"""

    return html
