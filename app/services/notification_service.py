from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
from datetime import datetime
import json

from app.core.config import settings
from app.models.user import User
from app.models.order import Order


class NotificationService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.emails_from = settings.EMAILS_FROM_EMAIL
        self.emails_from_name = settings.EMAILS_FROM_NAME
    
    async def send_email(
        self, 
        *, 
        to_email: str, 
        subject: str, 
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """Send email notification"""
        try:
            # In a real implementation, this would use aiosmtplib or similar
            # For now, we'll just log the email
            print(f"📧 Email to {to_email}:")
            print(f"Subject: {subject}")
            print(f"Content: {html_content[:100]}...")
            
            # Simulate email sending delay
            await asyncio.sleep(0.1)
            
            return True
            
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False
    
    async def send_welcome_email(self, *, user: User) -> bool:
        """Send welcome email to new user"""
        subject = f"Welcome to {settings.PROJECT_NAME}!"
        html_content = f"""
        <html>
        <body>
            <h2>Welcome to {settings.PROJECT_NAME}, {user.first_name or user.username}!</h2>
            <p>Thank you for joining our virtual goods marketplace.</p>
            <p>Your account has been created successfully. You can now:</p>
            <ul>
                <li>Browse and purchase virtual goods</li>
                <li>Sell your own digital items</li>
                <li>Manage your orders and transactions</li>
            </ul>
            <p>If you have any questions, feel free to contact our support team.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=user.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_email_verification(
        self, 
        *, 
        user: User, 
        verification_token: str
    ) -> bool:
        """Send email verification"""
        subject = "Please verify your email address"
        verification_url = f"https://your-domain.com/verify-email?token={verification_token}"
        
        html_content = f"""
        <html>
        <body>
            <h2>Email Verification</h2>
            <p>Hello {user.first_name or user.username},</p>
            <p>Please click the link below to verify your email address:</p>
            <p><a href="{verification_url}">Verify Email Address</a></p>
            <p>This link will expire in 24 hours.</p>
            <p>If you didn't create an account, please ignore this email.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=user.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_password_reset_email(
        self, 
        *, 
        user: User, 
        reset_token: str
    ) -> bool:
        """Send password reset email"""
        subject = "Password Reset Request"
        reset_url = f"https://your-domain.com/reset-password?token={reset_token}"
        
        html_content = f"""
        <html>
        <body>
            <h2>Password Reset</h2>
            <p>Hello {user.first_name or user.username},</p>
            <p>You requested a password reset. Click the link below to set a new password:</p>
            <p><a href="{reset_url}">Reset Password</a></p>
            <p>This link will expire in 1 hour.</p>
            <p>If you didn't request this reset, please ignore this email.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=user.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_order_confirmation(
        self, 
        *, 
        order: Order, 
        buyer: User, 
        seller: User
    ) -> bool:
        """Send order confirmation to buyer"""
        subject = f"Order Confirmation - {order.order_number}"
        
        html_content = f"""
        <html>
        <body>
            <h2>Order Confirmation</h2>
            <p>Hello {buyer.first_name or buyer.username},</p>
            <p>Your order has been confirmed!</p>
            
            <h3>Order Details:</h3>
            <ul>
                <li><strong>Order Number:</strong> {order.order_number}</li>
                <li><strong>Total Amount:</strong> {order.currency} {order.total_amount}</li>
                <li><strong>Seller:</strong> {seller.username}</li>
                <li><strong>Status:</strong> {order.status}</li>
            </ul>
            
            <p>We'll notify you when your order is ready for delivery.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=buyer.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_new_order_notification(
        self, 
        *, 
        order: Order, 
        buyer: User, 
        seller: User
    ) -> bool:
        """Send new order notification to seller"""
        subject = f"New Order Received - {order.order_number}"
        
        html_content = f"""
        <html>
        <body>
            <h2>New Order Received</h2>
            <p>Hello {seller.first_name or seller.username},</p>
            <p>You have received a new order!</p>
            
            <h3>Order Details:</h3>
            <ul>
                <li><strong>Order Number:</strong> {order.order_number}</li>
                <li><strong>Total Amount:</strong> {order.currency} {order.total_amount}</li>
                <li><strong>Buyer:</strong> {buyer.username}</li>
                <li><strong>Quantity:</strong> {order.quantity}</li>
            </ul>
            
            <p>Please log in to your dashboard to manage this order.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=seller.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_order_delivered_notification(
        self, 
        *, 
        order: Order, 
        buyer: User
    ) -> bool:
        """Send order delivered notification to buyer"""
        subject = f"Order Delivered - {order.order_number}"
        
        html_content = f"""
        <html>
        <body>
            <h2>Order Delivered</h2>
            <p>Hello {buyer.first_name or buyer.username},</p>
            <p>Your order has been delivered!</p>
            
            <h3>Order Details:</h3>
            <ul>
                <li><strong>Order Number:</strong> {order.order_number}</li>
                <li><strong>Total Amount:</strong> {order.currency} {order.total_amount}</li>
                <li><strong>Delivery Info:</strong> {order.delivery_info or 'Check your account'}</li>
            </ul>
            
            <p>If you have any issues, please contact the seller or our support team.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=buyer.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_payment_confirmation(
        self, 
        *, 
        order: Order, 
        buyer: User, 
        transaction_id: str
    ) -> bool:
        """Send payment confirmation email"""
        subject = f"Payment Confirmed - {order.order_number}"
        
        html_content = f"""
        <html>
        <body>
            <h2>Payment Confirmed</h2>
            <p>Hello {buyer.first_name or buyer.username},</p>
            <p>Your payment has been confirmed!</p>
            
            <h3>Payment Details:</h3>
            <ul>
                <li><strong>Order Number:</strong> {order.order_number}</li>
                <li><strong>Amount Paid:</strong> {order.currency} {order.total_amount}</li>
                <li><strong>Transaction ID:</strong> {transaction_id}</li>
                <li><strong>Payment Date:</strong> {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</li>
            </ul>
            
            <p>The seller has been notified and will process your order soon.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=buyer.email,
            subject=subject,
            html_content=html_content
        )
    
    async def send_bulk_notification(
        self, 
        *, 
        user_emails: List[str], 
        subject: str, 
        html_content: str
    ) -> Dict[str, bool]:
        """Send bulk notifications"""
        results = {}
        
        # Send emails concurrently but with some rate limiting
        semaphore = asyncio.Semaphore(10)  # Max 10 concurrent emails
        
        async def send_single_email(email: str) -> bool:
            async with semaphore:
                return await self.send_email(
                    to_email=email,
                    subject=subject,
                    html_content=html_content
                )
        
        tasks = [send_single_email(email) for email in user_emails]
        email_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, email in enumerate(user_emails):
            result = email_results[i]
            results[email] = result if isinstance(result, bool) else False
        
        return results
    
    async def send_system_notification(
        self, 
        *, 
        message: str, 
        notification_type: str = "info",
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send system notification (could be email, webhook, etc.)"""
        try:
            # In a real implementation, this could send to:
            # - Admin email
            # - Slack webhook
            # - Discord webhook
            # - System logs
            # - Monitoring service
            
            print(f"🔔 System Notification [{notification_type.upper()}]: {message}")
            if metadata:
                print(f"Metadata: {json.dumps(metadata, indent=2)}")
            
            return True
            
        except Exception as e:
            print(f"Failed to send system notification: {str(e)}")
            return False
    
    async def notify_low_stock(
        self, 
        *, 
        product_title: str, 
        current_quantity: int, 
        seller: User
    ) -> bool:
        """Notify seller about low stock"""
        subject = f"Low Stock Alert - {product_title}"
        
        html_content = f"""
        <html>
        <body>
            <h2>Low Stock Alert</h2>
            <p>Hello {seller.first_name or seller.username},</p>
            <p>Your product <strong>{product_title}</strong> is running low on stock.</p>
            <p>Current quantity: <strong>{current_quantity}</strong></p>
            <p>Consider updating your inventory to avoid missing sales.</p>
            <p>Best regards,<br>{settings.PROJECT_NAME} Team</p>
        </body>
        </html>
        """
        
        return await self.send_email(
            to_email=seller.email,
            subject=subject,
            html_content=html_content
        )


# Create service instance
notification_service = NotificationService()