"""
Test password hashing
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.security import get_password_hash, verify_password

def test_password_hashing():
    """Test password hashing and verification"""
    print("Testing password hashing...")
    
    # Test with a short password
    password = "test123"
    print(f"Original password: {password}")
    
    # Hash the password
    hashed = get_password_hash(password)
    print(f"Hashed password: {hashed}")
    
    # Verify the password
    is_valid = verify_password(password, hashed)
    print(f"Password verification: {is_valid}")
    
    # Test with a longer password
    long_password = "this_is_a_very_long_password_that_exceeds_the_72_byte_limit_of_bcrypt_and_should_be_truncated"
    print(f"\nLong password: {long_password}")
    print(f"Length: {len(long_password)} characters")
    
    # Hash the long password
    long_hashed = get_password_hash(long_password)
    print(f"Hashed long password: {long_hashed}")
    
    # Verify the long password
    is_long_valid = verify_password(long_password, long_hashed)
    print(f"Long password verification: {is_long_valid}")

if __name__ == "__main__":
    test_password_hashing()