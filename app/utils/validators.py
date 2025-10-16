import re
from typing import Any, List, Optional
from urllib.parse import urlparse
from decimal import Decimal, InvalidOperation
from datetime import datetime


def is_valid_email(email: str) -> bool:
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def is_valid_username(username: str) -> bool:
    """Validate username (3-50 chars, alphanumeric + underscore)"""
    if not username or len(username) < 3 or len(username) > 50:
        return False
    pattern = r'^[a-zA-Z0-9_]+$'
    return bool(re.match(pattern, username))


def is_valid_password(password: str) -> tuple[bool, List[str]]:
    """Validate password strength"""
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    if len(password) > 128:
        errors.append("Password must not exceed 128 characters")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one digit")
    
    if not re.search(r'[!@#$%^&*(),.?"{}|<>]', password):
        errors.append("Password must contain at least one special character")
    
    # Check for common weak passwords
    weak_passwords = [
        'password', '12345678', 'qwerty', 'abc123', 
        'password123', 'admin', 'letmein', 'welcome'
    ]
    if password.lower() in weak_passwords:
        errors.append("Password is too common")
    
    return len(errors) == 0, errors


def is_valid_phone(phone: str) -> bool:
    """Validate phone number (basic international format)"""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if it has between 10 and 15 digits
    return 10 <= len(digits_only) <= 15


