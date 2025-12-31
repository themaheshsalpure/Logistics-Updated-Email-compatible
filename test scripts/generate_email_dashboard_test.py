
import sys
import os
import json

# Add parent directory to path to import dashboard_builder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dashboard_builder import build_complete_dashboard

def generate_test_dashboard():
    # Dummy Data based on previous context
    status_analysis = {
        "data": [
            {"status": "In Transit", "delay_by_1_day": 5, "delay_by_2_days": 2, "delay_by_3_days": 1, "delay_by_4_days": 0, "delay_by_5_plus_days": 0, "grand_total": 8},
            {"status": "Out for Delivery", "delay_by_1_day": 2, "delay_by_2_days": 0, "delay_by_3_days": 0, "delay_by_4_days": 0, "delay_by_5_plus_days": 0, "grand_total": 2},
            {"status": "Delivered", "delay_by_1_day": 10, "delay_by_2_days": 5, "delay_by_3_days": 2, "delay_by_4_days": 1, "delay_by_5_plus_days": 1, "grand_total": 19}
        ],
        "totals": {
            "delay_by_1_day": 17, "delay_by_2_days": 7, "delay_by_3_days": 3, "delay_by_4_days": 1, "delay_by_5_plus_days": 1, "grand_total": 29
        }
    }

    lsp_analysis = {
        "data": [
            {"lsp_name": "Safexpress Private Limited", "delay_by_1_day": 8, "delay_by_2_days": 3, "delay_by_3_days": 1, "delay_by_4_days": 0, "delay_by_5_plus_days": 0, "grand_total": 12},
            {"lsp_name": "Delhivery Private Limited", "delay_by_1_day": 9, "delay_by_2_days": 4, "delay_by_3_days": 2, "delay_by_4_days": 1, "delay_by_5_plus_days": 1, "grand_total": 17}
        ],
        "totals": {
            "delay_by_1_day": 17, "delay_by_2_days": 7, "delay_by_3_days": 3, "delay_by_4_days": 1, "delay_by_5_plus_days": 1, "grand_total": 29
        }
    }

    summary_stats = {} # Not used in new builder

    print("Generating dashboard...")
    try:
        html = build_complete_dashboard(status_analysis, lsp_analysis, summary_stats)
        
        output_path = os.path.join(os.path.dirname(__file__), "test_dashboard_email_compatible.html")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        
        print(f"Dashboard generated successfully at: {output_path}")
        print(f"HTML Length: {len(html)}")
        
    except Exception as e:
        print(f"Error generating dashboard: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    generate_test_dashboard()
