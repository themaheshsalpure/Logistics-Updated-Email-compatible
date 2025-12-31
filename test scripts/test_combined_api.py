"""
Test script for the combined delay analysis API endpoint
Reads an Excel file, converts to base64, and calls the API
"""
import base64
import json
import requests
from pathlib import Path
import sys


def read_and_encode_excel(file_path):
    """
    Read an Excel file and encode it to base64
    
    Args:
        file_path: Path to the Excel file
        
    Returns:
        tuple: (base64_encoded_content, filename)
    """
    try:
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        # Encode to base64
        base64_content = base64.b64encode(file_content).decode('utf-8')
        filename = Path(file_path).name
        
        print(f"✓ File read successfully: {filename}")
        print(f"✓ File size: {len(file_content)} bytes")
        print(f"✓ Base64 encoded size: {len(base64_content)} characters")
        
        return base64_content, filename
    
    except FileNotFoundError:
        print(f"✗ Error: File not found: {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error reading file: {str(e)}")
        sys.exit(1)


def test_combined_api(base64_content, filename, api_url="http://localhost:8000"):
    """
    Test the combined delay analysis API
    
    Args:
        base64_content: Base64 encoded Excel file content
        filename: Original filename
        api_url: Base URL of the API
    """
    endpoint = f"{api_url}/analyze-delays-combined-base64"
    
    # Prepare request payload
    payload = {
        "file": base64_content,
        "filename": filename
    }
    
    print(f"\n{'='*60}")
    print(f"Testing Combined API Endpoint")
    print(f"{'='*60}")
    print(f"Endpoint: {endpoint}")
    print(f"Filename: {filename}")
    print(f"\nSending request...")
    
    try:
        # Make API request
        response = requests.post(
            endpoint,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120  # 2 minutes timeout for large files
        )
        
        print(f"✓ Response status: {response.status_code}")
        
        if response.status_code == 200:
            print("\n✓✓✓ API call successful! ✓✓✓\n")
            
            # Parse response
            result = response.json()
            
            # Display summary statistics
            if 'summary_stats' in result:
                stats = result['summary_stats']
                print(f"{'='*60}")
                print(f"Summary Statistics")
                print(f"{'='*60}")
                print(f"Total Shipments: {stats.get('total_shipments', 'N/A')}")
                print(f"Total Delayed: {stats.get('total_delayed', 'N/A')}")
                print(f"Analysis Date: {stats.get('analysis_date', 'N/A')}")
            
            # Display status analysis summary
            if 'status_analysis' in result:
                status_data = result['status_analysis']
                print(f"\n{'='*60}")
                print(f"Overall Summary (By Status)")
                print(f"{'='*60}")
                print(f"Total rows: {len(status_data.get('data', []))}")
                totals = status_data.get('totals', {})
                print(f"Grand Total: {totals.get('grand_total', 'N/A')}")
            
            # Display LSP analysis summary
            if 'lsp_analysis' in result:
                lsp_data = result['lsp_analysis']
                print(f"\n{'='*60}")
                print(f"LSP Wise Summary")
                print(f"{'='*60}")
                print(f"Total LSPs: {len(lsp_data.get('data', []))}")
                totals = lsp_data.get('totals', {})
                print(f"Grand Total: {totals.get('grand_total', 'N/A')}")
                
                # List LSP companies
                print("\nLSP Companies:")
                for i, lsp_row in enumerate(lsp_data.get('data', []), 1):
                    lsp_name = lsp_row.get('lsp_name', 'Unknown')
                    lsp_total = lsp_row.get('grand_total', 0)
                    print(f"  {i}. {lsp_name}: {lsp_total} shipments")
            
            # Save dashboard HTML
            if 'dashboard_html' in result:
                dashboard_html = result['dashboard_html']
                output_file = "test_dashboard_output.html"
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(dashboard_html)
                
                print(f"\n{'='*60}")
                print(f"✓ Dashboard HTML saved to: {output_file}")
                print(f"✓ Dashboard size: {len(dashboard_html)} characters")
                print(f"{'='*60}")
                print(f"\n👉 Open '{output_file}' in your browser to view the dashboard!")
            
            # Optionally save full response
            response_file = "test_api_response.json"
            # Remove dashboard_html from saved JSON to keep it readable
            save_result = result.copy()
            if 'dashboard_html' in save_result:
                save_result['dashboard_html'] = f"<HTML content - {len(result['dashboard_html'])} chars>"
            if 'status_analysis' in save_result and 'html_table' in save_result['status_analysis']:
                save_result['status_analysis']['html_table'] = f"<HTML table - {len(result['status_analysis']['html_table'])} chars>"
            if 'lsp_analysis' in save_result and 'html_table' in save_result['lsp_analysis']:
                save_result['lsp_analysis']['html_table'] = f"<HTML table - {len(result['lsp_analysis']['html_table'])} chars>"
            
            with open(response_file, 'w', encoding='utf-8') as f:
                json.dump(save_result, f, indent=2)
            
            print(f"✓ API response saved to: {response_file}")
            
            return True
        
        else:
            print(f"\n✗✗✗ API call failed! ✗✗✗")
            print(f"Status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to API")
        print(f"Make sure the server is running at {api_url}")
        print("Run: python main.py")
        return False
    
    except requests.exceptions.Timeout:
        print("\n✗ Error: Request timed out")
        print("The file might be too large or the server is taking too long")
        return False
    
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        return False


def main():
    """Main function"""
    print(f"\n{'='*60}")
    print(f"Combined Delay Analysis API - Test Script")
    print(f"{'='*60}\n")
    
    # Get Excel file path from command line or prompt
    if len(sys.argv) > 1:
        excel_file = sys.argv[1]
    else:
        print("Usage: python test_combined_api.py <path_to_excel_file>")
        print("\nOr enter the Excel file path now:")
        excel_file = input("Excel file path: ").strip().strip('"\'')
    
    if not excel_file:
        print("✗ No file path provided!")
        sys.exit(1)
    
    # Check if file exists
    if not Path(excel_file).exists():
        print(f"✗ File not found: {excel_file}")
        sys.exit(1)
    
    # Read and encode file
    base64_content, filename = read_and_encode_excel(excel_file)
    
    # Test API
    success = test_combined_api(base64_content, filename)
    
    if success:
        print(f"\n{'='*60}")
        print("✓✓✓ TEST COMPLETED SUCCESSFULLY ✓✓✓")
        print(f"{'='*60}\n")
    else:
        print(f"\n{'='*60}")
        print("✗✗✗ TEST FAILED ✗✗✗")
        print(f"{'='*60}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
