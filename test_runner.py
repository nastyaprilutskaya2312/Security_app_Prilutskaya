#!/usr/bin/env python3
"""
Test script for container security integrity check
"""

import hashlib
import json
import os
import sys
from datetime import datetime

GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def calculate_hash(file_path):
    """Calculate MD5 hash of file"""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        print(f"{RED}Error: {e}{RESET}")
        return None

def classify_file(file_path, reference_hashes):
    """Classify file by status"""
    file_name = os.path.basename(file_path)
    actual_hash = calculate_hash(file_path)
    
    if actual_hash is None:
        return {"file": file_name, "status": "ERROR", "reason": "Failed to calculate hash"}
    
    expected_hash = reference_hashes.get(file_name)
    
    if expected_hash is None:
        return {"file": file_name, "status": "UNKNOWN", "reason": "File not in trusted database"}
    elif actual_hash == expected_hash:
        return {"file": file_name, "status": "OK", "reason": "Integrity confirmed"}
    else:
        return {"file": file_name, "status": "MODIFIED", "reason": "Tampering detected"}

def main():
    print(f"{BLUE}Container Security - Integrity Test{RESET}")
    
    test_dir = "/app/test_files"
    ref_hashes_path = "/app/reference_hashes.json"
    test_data_path = "/app/test_data.json"
    
    if not os.path.exists(test_dir):
        print(f"{RED}Error: directory {test_dir} not found!{RESET}")
        sys.exit(1)
    
    try:
        with open(ref_hashes_path, 'r') as f:
            reference_hashes = json.load(f)
        print(f"{GREEN}Loaded reference hashes: {len(reference_hashes)}{RESET}")
    except Exception as e:
        print(f"{RED}Error loading reference hashes: {e}{RESET}")
        sys.exit(1)
    
    try:
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
        expected_files = {f["name"]: f["expected_status"] for f in test_data["test_files"]}
        print(f"{GREEN}Loaded expected results: {len(expected_files)}{RESET}")
    except Exception as e:
        print(f"{YELLOW}Warning: Cannot load test_data.json: {e}{RESET}")
        expected_files = {}
    
    files = [f for f in os.listdir(test_dir) if os.path.isfile(os.path.join(test_dir, f))]
    files.sort()
    print(f"\nFound files: {len(files)}")
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE} TEST RESULTS{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    
    results = []
    ok_count = 0
    modified_count = 0
    unknown_count = 0
    
    for file_name in files:
        file_path = os.path.join(test_dir, file_name)
        result = classify_file(file_path, reference_hashes)
        result["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        results.append(result)
        
        if result["status"] == "OK":
            ok_count += 1
            icon = "✅"
            color = GREEN
        elif result["status"] == "MODIFIED":
            modified_count += 1
            icon = "⚠️"
            color = RED
        else:
            unknown_count += 1
            icon = "❓"
            color = YELLOW
        
        expected = expected_files.get(file_name, "UNKNOWN")
        match = "PASS" if result["status"] == expected else "FAIL"
        
        print(f"{color}{icon} {result['file']}: {result['status']} - {result['reason']} [expected: {expected}] {match}{RESET}")
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE} STATISTICS{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    print(f"OK: {ok_count}")
    print(f"MODIFIED: {modified_count}")
    print(f"UNKNOWN: {unknown_count}")
    print(f"Total: {len(files)}")
    
    if "expected_summary" in test_data:
        exp = test_data["expected_summary"]
        print(f"\nExpected from test_data.json:")
        print(f"   OK: {exp.get('OK', 0)}, MODIFIED: {exp.get('MODIFIED', 0)}, UNKNOWN: {exp.get('UNKNOWN', 0)}")
        
        if ok_count == exp.get('OK', 0) and modified_count == exp.get('MODIFIED', 0) and unknown_count == exp.get('UNKNOWN', 0):
            print(f"{GREEN}STATISTICS MATCH EXPECTED!{RESET}")
        else:
            print(f"{RED}STATISTICS DO NOT MATCH EXPECTED!{RESET}")
    
    output = {
        "test_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
        "summary": {"OK": ok_count, "MODIFIED": modified_count, "UNKNOWN": unknown_count, "total": len(files)}
    }
    
    with open("/app/test_results.json", "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n{GREEN}Results saved to /app/test_results.json{RESET}")
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    if ok_count == 2 and modified_count == 3 and unknown_count == 5:
        print(f"{GREEN}ALL TESTS PASSED! Container is working correctly.{RESET}")
        sys.exit(0)
    else:
        print(f"{RED}ISSUES DETECTED! Container needs review.{RESET}")
        sys.exit(1)

if __name__ == "__main__":
    main()