"""
Custom exceptions for the application
"""
from typing import Optional, Any, Dict
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception"""
    
    def __init__(
        self, 
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail: Any = None,
        headers: Optional[Dict[str, str]] = None,
        error_code: Optional[str] = None
    ) -> None:
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code


class UserNotFoundException(AppException):
    """Raised when user is not found"""
    
    def __init__(self, user_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
            error_code="USER_NOT_FOUND"
        )


class UserAlreadyExistsException(AppException):
    """Raised when trying to create a user that already exists"""
    
    def __init__(self, email: str) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email {email} already exists",
            error_code="USER_ALREADY_EXISTS"
        )


class InvalidCredentialsException(AppException):
    """Raised when login credentials are invalid"""
    
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            error_code="INVALID_CREDENTIALS"
        )


class InsufficientPermissionsException(AppException):
    """Raised when user doesn't have required permissions"""
    
    def __init__(self, required_role: str) -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Insufficient permissions. Required role: {required_role}",
            error_code="INSUFFICIENT_PERMISSIONS"
        )


class ProductNotFoundException(AppException):
    """Raised when product is not found"""
    
    def __init__(self, product_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
            error_code="PRODUCT_NOT_FOUND"
        )


class ProductNotAvailableException(AppException):
    """Raised when product is not available for purchase"""
    
    def __init__(self, product_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Product with id {product_id} is not available",
            error_code="PRODUCT_NOT_AVAILABLE"
        )


class InsufficientProductQuantityException(AppException):
    """Raised when there's not enough product quantity"""
    
    def __init__(self, product_id: int, requested: int, available: int) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient quantity for product {product_id}. "
                   f"Requested: {requested}, Available: {available}",
            error_code="INSUFFICIENT_QUANTITY"
        )


class OrderNotFoundException(AppException):
    """Raised when order is not found"""
    
    def __init__(self, order_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with id {order_id} not found",
            error_code="ORDER_NOT_FOUND"
        )


class InvalidOrderStatusException(AppException):
    """Raised when trying to perform an invalid operation on order status"""
    
    def __init__(self, order_id: int, current_status: str, target_status: str) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot change order {order_id} status from {current_status} to {target_status}",
            error_code="INVALID_ORDER_STATUS"
        )


class TransactionNotFoundException(AppException):
    """Raised when transaction is not found"""
    
    def __init__(self, transaction_id: str) -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction with id {transaction_id} not found",
            error_code="TRANSACTION_NOT_FOUND"
        )


class PaymentFailedException(AppException):
    """Raised when payment processing fails"""
    
    def __init__(self, message: str = "Payment processing failed") -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message,
            error_code="PAYMENT_FAILED"
        )


class InsufficientFundsException(AppException):
    """Raised when user has insufficient funds"""
    
    def __init__(self, balance: float, required: float) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient funds. Balance: ${balance:.2f}, Required: ${required:.2f}",
            error_code="INSUFFICIENT_FUNDS"
        )


class FileUploadException(AppException):
    """Raised when file upload fails"""
    
    def __init__(self, message: str) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File upload failed: {message}",
            error_code="FILE_UPLOAD_FAILED"
        )


class ValidationError(AppException):
    """Raised when data validation fails"""
    
    def __init__(self, field: str, message: str) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error in field '{field}': {message}",
            error_code="VALIDATION_ERROR"
        )


class RateLimitExceededException(AppException):
    """Raised when rate limit is exceeded"""
    
    def __init__(self, limit: int, window: int) -> None:
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {limit} requests per {window} seconds",
            error_code="RATE_LIMIT_EXCEEDED"
        )


class DatabaseException(AppException):
    """Raised when database operation fails"""
    
    def __init__(self, message: str) -> None:
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {message}",
            error_code="DATABASE_ERROR"
        )


class ExternalServiceException(AppException):
    """Raised when external service call fails"""
    
    def __init__(self, service: str, message: str) -> None:
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"External service error ({service}): {message}",
            error_code="EXTERNAL_SERVICE_ERROR"
        )
