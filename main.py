from database import init_db
from models import Product, OrderItem, InsufficientStockError
from manager import InventoryManager


def show_menu():
    print("\n=== INVENTORY & ORDER MANAGEMENT SYSTEM ===")
    print("1. Add New Product")
    print("2. View All Products")
    print("3. Place Customer Order")
    print("4. Check Low-Stock Alerts (< 10 units)")
    print("5. View Category Sales Report")
    print("6. Exit")


def main():
    init_db()
    manager = InventoryManager()

    while True:
        show_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            try:
                name = input("Product Name: ").strip()
                category = input("Category: ").strip()
                price = float(input("Price (₹): "))
                stock = int(input("Initial Stock: "))
                product = Product(name, category, price, stock)
                pid = manager.add_product(product)
                print(f"Product added successfully with ID: {pid}")
            except Exception as e:
                print(f"Error adding product: {e}")

        elif choice == "2":
            products = manager.view_products()
            if not products:
                print("No products found.")
            else:
                print("\n--- Product Inventory ---")
                for p in products:
                    print(p)

        elif choice == "3":
            customer_name = input("Customer Name: ").strip()
            items = []
            while True:
                try:
                    pid = int(input("Enter Product ID (or 0 to finish): "))
                    if pid == 0:
                        break
                    qty = int(input("Enter Quantity: "))
                    items.append(OrderItem(pid, qty))
                except ValueError:
                    print("Please enter valid numbers.")

            if not items:
                print("Order cancelled (no items added).")
                continue

            try:
                order_id, total = manager.place_order(customer_name, items)
                print(f"Order #{order_id} placed successfully! Total Bill: ₹{total:.2f}")
            except (InsufficientStockError, ValueError) as e:
                print(f"Order Failed (Rolled Back): {e}")

        elif choice == "4":
            low_stock = manager.get_low_stock_products()
            if not low_stock:
                print("All products have sufficient stock.")
            else:
                print("\n--- Low Stock Alert (< 10 units) ---")
                for p in low_stock:
                    print(p)

        elif choice == "5":
            report = manager.get_sales_report()
            if not report:
                print("No sales recorded yet.")
            else:
                print("\n--- Sales Report by Category ---")
                for category, units, revenue in report:
                    print(f"Category: {category} | Units Sold: {units} | Revenue: ₹{revenue:.2f}")

        elif choice == "6":
            manager.close()
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please select 1-6.")


if __name__ == "__main__":
    main()