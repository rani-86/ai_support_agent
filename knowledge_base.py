"""
knowledge_base.py
Static knowledge base documents — simulates a company's support docs.
In a real system, these would come from a database, Confluence, or S3.
"""

DOCUMENTS = [
    {
        "id": "doc_001",
        "category": "returns",
        "title": "Return & Refund Policy",
        "content": (
            "Our return policy allows customers to return any product within 30 days of purchase. "
            "Items must be unused and in original packaging. To initiate a return, visit our website "
            "and go to Orders > Return Item, or contact support with your order ID. "
            "Refunds are processed within 5-7 business days to the original payment method. "
            "Electronics have a 15-day return window. Perishables and customized items are non-returnable."
        )
    },
    {
        "id": "doc_002",
        "category": "shipping",
        "title": "Shipping & Delivery Information",
        "content": (
            "Standard shipping takes 5-7 business days and costs $4.99. "
            "Express shipping takes 2-3 business days and costs $12.99. "
            "Overnight shipping is available for $24.99. "
            "Orders above $50 qualify for free standard shipping. "
            "Orders placed before 2 PM EST are processed the same day. "
            "We ship to all 50 US states and 30+ international countries. "
            "International orders may incur customs duties."
        )
    },
    {
        "id": "doc_003",
        "category": "account",
        "title": "Account & Password Management",
        "content": (
            "To reset your password, click 'Forgot Password' on the login page. "
            "A reset link will be sent to your registered email within 2 minutes. "
            "For account lockout after 5 failed attempts, wait 30 minutes or contact support. "
            "To update your email address, go to Account Settings > Personal Info. "
            "Two-factor authentication (2FA) can be enabled under Account > Security. "
            "To delete your account, submit a request under Settings > Privacy > Delete Account."
        )
    },
    {
        "id": "doc_004",
        "category": "payment",
        "title": "Payment Methods & Billing",
        "content": (
            "We accept Visa, MasterCard, American Express, Discover, PayPal, Apple Pay, and Google Pay. "
            "All transactions are secured with 256-bit SSL encryption. "
            "For failed payments, ensure your billing address matches your card records. "
            "EMI options are available for orders above $200 with select bank cards. "
            "To update your payment method, go to Account > Payment Methods. "
            "Invoices are emailed automatically after each purchase."
        )
    },
    {
        "id": "doc_005",
        "category": "orders",
        "title": "Order Tracking & Management",
        "content": (
            "Track your order by visiting Orders > Track Package or using the tracking number in your confirmation email. "
            "Orders can be cancelled within 1 hour of placement if not yet processed. "
            "To modify an order (size, color, quantity), contact support immediately after placing. "
            "If your order shows 'delivered' but you haven't received it, wait 24 hours then contact support. "
            "Bulk orders above 50 units require a separate wholesale inquiry."
        )
    },
    {
        "id": "doc_006",
        "category": "warranty",
        "title": "Warranty & Product Guarantee",
        "content": (
            "All electronics come with a 1-year manufacturer warranty. "
            "Extended warranty of 2 years can be purchased at checkout. "
            "Warranty covers manufacturing defects but not physical damage or water damage. "
            "To file a warranty claim, go to Orders > Warranty Claim with proof of purchase. "
            "Furniture has a 5-year structural warranty. "
            "Clothing and accessories have a 90-day quality guarantee."
        )
    },
    {
        "id": "doc_007",
        "category": "promotions",
        "title": "Discounts, Coupons & Loyalty Program",
        "content": (
            "Use coupon codes at checkout under 'Apply Promo Code'. "
            "Coupons cannot be combined unless stated otherwise. "
            "Our loyalty program awards 1 point per $1 spent. 100 points = $1 discount. "
            "New customers get 10% off their first order with code WELCOME10. "
            "Subscribe to our newsletter for exclusive weekly deals. "
            "Student discounts of 15% are available with a verified .edu email."
        )
    },
    {
        "id": "doc_008",
        "category": "contact",
        "title": "Contact & Support Channels",
        "content": (
            "Customer support is available Monday to Friday, 9 AM to 6 PM EST. "
            "Email support: support@shopexample.com — response within 24 hours. "
            "Live chat is available on our website during business hours. "
            "Phone support: 1-800-555-0199. "
            "For urgent issues, use the priority support ticket system in your account dashboard. "
            "Social media support is available on Twitter @ShopExampleHelp."
        )
    },
]
