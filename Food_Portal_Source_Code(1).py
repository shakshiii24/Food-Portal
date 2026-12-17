# FOOD PORTAL - CLASS XII COMPUTER SCIENCE PROJECT
# Python + MySQL | Menu management, ordering, history and feedback

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD"
}
ADMIN_PASSWORD = "food123"  # Change this before using the project.

def connect_database():
    """Create the database if needed and return a connection."""
    setup = mysql.connector.connect(**DB_CONFIG)
    setup_cursor = setup.cursor()
    setup_cursor.execute("CREATE DATABASE IF NOT EXISTS food_portal")
    setup_cursor.close()
    setup.close()

    config = DB_CONFIG.copy()
    config["database"] = "food_portal"
    return mysql.connector.connect(**config)

con = connect_database()
cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS menu_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(50) NOT NULL,
    category VARCHAR(25) NOT NULL,
    price DECIMAL(8,2) NOT NULL,
    available CHAR(1) DEFAULT 'Y'
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(40) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    address VARCHAR(150) NOT NULL,
    item_id INT NOT NULL,
    item_name VARCHAR(50) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(8,2) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    order_status VARCHAR(15) DEFAULT 'PLACED'
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(40) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    comments VARCHAR(250) NOT NULL
)
""")
con.commit()

def add_food():
    print("\n--- ADD FOOD ITEM ---")
    name = input("Food name: ").strip()
    category = input("Category (Main Course/Snack/Dessert/Drink): ").strip()
    price = float(input("Price (Rs.): "))
    if not name or price <= 0:
        print("Enter a valid name and positive price.")
        return
    cur.execute(
        "INSERT INTO menu_items (item_name, category, price) VALUES (%s,%s,%s)",
        (name, category, price)
    )
    con.commit()
    print("Food item added successfully. Item ID:", cur.lastrowid)

def display_menu():
    cur.execute(
        "SELECT item_id, item_name, category, price FROM menu_items "
        "WHERE available='Y' ORDER BY item_id"
    )
    rows = cur.fetchall()
    print("\n----------- FOOD MENU -----------")
    if not rows:
        print("Menu is currently empty.")
    for row in rows:
        print("ID:", row[0], "|", row[1], "|", row[2], "| Rs.", row[3])

def update_food():
    display_menu()
    item_id = int(input("Enter item ID to update: "))
    print("1. Change name  2. Change category  3. Change price")
    choice = input("Enter choice: ").strip()
    if choice == "1":
        value = input("New food name: ").strip()
        sql = "UPDATE menu_items SET item_name=%s WHERE item_id=%s"
    elif choice == "2":
        value = input("New category: ").strip()
        sql = "UPDATE menu_items SET category=%s WHERE item_id=%s"
    elif choice == "3":
        value = float(input("New price: "))
        if value <= 0:
            print("Price must be positive.")
            return
        sql = "UPDATE menu_items SET price=%s WHERE item_id=%s"
    else:
        print("Invalid choice.")
        return
    cur.execute(sql, (value, item_id))
    con.commit()
    print("Food item updated." if cur.rowcount else "Item ID not found.")

def delete_food():
    display_menu()
    item_id = int(input("Enter item ID to remove: "))
    cur.execute("UPDATE menu_items SET available='N' WHERE item_id=%s", (item_id,))
    con.commit()
    print("Food item removed from menu." if cur.rowcount else "Item ID not found.")

def view_all_orders():
    cur.execute(
        "SELECT order_id, customer_name, phone, item_name, quantity, "
        "total_amount, order_status FROM orders ORDER BY order_id DESC"
    )
    rows = cur.fetchall()
    print("\n----------- ALL ORDERS -----------")
    if not rows:
        print("No orders available.")
    for row in rows:
        print(row)

def admin_panel():
    password = input("Enter admin password: ")
    if password != ADMIN_PASSWORD:
        print("Incorrect password.")
        return
    while True:
        print("\n========== ADMIN PANEL ==========")
        print("1. Add food item")
        print("2. Display menu")
        print("3. Update food item")
        print("4. Remove food item")
        print("5. View all orders")
        print("6. Logout")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            add_food()
        elif choice == "2":
            display_menu()
        elif choice == "3":
            update_food()
        elif choice == "4":
            delete_food()
        elif choice == "5":
            view_all_orders()
        elif choice == "6":
            print("Admin logged out.")
            break
        else:
            print("Invalid choice.")

def place_order():
    display_menu()
    item_id = int(input("\nEnter food item ID: "))
    quantity = int(input("Enter quantity: "))
    if quantity <= 0:
        print("Quantity must be greater than zero.")
        return
    cur.execute(
        "SELECT item_name, price FROM menu_items "
        "WHERE item_id=%s AND available='Y'", (item_id,)
    )
    item = cur.fetchone()
    if item is None:
        print("Food item not found or unavailable.")
        return

    customer = input("Customer name: ").strip()
    phone = input("Phone number: ").strip()
    address = input("Delivery address: ").strip()
    if not customer or not phone or not address:
        print("Please enter all customer details.")
        return

    name, price = item
    total = float(price) * quantity
    cur.execute("""
        INSERT INTO orders
        (customer_name, phone, address, item_id, item_name,
         quantity, unit_price, total_amount)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """, (customer, phone, address, item_id, name,
          quantity, price, total))
    con.commit()
    print("\n========== ORDER BILL ==========")
    print("Order ID:", cur.lastrowid)
    print("Customer:", customer)
    print("Food:", name)
    print("Quantity:", quantity)
    print("Unit price: Rs.", price)
    print("Total amount: Rs.", total)
    print("Order placed successfully.")

def view_order_history():
    phone = input("Enter registered phone number: ").strip()
    cur.execute(
        "SELECT order_id, item_name, quantity, total_amount, order_status "
        "FROM orders WHERE phone=%s ORDER BY order_id DESC", (phone,)
    )
    rows = cur.fetchall()
    if rows:
        print("\n----------- YOUR ORDERS -----------")
        for row in rows:
            print(row)
    else:
        print("No orders found for this phone number.")

def cancel_order():
    order_id = int(input("Enter order ID to cancel: "))
    phone = input("Enter registered phone number: ").strip()
    cur.execute(
        "UPDATE orders SET order_status='CANCELLED' "
        "WHERE order_id=%s AND phone=%s AND order_status='PLACED'",
        (order_id, phone)
    )
    con.commit()
    print("Order cancelled." if cur.rowcount else
          "Order not found or cannot be cancelled.")

def give_feedback():
    customer = input("Customer name: ").strip()
    phone = input("Phone number: ").strip()
    comments = input("Your feedback: ").strip()
    if not customer or not phone or not comments:
        print("All feedback fields are required.")
        return
    cur.execute(
        "INSERT INTO feedback (customer_name, phone, comments) "
        "VALUES (%s,%s,%s)", (customer, phone, comments)
    )
    con.commit()
    print("Thank you for your feedback!")

def customer_panel():
    while True:
        print("\n========== CUSTOMER MENU ==========")
        print("1. View food menu")
        print("2. Place an order")
        print("3. View order history")
        print("4. Cancel an order")
        print("5. Give feedback")
        print("6. Back to home")
        choice = input("Enter choice: ").strip()
        try:
            if choice == "1":
                display_menu()
            elif choice == "2":
                place_order()
            elif choice == "3":
                view_order_history()
            elif choice == "4":
                cancel_order()
            elif choice == "5":
                give_feedback()
            elif choice == "6":
                break
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")

def main():
    while True:
        print("\n========== WELCOME TO FOOD PORTAL ==========")
        print("1. Admin login")
        print("2. Customer section")
        print("3. Exit")
        choice = input("Enter choice: ").strip()
        try:
            if choice == "1":
                admin_panel()
            elif choice == "2":
                customer_panel()
            elif choice == "3":
                print("Thank you for using Food Portal!")
                break
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter valid numeric input.")
        except Error as err:
            con.rollback()
            print("Database error:", err)

    cur.close()
    con.close()

if __name__ == "__main__":
    main()
