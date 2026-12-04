class InsufficientStockError(Exception):
    """Raised when requested quantity exceeds available stock."""
    pass


class Product:
    def __init__(self, name, category, price, stock, product_id=None):
        self.id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.stock = stock

    def __str__(self):
        return f"[{self.id}] {self.name} ({self.category}) | Price: ₹{self.price:.2f} | Stock: {self.stock}"


class OrderItem:
    def __init__(self, product_id, quantity):
        self.product_id = product_id
        self.quantity = quantity