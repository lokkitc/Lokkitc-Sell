from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta
from decimal import Decimal
import re
import uuid
import hashlib
import secrets
import string
from urllib.parse import urlparse


def generate_unique_id(prefix: str = "") -> str:
    """Generate unique ID with optional prefix"""
    unique_part = uuid.uuid4().hex[:8].upper()
    return f"{prefix}{unique_part}" if prefix else unique_part


def generate_order_number() -> str:
    """Generate unique order number"""
    timestamp = datetime.utcnow().strftime("%Y%m%d")
    random_part = uuid.uuid4().hex[:6].upper()
    return f"ORD-{timestamp}-{random_part}"


def generate_transaction_id() -> str:
    """Generate unique transaction ID"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M")
    random_part = uuid.uuid4().hex[:8].upper()
    return f"TXN-{timestamp}-{random_part}"


def generate_api_key() -> str:
    """Generate API key"""
    return secrets.token_urlsafe(32)


def generate_verification_code(length: int = 6) -> str:
    """Generate numeric verification code"""
    return ''.join(secrets.choice(string.digits) for _ in range(length))


def hash_string(text: str, salt: str = "") -> str:
    """Hash string with optional salt"""
    return hashlib.sha256(f"{text}{salt}".encode()).hexdigest()


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to max length with suffix"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def clean_filename(filename: str) -> str:
    """Clean filename for safe storage"""
    # Remove or replace unsafe characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove extra spaces and dots
    filename = re.sub(r'\s+', '_', filename)
    filename = re.sub(r'\.+', '.', filename)
    # Ensure filename is not too long
    name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
    if len(name) > 200:
        name = name[:200]
    return f"{name}.{ext}" if ext else name


def format_currency(amount: Union[Decimal, float, int], currency: str = "KZT") -> str:
    """Format currency amount"""
    if isinstance(amount, (int, float)):
        amount = Decimal(str(amount))
    
    if currency.upper() == "KZT":
        return f"{amount:,.2f} ₸"
    elif currency.upper() == "EUR":
        return f"€{amount:,.2f}"
    elif currency.upper() == "GBP":
        return f"£{amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency.upper()}"


def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format datetime to string"""
    if dt:
        return dt.strftime(format_str)
    return ""


def parse_datetime(dt_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
    """Parse datetime from string"""
    try:
        return datetime.strptime(dt_str, format_str)
    except (ValueError, TypeError):
        return None


def time_ago(dt: datetime) -> str:
    """Get human-readable time ago string"""
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif seconds < 2592000:  # 30 days
        days = int(seconds // 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    elif seconds < 31536000:  # 365 days
        months = int(seconds // 2592000)
        return f"{months} month{'s' if months != 1 else ''} ago"
    else:
        years = int(seconds // 31536000)
        return f"{years} year{'s' if years != 1 else ''} ago"


def slugify(text: str) -> str:
    """Convert text to URL-friendly slug"""
    # Convert to lowercase
    text = text.lower()
    # Replace spaces and special characters with hyphens
    text = re.sub(r'[^a-z0-9]+', '-', text)
    # Remove leading/trailing hyphens
    text = text.strip('-')
    # Remove multiple consecutive hyphens
    text = re.sub(r'-+', '-', text)
    return text


def extract_domain(url: str) -> Optional[str]:
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except Exception:
        return None


def is_valid_url(url: str) -> bool:
    """Check if URL is valid"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def calculate_percentage(part: Union[int, float, Decimal], total: Union[int, float, Decimal]) -> float:
    """Calculate percentage"""
    if total == 0:
        return 0.0
    return (float(part) / float(total)) * 100


def calculate_pagination(total: int, page: int, size: int) -> Dict[str, Any]:
    """Calculate pagination info"""
    pages = (total + size - 1) // size  # Ceiling division
    
    return {
        "total": total,
        "page": page,
        "size": size,
        "pages": pages,
        "has_previous": page > 1,
        "has_next": page < pages,
        "previous_page": page - 1 if page > 1 else None,
        "next_page": page + 1 if page < pages else None
    }


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """Merge multiple dictionaries"""
    result = {}
    for d in dicts:
        result.update(d)
    return result


def safe_get(dictionary: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get value from dictionary"""
    return dictionary.get(key, default)


def remove_none_values(data: Dict[str, Any]) -> Dict[str, Any]:
    """Remove None values from dictionary"""
    return {k: v for k, v in data.items() if v is not None}


def flatten_dict(data: Dict[str, Any], separator: str = ".") -> Dict[str, Any]:
    """Flatten nested dictionary"""
    def _flatten(obj: Any, parent_key: str = "") -> Dict[str, Any]:
        items = []
        if isinstance(obj, dict):
            for key, value in obj.items():
                new_key = f"{parent_key}{separator}{key}" if parent_key else key
                items.extend(_flatten(value, new_key).items())
        else:
            return {parent_key: obj}
        return dict(items)
    
    return _flatten(data)


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split list into chunks"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def deduplicate_list(lst: List[Any]) -> List[Any]:
    """Remove duplicates while preserving order"""
    seen = set()
    result = []
    for item in lst:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def calculate_age_from_birthdate(birthdate: datetime) -> int:
    """Calculate age from birthdate"""
    today = datetime.utcnow().date()
    birth_date = birthdate.date() if isinstance(birthdate, datetime) else birthdate
    
    age = today.year - birth_date.year
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    
    return max(0, age)


def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return filename.split('.')[-1].lower() if '.' in filename else ""


def get_file_size_human(size_bytes: int) -> str:
    """Convert file size to human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def mask_email(email: str) -> str:
    """Mask email address for privacy"""
    if '@' not in email:
        return email
    
    username, domain = email.split('@', 1)
    if len(username) <= 2:
        masked_username = username[0] + '*'
    else:
        masked_username = username[0] + '*' * (len(username) - 2) + username[-1]
    
    return f"{masked_username}@{domain}"


def mask_phone(phone: str) -> str:
    """Mask phone number for privacy"""
    if len(phone) <= 4:
        return '*' * len(phone)
    
    return phone[:2] + '*' * (len(phone) - 4) + phone[-2:]


def generate_color_from_string(text: str) -> str:
    """Generate consistent color hex code from string"""
    hash_value = hashlib.md5(text.encode()).hexdigest()
    return f"#{hash_value[:6]}"


def is_business_hours(dt: datetime = None, start_hour: int = 9, end_hour: int = 17) -> bool:
    """Check if datetime is within business hours (Monday-Friday)"""
    if dt is None:
        dt = datetime.utcnow()
    
    # Check if it's a weekday (Monday=0, Sunday=6)
    if dt.weekday() >= 5:  # Saturday or Sunday
        return False
    
    # Check if it's within business hours
    return start_hour <= dt.hour < end_hour


def calculate_commission(amount: Decimal, rate: float = 0.05) -> Decimal:
    """Calculate commission from amount"""
    return amount * Decimal(str(rate))


def generate_random_string(length: int = 32, use_uppercase: bool = True, use_digits: bool = True) -> str:
    """Generate random string"""
    characters = string.ascii_lowercase
    if use_uppercase:
        characters += string.ascii_uppercase
    if use_digits:
        characters += string.digits
    
    return ''.join(secrets.choice(characters) for _ in range(length))