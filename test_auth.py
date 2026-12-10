
from logic.auth import login, check_role

# Test login
user = login("admin", "123456")

print("Hasil Login:")
print(user)

# Test role
print("\nHasil Cek Role:")
print(check_role(1, "Admin"))
print(check_role(2, "Manager"))
