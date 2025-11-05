import mysql.connector
from datetime import datetime, timedelta

# Database connection parameters
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',         
    'password': 'Nh@10042004',         
    'database': 'shop_inventory'
}

# Utility function: connect to DB
def connect_db():
    return mysql.connector.connect(**DB_CONFIG)

# Inventory Management
def add_product():
    conn = connect_db()
    cursor = conn.cursor()
    name = input('Product name: ')
    price = float(input('Price: '))
    stock = int(input('Stock: '))
    cursor.execute('INSERT INTO products (product_name, price, stock) VALUES (%s, %s, %s)', (name, price, stock))
    conn.commit()
    print('Product added successfully.')
    conn.close()

def update_product():
    conn = connect_db()
    cursor = conn.cursor()
    pid = int(input('Product ID to update: '))
    print('1. Update name\n2. Update price\n3. Update stock')
    opt = int(input('Enter option: '))
    if opt == 1:
        val = input('New name: ')
        cursor.execute('UPDATE products SET product_name=%s WHERE product_id=%s', (val, pid))
    elif opt == 2:
        val = float(input('New price: '))
        cursor.execute('UPDATE products SET price=%s WHERE product_id=%s', (val, pid))
    elif opt == 3:
        val = int(input('New stock: '))
        cursor.execute('UPDATE products SET stock=%s WHERE product_id=%s', (val, pid))
    conn.commit()
    print('Product updated successfully.')
    conn.close()

def delete_product():
    conn = connect_db()
    cursor = conn.cursor()
    pid = int(input('Product ID to delete: '))
    cursor.execute('DELETE FROM products WHERE product_id=%s', (pid,))
    conn.commit()
    print('Product deleted successfully.')
    conn.close()

def list_products():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT product_id, product_name, price, stock FROM products ORDER BY product_id')
    for pid, name, price, stock in cursor.fetchall():
        print(f'{pid}. {name} | Price: ₹{price} | Stock: {stock}')
    conn.close()

# Billing Section
def billing():
    cart_items = []
    total = 0.0
    conn = connect_db()
    cursor = conn.cursor()
    while True:
        list_products()
        pid = int(input('\nAdd Product ID to cart (0 to finish): '))
        if pid == 0:
            break
        cursor.execute('SELECT product_name, price, stock FROM products WHERE product_id=%s', (pid,))
        res = cursor.fetchone()
        if not res:
            print('Invalid ID.')
            continue
        name, price, stock = res
        while True:
            qty_str = input(f'Quantity for {name} [Stock: {stock}]: ')
            if qty_str.isdigit():
                qty = int(qty_str)
                break
            else:
                print('Invalid input. Please enter a valid quantity as a number.')

        if qty > stock:
            print('Not enough stock!')
            continue
        subtotal = price * qty
        cart_items.append((pid, name, qty, price, subtotal))
        total += float(subtotal)
        print(f'Added {qty} x {name} to cart. Subtotal: ₹{subtotal}\n')
    if cart_items and total > 0:
        print('--- BILL ---')
        for item in cart_items:
            print(f'{item[1]} x {item[2]} = ₹{item[4]}')
        print(f'Total: ₹{total}')
        # Save sale record
        cursor.execute('INSERT INTO sales (total_amount) VALUES (%s)', (total,))
        sale_id = cursor.lastrowid
        for item in cart_items:
            cursor.execute('INSERT INTO sale_items (sale_id, product_id, product_name, quantity, price, subtotal) VALUES (%s, %s, %s, %s, %s, %s)',
                (sale_id, item[0], item[1], item[2], item[3], item[4]))
            # Update stock
            cursor.execute('UPDATE products SET stock = stock - %s WHERE product_id = %s', (item[2], item[0]))
        conn.commit()
        print('Bill generated. Inventory updated.')
    else:
        print('No items in cart.')
    conn.close()

# Sales History Section
def view_sales():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''SELECT s.sale_id, s.sale_date, s.total_amount, si.product_name, si.quantity, si.subtotal
                      FROM sales s JOIN sale_items si ON s.sale_id=si.sale_id
                      ORDER BY s.sale_date DESC''')
    print('--- SALES HISTORY ---')
    for sid, date, tamt, pname, qty, sub in cursor.fetchall():
        print(f'ID: {sid} | Date: {date} | Total: ₹{tamt} | {pname} x {qty} = ₹{sub}')
    conn.close()

def aggregate_sales(period):
    conn = connect_db()
    cursor = conn.cursor()
    if period == 'weekly':
        cursor.execute('''SELECT DATE(sale_date) as date, SUM(total_amount) as total
                          FROM sales WHERE sale_date >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                          GROUP BY DATE(sale_date) ORDER BY date DESC''')
        print('--- Weekly Sales (Last 7 Days) ---')
        for date, amount in cursor.fetchall():
            print(f'{date} | Total Sales: ₹{amount}')
    elif period == 'monthly':
        cursor.execute('''SELECT YEAR(sale_date), MONTH(sale_date), SUM(total_amount) as total
                          FROM sales WHERE YEAR(sale_date) = YEAR(NOW()) AND MONTH(sale_date) = MONTH(NOW())
                          GROUP BY YEAR(sale_date), MONTH(sale_date)''')
        print('--- Monthly Sales (Current Month) ---')
        for year, month, amount in cursor.fetchall():
            print(f'{year}-{month} | Total Sales: ₹{amount}')
    conn.close()

# Main menu
def main():
    while True:
        print('\n--- Local Shop Inventory and Billing System ---')
        print('1. Inventory Management')
        print('2. Billing')
        print('3. Sales History')
        print('0. Exit')
        choice = int(input('Choose option: '))
        if choice == 1:
            print('\nInventory Options: 1. Add 2. Update 3. Delete 4. List 0. Back')
            opt = int(input('Option: '))
            if opt == 1:
                add_product()
            elif opt == 2:
                update_product()
            elif opt == 3:
                delete_product()
            elif opt == 4:
                list_products()
        elif choice == 2:
            billing()
        elif choice == 3:
            print('Sales History: 1. View All 2. Weekly 3. Monthly 0. Back')
            opt = int(input('Option: '))
            if opt == 1:
                view_sales()
            elif opt == 2:
                aggregate_sales('weekly')
            elif opt == 3:
                aggregate_sales('monthly')
        elif choice == 0:
            print('Exiting. Goodbye!')
            break
        else:
            print('Invalid option.')

if __name__ == '__main__':
    main()