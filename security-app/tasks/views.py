from django.shortcuts import render, redirect
from .metrics import update_integrity_metrics

def index(request):
    return redirect('/integrity/')

def integrity_dashboard(request):
    files_data = [
        {
            "file": "app.exe",
            "status": "OK",
            "reason": "Целостность подтверждена"
        },
        {
            "file": "config.cfg",
            "status": "MODIFIED",
            "reason": "Обнаружена подмена"
        },
        {
            "file": "lib.dll",
            "status": "MODIFIED",
            "reason": "Изменение библиотеки"
        },
        {
            "file": "driver.sys",
            "status": "OK",
            "reason": "Целостность подтверждена"
        },
        {
            "file": "unknown.bin",
            "status": "UNKNOWN",
            "reason": "Файл отсутствует в базе"
        }
    ]

    ok_count = 0
    modified_count = 0
    unknown_count = 0

    for item in files_data:
        if item["status"] == "OK":
            ok_count += 1
        elif item["status"] == "MODIFIED":
            modified_count += 1
        else:
            unknown_count += 1

    # Подготовка данных для метрик Prometheus
    results_for_metrics = []
    for _ in range(ok_count):
        results_for_metrics.append({"status": "OK"})
    for _ in range(modified_count):
        results_for_metrics.append({"status": "MODIFIED"})
    for _ in range(unknown_count):
        results_for_metrics.append({"status": "UNKNOWN"})
    
    # Обновление метрик Prometheus
    update_integrity_metrics(results_for_metrics)

    context = {
        "files": files_data,
        "ok_count": ok_count,
        "modified_count": modified_count,
        "unknown_count": unknown_count
    }

    return render(request, "integrity_dashboard.html", context)