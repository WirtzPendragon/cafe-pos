
from logic.shift_service import close_shift, get_active_shift

print("=== SEBELUM SHIFT DITUTUP ===")
print(get_active_shift(2))

print("\n=== TUTUP SHIFT ===")
result = close_shift(1, 250000, "Shift selesai")
print(result)

print("\n=== SETELAH SHIFT DITUTUP ===")
print(get_active_shift(2))

print("\n=== COBA TUTUP LAGI ===")
print(close_shift(1, 250000))
