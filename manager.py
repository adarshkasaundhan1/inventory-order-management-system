from database import get_connection
from models import Product, InsufficientStockError


class InventoryManager:
    def __init__(self):
        self.conn = get_connection()

    def add_product(self, product):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
            (product.name, product.category, product.price, product.stock)
        )
        self.conn.commit()
        return cursor.lastrowid

    def view_products(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, category, price, stock FROM products")
        rows = cursor.fetchall()
        return [Product(name=r[1], category=r[2], price=r[3], stock=r[4], product_id=r[0]) for r in rows]

    def place_order(self, customer_name, items):
        """
        Places a multi-item order atomically using a SQL transaction.
        If any item is out of stock, the entire transaction rolls back.
        """
        cursor = self.conn.cursor()
        try:
            total_amount = 0.0

            # Step 1: Validate stock for all items and calculate total
            for item in items:
                cursor.execute("SELECT name, price, stock FROM products WHERE id = ?", (item.product_id,))
                row = cursor.fetchone()

                if row is None:
                    raise ValueError(f"Product ID {item.product_id} does not exist.")

                name, price, stock = row
                if item.quantity <= 0:
                    raise ValueError("Quantity must be greater than zero.")
                if stock < item.quantity:
                    raise InsufficientStockError(
                        f"Insufficient stock for '{name}'. Available: {stock}, Requested: {item.quantity}"
                    )

                total_amount += price * item.quantity

            # Step 2: Create order record
            cursor.execute(
                "INSERT INTO orders (customer_name, total_amount) VALUES (?, ?)",
                (customer_name, total_amount)
            )
            order_id = cursor.lastrowid

            # Step 3: Insert order items & deduct stock
            for item in items:
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                    (order_id, item.product_id, item.quantity)
                )
                cursor.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (item.quantity, item.product_id)
                )

            self.conn.commit()
            return order_id, total_amount

        except Exception as e:
            self.conn.rollback()
            raise e

    def get_low_stock_products(self, threshold=10):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, name, category, price, stock FROM products WHERE stock < ? ORDER BY stock ASC",
            (threshold,)
        )
        rows = cursor.fetchall()
        return [Product(name=r[1], category=r[2], price=r[3], stock=r[4], product_id=r[0]) for r in rows]

    def get_sales_report(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT p.category,
                   SUM(oi.quantity) AS total_units_sold,
                   SUM(oi.quantity * p.price) AS total_revenue
            FROM order_items oi
            INNER JOIN products p ON oi.product_id = p.id
            GROUP BY p.category
            ORDER BY total_revenue DESC
        """)
        return cursor.fetchall()

    def close(self):
        self.conn.close()