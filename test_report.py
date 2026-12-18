
from logic.report_service import (
    get_daily_report,
    get_shift_report
)

print("=== LAPORAN HARIAN ===")
print(get_daily_report("2026-12-02"))

print("\n=== LAPORAN SHIFT 1 ===")
print(get_shift_report(1))

print("\n=== LAPORAN SHIFT 2 ===")
print(get_shift_report(2))
