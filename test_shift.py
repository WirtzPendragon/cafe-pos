from logic.shift_service import (
    open_shift,
    close_shift,
    get_active_shift
)

print("=== GET ACTIVE SHIFT ===")
print(get_active_shift(2))

print("\n=== OPEN SHIFT ===")
print(open_shift(2, 150000))

print("\n=== CLOSE SHIFT ===")
print(close_shift(1, 250000, "Shift selesai"))

print("\n=== OPEN SHIFT BARU ===")
print(open_shift(2, 150000))