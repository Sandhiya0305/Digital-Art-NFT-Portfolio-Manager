"""
Payment Service for simulating payment processing
Supports Razorpay and other payment gateways
"""
import razorpay
import os
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

# Razorpay configuration (use test keys for simulation)
RAZORPAY_KEY_ID = os.getenv('RAZORPAY_KEY_ID', 'rzp_test_1DP5mmOlF5G5ag')
RAZORPAY_KEY_SECRET = os.getenv('RAZORPAY_KEY_SECRET', 'test_secret_key')

# Initialize Razorpay client (for simulation, we'll use mock responses)
try:
    razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
except Exception:
    razorpay_client = None


class PaymentService:
    """Service for handling payment simulations"""
    
    @staticmethod
    def create_payment_order(amount: float, currency: str = 'INR', 
                           artwork_id: str = None, buyer_id: str = None) -> Dict:
        """
        Create a payment order for simulation
        
        Args:
            amount: Payment amount
            currency: Currency code (default: INR)
            artwork_id: Related artwork ID
            buyer_id: Buyer user ID
            
        Returns:
            Dictionary with payment order details
        """
        order_id = f"order_{uuid.uuid4().hex[:16]}"
        payment_id = f"pay_{uuid.uuid4().hex[:16]}"
        
        # Convert amount to paise (smallest currency unit for INR)
        amount_in_paise = int(amount * 100)
        
        # Simulate payment order creation
        payment_order = {
            'order_id': order_id,
            'payment_id': payment_id,
            'amount': amount,
            'amount_in_paise': amount_in_paise,
            'currency': currency,
            'status': 'created',
            'payment_method': 'razorpay',
            'created_at': datetime.utcnow().isoformat(),
            'artwork_id': artwork_id,
            'buyer_id': buyer_id,
            'payment_link': f'/api/artworks/payments/{payment_id}/process/',
            'razorpay_order_id': order_id,
            'razorpay_key_id': RAZORPAY_KEY_ID,
        }
        
        # If Razorpay client is available, create actual order (for production)
        if razorpay_client:
            try:
                razorpay_order = razorpay_client.order.create({
                    'amount': amount_in_paise,
                    'currency': currency,
                    'receipt': order_id,
                    'notes': {
                        'artwork_id': artwork_id,
                        'buyer_id': buyer_id
                    }
                })
                payment_order['razorpay_order_id'] = razorpay_order['id']
                payment_order['razorpay_order'] = razorpay_order
            except Exception as e:
                print(f"Razorpay order creation failed (using simulation): {e}")
        
        return payment_order
    
    @staticmethod
    def simulate_payment_processing(payment_id: str, payment_method: str = 'razorpay') -> Dict:
        """
        Simulate payment processing
        
        Args:
            payment_id: Payment ID
            payment_method: Payment method (razorpay, card, upi, etc.)
            
        Returns:
            Dictionary with payment processing result
        """
        # Simulate payment processing delay
        import time
        time.sleep(0.5)  # Simulate processing time
        
        # Simulate successful payment (in real scenario, verify with payment gateway)
        payment_result = {
            'payment_id': payment_id,
            'status': 'success',
            'payment_method': payment_method,
            'transaction_id': f"txn_{uuid.uuid4().hex[:16]}",
            'processed_at': datetime.utcnow().isoformat(),
            'message': 'Payment processed successfully'
        }
        
        return payment_result
    
    @staticmethod
    def get_payment_methods() -> list:
        """
        Get available payment methods
        
        Returns:
            List of available payment methods
        """
        return [
            {
                'id': 'razorpay',
                'name': 'Razorpay',
                'description': 'Pay using Razorpay (Cards, UPI, Netbanking, Wallets)',
                'icon': '💳',
                'supported_methods': ['card', 'upi', 'netbanking', 'wallet']
            },
            {
                'id': 'card',
                'name': 'Credit/Debit Card',
                'description': 'Pay using Visa, Mastercard, or RuPay',
                'icon': '💳',
                'supported_methods': ['visa', 'mastercard', 'rupay']
            },
            {
                'id': 'upi',
                'name': 'UPI',
                'description': 'Pay using UPI (Google Pay, PhonePe, Paytm)',
                'icon': '📱',
                'supported_methods': ['google_pay', 'phonepe', 'paytm']
            }
        ]
    
    @staticmethod
    def format_payment_notification(payment_order: Dict, artwork_title: str) -> str:
        """
        Format payment information for notification message
        
        Args:
            payment_order: Payment order dictionary
            artwork_title: Title of the artwork
            
        Returns:
            Formatted notification message with payment details
        """
        amount = payment_order.get('amount', 0)
        payment_id = payment_order.get('payment_id', '')
        payment_link = payment_order.get('payment_link', '')
        
        message = f"""
Your bid for "{artwork_title}" has been accepted! 

💰 Payment Details:
• Amount: ${amount:.2f}
• Payment ID: {payment_id}
• Status: Payment Required

💳 Payment Method: Razorpay
You can pay using:
  - Credit/Debit Cards
  - UPI (Google Pay, PhonePe, Paytm)
  - Net Banking
  - Digital Wallets

🔗 Complete your payment: {payment_link}

Note: This is a simulation. In production, you would be redirected to Razorpay's secure payment page.
        """.strip()
        
        return message

