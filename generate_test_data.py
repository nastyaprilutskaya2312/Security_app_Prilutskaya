#!/usr/bin/env python3
"""
Скрипт для генерации тестовых данных для контейнера безопасности
"""

import hashlib
import json
import os

def main():
    # Создание директории для тестовых данных
    test_dir = "test_files"
    os.makedirs(test_dir, exist_ok=True)
    
    print("=" * 60)
    print("Генерация тестовых данных для контейнера безопасности")
    print("=" * 60)
    
    # ================================================================
    # 1. Эталонные хэши
    # ================================================================
    reference_hashes = {
        "banking_app.exe": hashlib.md5(b"banking_app_original_content").hexdigest(),
        "config.ini": hashlib.md5(b"DB_HOST=localhost\nDB_USER=admin\nDB_PASSWORD=secure").hexdigest(),
        "payment_gateway.dll": hashlib.md5(b"legit_payment_gateway_code").hexdigest(),
        "ssl_cert.pem": hashlib.md5(b"VALID_CERTIFICATE_DATA").hexdigest(),
        "database.db": hashlib.md5(b"users_data_balance_1000").hexdigest()
    }
    
    # ================================================================
    # 2. Список тестовых файлов (все строки в латинице)
    # ================================================================
    test_files = [
        # OK - целостность подтверждена
        {
            "name": "banking_app.exe",
            "content": b"banking_app_original_content",
            "expected": "OK",
            "description": "Original banking application file"
        },
        {
            "name": "config.ini",
            "content": b"DB_HOST=localhost\nDB_USER=admin\nDB_PASSWORD=secure",
            "expected": "OK",
            "description": "Original config file"
        },
        
        # MODIFIED - обнаружена подмена
        {
            "name": "payment_gateway.dll",
            "content": b"MALICIOUS_CODE_modified_dll_content",
            "expected": "MODIFIED",
            "description": "Modified DLL with malicious code"
        },
        {
            "name": "ssl_cert.pem",
            "content": b"FAKE_CERTIFICATE_MODIFIED",
            "expected": "MODIFIED",
            "description": "Modified SSL certificate"
        },
        {
            "name": "database.db",
            "content": b"DROP_TABLE_users_SQL_injection",
            "expected": "MODIFIED",
            "description": "Modified database with SQL injection"
        },
        
        # UNKNOWN - отсутствуют в эталонной базе
        {
            "name": "unknown_module.bin",
            "content": b"unknown_binary_module_content",
            "expected": "UNKNOWN",
            "description": "File not in reference database"
        },
        {
            "name": "temp.log",
            "content": b"2026-05-14 INFO: temporary log entry",
            "expected": "UNKNOWN",
            "description": "Temporary log file"
        },
        {
            "name": "empty_file.txt",
            "content": b"",
            "expected": "UNKNOWN",
            "description": "Empty file (edge case)"
        },
        {
            "name": "very_large_file.bin",
            "content": b"A" * 1000000,
            "expected": "UNKNOWN",
            "description": "Large file 1MB for performance test"
        },
        {
            "name": "special_chars_file.exe",
            "content": b"test_content_special_name",
            "expected": "UNKNOWN",
            "description": "File with special characters in name"
        }
    ]
    
    # ================================================================
    # 3. Запись файлов в директорию
    # ================================================================
    print("\n[1] Creating test files:")
    for tf in test_files:
        file_path = os.path.join(test_dir, tf["name"])
        with open(file_path, "wb") as f:
            f.write(tf["content"])
        print(f"    Created: {tf['name']} ({len(tf['content'])} bytes) -> expected {tf['expected']}")
    
    # ================================================================
    # 4. Сохранение эталонных хэшей
    # ================================================================
    with open("reference_hashes.json", "w") as f:
        json.dump(reference_hashes, f, indent=2)
    print("\n[2] Saved reference_hashes.json")
    
    # ================================================================
    # 5. Сохранение тестового набора данных
    # ================================================================
    test_data = {
        "test_suite": "Container Security Integrity Test",
        "version": "1.0",
        "date": "2026-05-14",
        "reference_hashes": reference_hashes,
        "test_files": [
            {
                "name": tf["name"],
                "expected_status": tf["expected"],
                "description": tf["description"]
            }
            for tf in test_files
        ],
        "expected_summary": {
            "total_files": len(test_files),
            "OK": sum(1 for tf in test_files if tf["expected"] == "OK"),
            "MODIFIED": sum(1 for tf in test_files if tf["expected"] == "MODIFIED"),
            "UNKNOWN": sum(1 for tf in test_files if tf["expected"] == "UNKNOWN")
        }
    }
    
    with open("test_data.json", "w", encoding='utf-8') as f:
        json.dump(test_data, f, indent=2, ensure_ascii=False)
    print("[3] Saved test_data.json")
    
    # ================================================================
    # 6. Вывод сводки
    # ================================================================
    print("\n" + "=" * 60)
    print("TEST DATA SUMMARY")
    print("=" * 60)
    print(f"Directory: test_files/")
    print(f"Total test files: {len(test_files)}")
    print(f"   Expected OK: {test_data['expected_summary']['OK']}")
    print(f"   Expected MODIFIED: {test_data['expected_summary']['MODIFIED']}")
    print(f"   Expected UNKNOWN: {test_data['expected_summary']['UNKNOWN']}")
    print("\nOutput files:")
    print("   - reference_hashes.json")
    print("   - test_data.json")
    print("\nTest data generation completed!")

if __name__ == "__main__":
    main()