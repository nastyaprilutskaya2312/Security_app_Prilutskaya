from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
from django.http import HttpResponse

files_ok_total = Counter('integrity_files_ok_total', 'Total number of OK files')
files_modified_total = Counter('integrity_files_modified_total', 'Total number of MODIFIED files')
files_unknown_total = Counter('integrity_files_unknown_total', 'Total number of UNKNOWN files')

current_ok_count = Gauge('integrity_current_ok', 'Current OK files count')
current_modified_count = Gauge('integrity_current_modified', 'Current MODIFIED files count')
current_unknown_count = Gauge('integrity_current_unknown', 'Current UNKNOWN files count')

container_version = Gauge('integrity_container_version', 'Container version')
container_version.set(2.0)


def update_integrity_metrics(results):
    ok_count = sum(1 for r in results if r.get("status") == "OK")
    modified_count = sum(1 for r in results if r.get("status") == "MODIFIED")
    unknown_count = sum(1 for r in results if r.get("status") == "UNKNOWN")
    
    files_ok_total.inc(ok_count)
    files_modified_total.inc(modified_count)
    files_unknown_total.inc(unknown_count)
    
    current_ok_count.set(ok_count)
    current_modified_count.set(modified_count)
    current_unknown_count.set(unknown_count)


def metrics_view(request):
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)