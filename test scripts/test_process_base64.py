"""
Test Script for process-base64 API endpoint
Processes Excel files and checks Google Drive upload
"""
import requests
import base64
import json
import sys
from pathlib import Path

# API Configuration
API_BASE_URL = "http://localhost:8000"
PROCESS_ENDPOINT = f"{API_BASE_URL}/process-base64"


def read_file_as_base64(file_path: str) -> str:
    """Read a file and return its base64 encoded content."""
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def test_process_base64(excel_file_path: str):
    """
    Test the /process-base64 endpoint.
    
    Args:
        excel_file_path: Path to the Excel file to process
    """
    print("\n" + "=" * 60)
    print("Process-Base64 API - Test Script")
    print("=" * 60)
    
    # Check if file exists
    file_path = Path(excel_file_path)
    if not file_path.exists():
        print(f"✗ File not found: {excel_file_path}")
        return False
    
    print(f"\nFile: {file_path.name}")
    print(f"Size: {file_path.stat().st_size} bytes")
    
    # Read and encode file
    print("\nEncoding file to base64...")
    file_base64 = read_file_as_base64(str(file_path))
    print(f"✓ Base64 encoded: {len(file_base64)} characters")
    
    # Prepare request
    payload = {
        "file": file_base64,
        "filename": file_path.name
    }
    
    # Send request
    print(f"\nSending request to: {PROCESS_ENDPOINT}")
    print("Processing... (this may take a while for large files)")
    
    try:
        response = requests.post(PROCESS_ENDPOINT, json=payload, timeout=300)
        
        print(f"\n✓ Response status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print("\n" + "=" * 60)
            print("RESULTS")
            print("=" * 60)
            
            print(f"\nTotal Records: {data.get('total_records', 0)}")
            print(f"NA Count (need update): {data.get('na_count', 0)}")
            print(f"Valid LR Numbers: {len(data.get('valid_lr_numbers', []))}")
            print(f"Invalid LR Numbers: {len(data.get('invalid_lr_numbers', []))}")
            print(f"Statuses Updated: {data.get('statuses_updated', 0)}")
            
            output_file = data.get('output_file')
            if output_file:
                print(f"\n✓ Output file saved: {output_file}")
            
            processing_info = data.get('processing_info', {})
            if processing_info:
                print(f"\nProcessing Info:")
                print(f"  - Batches: {processing_info.get('num_batches', 'N/A')}")
                print(f"  - Max Concurrent: {processing_info.get('max_concurrent', 'N/A')}")
                print(f"  - Statuses Fetched: {processing_info.get('statuses_fetched', 'N/A')}")
            
            # Save response
            response_file = "test_process_response.json"
            with open(response_file, "w") as f:
                json.dump(data, f, indent=2)
            print(f"\n✓ Response saved to: {response_file}")
            
            print("\n" + "=" * 60)
            print("✓✓✓ TEST COMPLETED SUCCESSFULLY ✓✓✓")
            print("=" * 60)
            print("\n👉 Check your Google Drive folder for the uploaded file!")
            
            return True
        else:
            print(f"\n✗ Error: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Connection Error: Is the server running?")
        print("  Run: uvicorn main:app --reload")
        return False
    except requests.exceptions.Timeout:
        print("\n✗ Request timed out (5 minutes)")
        return False
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        excel_file = sys.argv[1]
    else:
        print("\n" + "=" * 60)
        print("Process-Base64 API - Test Script")
        print("=" * 60)
        print("\nUsage: python test_process_base64.py <path_to_excel_file>")
        print("\nOr enter the Excel file path now:")
        excel_file = input("Excel file path: ").strip().strip('"')
    
    if not excel_file:
        print("No file provided. Exiting.")
        return
    
    test_process_base64(excel_file)


if __name__ == "__main__":
    main()