def is_valid_url(url: str) -> bool:
    """Validate URL"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
    except Exception:
        return False


def is_valid_price(price: Any) -> bool:
    """Validate price (positive decimal with max 2 decimal places)"""
    try:
        decimal_price = Decimal(str(price))
        return decimal_price > 0 and decimal_price.as_tuple().exponent >= -2
    except (InvalidOperation, ValueError, TypeError):
        return False


def is_valid_quantity(quantity: Any) -> bool:
    """Validate quantity (positive integer)"""
    try:
        int_quantity = int(quantity)
        return int_quantity > 0
    except (ValueError, TypeError):
        return False


def is_valid_currency_code(currency: str) -> bool:
    """Validate currency code (3-letter ISO 4217)"""
    if not currency or len(currency) != 3:
        return False
    
    # Common currency codes
    valid_currencies = {
        'KZT', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'CNY',
        'SEK', 'NZD', 'MXN', 'SGD', 'HKD', 'NOK', 'TRY', 'RUB',
        'INR', 'BRL', 'ZAR', 'KRW', 'PLN', 'CZK', 'HUF', 'ILS',
        'CLP', 'PHP', 'AED', 'COP', 'SAR', 'MYR', 'RON', 'THB'
    }
    
    return currency.upper() in valid_currencies


def is_valid_image_file(filename: str, content_type: str) -> tuple[bool, str]:
    """Validate image file"""
    if not filename:
        return False, "Filename is required"
    
    # Check file extension
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    file_ext = filename.lower().split('.')[-1] if '.' in filename else ''
    if f'.{file_ext}' not in allowed_extensions:
        return False, f"File extension .{file_ext} not allowed"
    
    # Check content type
    allowed_types = {
        'image/jpeg', 'image/jpg', 'image/png', 
        'image/gif', 'image/webp'
    }
    if content_type not in allowed_types:
        return False, f"Content type {content_type} not allowed"
    
    return True, ""


def is_valid_document_file(filename: str, content_type: str) -> tuple[bool, str]:
    """Validate document file"""
    if not filename:
        return False, "Filename is required"
    
    # Check file extension
    allowed_extensions = {'.pdf', '.txt', '.doc', '.docx'}
    file_ext = filename.lower().split('.')[-1] if '.' in filename else ''
    if f'.{file_ext}' not in allowed_extensions:
        return False, f"File extension .{file_ext} not allowed"
    
    # Check content type
    allowed_types = {
        'application/pdf', 'text/plain', 
        'application/msword', 
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    }
    if content_type not in allowed_types:
        return False, f"Content type {content_type} not allowed"
    
    return True, ""


def is_valid_file_size(size: int, max_size_mb: int = 10) -> tuple[bool, str]:
    """Validate file size"""
    max_size_bytes = max_size_mb * 1024 * 1024
    if size > max_size_bytes:
        return False, f"File size exceeds {max_size_mb}MB limit"
    return True, ""


def is_valid_slug(slug: str) -> bool:
    """Validate URL slug"""
    if not slug or len(slug) > 100:
        return False
    pattern = r'^[a-z0-9-]+$'
    return bool(re.match(pattern, slug)) and not slug.startswith('-') and not slug.endswith('-')


def is_valid_hex_color(color: str) -> bool:
    """Validate hex color code"""
    if not color:
        return False
    pattern = r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$'
    return bool(re.match(pattern, color))


def is_valid_date_range(start_date: datetime, end_date: datetime) -> tuple[bool, str]:
    """Validate date range"""
    if start_date >= end_date:
        return False, "Start date must be before end date"
    
    # Check if dates are not too far in the future
    max_future_date = datetime.utcnow().replace(year=datetime.utcnow().year + 10)
    if end_date > max_future_date:
        return False, "End date is too far in the future"
    
    return True, ""


def is_valid_pagination(page: int, size: int) -> tuple[bool, str]:
    """Validate pagination parameters"""
    if page < 1:
        return False, "Page number must be at least 1"
    
    if size < 1:
        return False, "Page size must be at least 1"
    
    if size > 100:
        return False, "Page size cannot exceed 100"
    
    return True, ""


def is_valid_sort_field(field: str, allowed_fields: List[str]) -> tuple[bool, str]:
    """Validate sort field"""
    if field not in allowed_fields:
        return False, f"Sort field must be one of: {', '.join(allowed_fields)}"
    return True, ""


def is_valid_sort_order(order: str) -> tuple[bool, str]:
    """Validate sort order"""
    if order.lower() not in ['asc', 'desc']:
        return False, "Sort order must be 'asc' or 'desc'"
    return True, ""


def is_valid_game_title(title: str) -> tuple[bool, str]:
    """Validate game title"""
    if not title or len(title.strip()) < 2:
        return False, "Game title must be at least 2 characters long"
    
    if len(title) > 255:
        return False, "Game title cannot exceed 255 characters"
    
    # Check for valid characters (letters, numbers, spaces, common punctuation)
    pattern = r'^[a-zA-Z0-9\s\-_.:()\[\]&!]+$'
    if not re.match(pattern, title):
        return False, "Game title contains invalid characters"
    
    return True, ""


def is_valid_product_title(title: str) -> tuple[bool, str]:
    """Validate product title"""
    if not title or len(title.strip()) < 5:
        return False, "Product title must be at least 5 characters long"
    
    if len(title) > 255:
        return False, "Product title cannot exceed 255 characters"
    
    # Check for spam-like patterns
    spam_patterns = [
        r'(.)\1{4,}',  # Repeated characters (more than 4)
        r'[!]{3,}',    # Multiple exclamation marks
        r'[$]{2,}',    # Multiple dollar signs
        r'\b(CHEAP|FREE|SALE|BUY NOW)\b.*\b(CHEAP|FREE|SALE|BUY NOW)\b'  # Repeated spam words
    ]
    
    for pattern in spam_patterns:
        if re.search(pattern, title.upper()):
            return False, "Product title appears to be spam"
    
    return True, ""


def is_valid_description(description: str, min_length: int = 10, max_length: int = 5000) -> tuple[bool, str]:
    """Validate description text"""
    if not description:
        return True, ""  # Description is optional
    
    if len(description.strip()) < min_length:
        return False, f"Description must be at least {min_length} characters long"
    
    if len(description) > max_length:
        return False, f"Description cannot exceed {max_length} characters"
    
    return True, ""


def is_valid_server_region(region: str) -> tuple[bool, str]:
    """Validate server region"""
    if not region:
        return True, ""  # Region is optional
    
    if len(region.strip()) < 2:
        return False, "Server region must be at least 2 characters long"
    
    if len(region) > 100:
        return False, "Server region cannot exceed 100 characters"
    
    # Common server regions
    common_regions = {
        'na', 'eu', 'asia', 'oce', 'sa', 'africa', 'us', 'europe', 
        'north america', 'south america', 'oceania', 'asia pacific',
        'east', 'west', 'central', 'global', 'worldwide'
    }
    
    # Check if it's a common region or follows pattern
    region_lower = region.lower().strip()
    if (region_lower in common_regions or 
        any(common in region_lower for common in common_regions) or
        re.match(r'^[a-zA-Z\s\-_]+$', region)):
        return True, ""
    
    return False, "Invalid server region format"


def validate_search_query(query: str) -> tuple[bool, str]:
    """Validate search query"""
    if not query:
        return True, ""  # Empty query is allowed
    
    if len(query.strip()) < 2:
        return False, "Search query must be at least 2 characters long"
    
    if len(query) > 200:
        return False, "Search query cannot exceed 200 characters"
    
    # Check for SQL injection patterns
    suspicious_patterns = [
        r'(union|select|insert|update|delete|drop|create|alter)\s',
        r'[\';]',  # SQL quotes and semicolons
        r'--',        # SQL comments
        r'/\*.*\*/',  # SQL block comments
    ]
    
    for pattern in suspicious_patterns:
        if re.search(pattern, query.lower()):
            return False, "Search query contains invalid characters"
    
    return True, ""


def is_valid_order_notes(notes: str) -> tuple[bool, str]:
    """Validate order notes"""
    if not notes:
        return True, ""  # Notes are optional
    
    if len(notes) > 1000:
        return False, "Notes cannot exceed 1000 characters"
    
    return True, ""


def is_valid_delivery_info(info: str) -> tuple[bool, str]:
    """Validate delivery information"""
    if not info:
        return True, ""  # Delivery info is optional
    
    if len(info) > 2000:
        return False, "Delivery information cannot exceed 2000 characters"
    
    return True, ""