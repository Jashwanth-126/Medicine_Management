from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from flask_login import LoginManager, login_required, login_user, logout_user, UserMixin, current_user
from flask import send_file
from reportlab.pdfgen import canvas
import io
import os
from fpdf import FPDF
from flask import send_file
app = Flask(__name__)
app.secret_key = "your_secret_key"  # Required for session management

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"  # Redirects unauthorized users to login page

# Database Connection Function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Jashwanth@123",
        database="medicine_db"
    )

# User Class for Authentication
class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return User(id=user["id"], username=user["username"])
    return None

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            login_user(User(id=user["id"], username=user["username"]))
            return redirect(url_for("dashboard"))
        else:
            return "Invalid credentials"

    return render_template("login.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if any user already exists
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    if user_count > 0:
        conn.close()
        return redirect(url_for("login"))  # Redirect to login if user exists

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Save the single admin user
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    conn.close()
    return render_template("register.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.route("/medicine", methods=["GET", "POST"])
def add_medicine():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form.get("name")
        manufacturer = request.form.get("manufacturer")
        price = request.form.get("price")
        stock_quantity = request.form.get("stock_quantity")
        type_ = request.form.get("type")  # Don't use "type" as a variable name
        expiry_date = request.form.get("expiry_date")

        if not all([name, manufacturer, price, stock_quantity, expiry_date]):
            return "Error: Missing fields", 400

        cursor.execute(
            "INSERT INTO medicine (name, type, manufacturer, price, stock_quantity, expiry_date) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, type_, manufacturer, price, stock_quantity, expiry_date)
        )
        conn.commit()

    cursor.execute("SELECT * FROM medicine")
    medicines = cursor.fetchall()
    conn.close()

    return render_template("medicine.html", medicines=medicines)


@app.route("/sales/bill/<int:sale_id>")
@login_required
def generate_bill(sale_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch sale details
    cursor.execute("SELECT * FROM sales WHERE id = %s", (sale_id,))
    sale = cursor.fetchone()

    if not sale:
        return "Sale not found", 404

    # Fetch medicine details
    cursor.execute("SELECT * FROM medicine WHERE id = %s", (sale["medicine_id"],))
    medicine = cursor.fetchone()

    cursor.close()
    conn.close()

    if not medicine:
        return "Medicine not found", 404

    # Generate PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Sales Bill", ln=True, align="C")
    pdf.cell(200, 10, txt=f"Sale ID: {sale_id}", ln=True)
    pdf.cell(200, 10, txt=f"Medicine: {medicine['name']}", ln=True)
    pdf.cell(200, 10, txt=f"Quantity: {sale['quantity']}", ln=True)
    pdf.cell(200, 10, txt=f"Total Cost: {sale['total_price']}", ln=True)

    # Save PDF file
    pdf_folder = os.path.join("static", "bills")
    if not os.path.exists(pdf_folder):
        os.makedirs(pdf_folder)  # ✅ Ensure the directory exists

    pdf_path = os.path.join(pdf_folder, f"bill_{sale_id}.pdf")
    
    print(f"Saving PDF to: {pdf_path}")  # ✅ Debugging statement

    pdf.output(pdf_path)

    # Check if file exists after saving
    if not os.path.exists(pdf_path):
        return "Error: PDF not generated", 500

    return send_file(pdf_path, as_attachment=True)

@app.route("/medicine/delete/<int:id>", methods=["GET"])
@login_required
def delete_medicine(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medicine WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("add_medicine"))  # Use the actual function name
  # ✅ Redirects back after deletion
@app.route("/supplier/delete/<int:id>", methods=["GET"])
@login_required
def delete_supplier(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM supplier WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("supplier"))


@app.route("/sales/delete/<int:id>", methods=["GET"])
@login_required
def delete_sales(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sales WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("sales"))  # Make sure this matches your function name for listing sales
@app.route("/purchase/delete/<int:id>", methods=["GET"])
@login_required
def delete_purchase(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM purchase WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("purchase_page"))  # ✅ Use correct function name


@app.route("/customer/delete/<int:id>", methods=["GET"])
@login_required
def delete_customer(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customer WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("customer"))



@app.route("/sales", methods=["GET", "POST"])
@login_required
def sales():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    message = ""

    if request.method == "POST":
        customer_id = request.form.get("customer_id")
        medicine_id = request.form.get("medicine_id")
        quantity = request.form.get("quantity")
        sales_date = request.form.get("sales_date")
        price = request.form.get("price")

        # Check for missing fields
        if not all([customer_id, medicine_id, quantity, sales_date, price]):
            message = "Please fill in all fields."
        else:
            try:
                quantity = int(quantity)

                # Step 1: Insert into sales table
                cursor.execute(
                    "INSERT INTO sales (customer_id, medicine_id, quantity, sales_date, total_price) VALUES (%s, %s, %s, %s, %s)",
                    (customer_id, medicine_id, quantity, sales_date, price),
                )

                # Step 2: Update medicine stock after sale
                cursor.execute(
                    "UPDATE medicine SET stock_quantity = stock_quantity - %s WHERE id = %s",
                    (quantity, medicine_id)
                )

                conn.commit()
                message = "Sale recorded successfully and stock updated!"

            except Exception as e:
                conn.rollback()
                message = f"Error occurred: {str(e)}"

    # Get all sales records for display
    cursor.execute("SELECT * FROM sales")
    sales = cursor.fetchall()
    conn.close()

    return render_template("sales.html", sales=sales, message=message)




@app.route("/employee/delete/<int:id>", methods=["GET"])
@login_required
def delete_employee(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employee WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for("employee"))


@app.route("/supplier", methods=["GET", "POST"])
@login_required
def supplier():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        contact = request.form["contact"]
        address = request.form["address"]

        cursor.execute("INSERT INTO supplier (name, contact, address) VALUES (%s, %s, %s)", 
                      (name, contact, address))
        conn.commit()

    cursor.execute("SELECT * FROM supplier")
    suppliers = cursor.fetchall()
    conn.close()

    return render_template("supplier.html", suppliers=suppliers)

@app.route("/customer", methods=["GET", "POST"])
@login_required
def customer():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        contact = request.form["contact"]
        email = request.form["email"]

        cursor.execute("INSERT INTO customer (name, contact, email) VALUES (%s, %s, %s)", 
                      (name, contact, email))
        conn.commit()

    cursor.execute("SELECT * FROM customer")
    customers = cursor.fetchall()
    conn.close()

    return render_template("customer.html", customers=customers)

@app.route("/purchase", methods=["GET", "POST"])
@login_required
def purchase_page():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        supplier_id = request.form.get("supplier_id")
        medicine_id = request.form.get("medicine_id")
        quantity = request.form.get("quantity")
        purchase_date = request.form.get("purchase_date")
        total_price = request.form.get("total_price")  # Should match your DB column name

        if not all([supplier_id, medicine_id, quantity, purchase_date, total_price]):
            return "Error: Missing fields", 400

        try:
            quantity = int(quantity)

            # Insert into purchase table using correct column name
            cursor.execute(
                "INSERT INTO purchase (supplier_id, medicine_id, quantity, purchase_date, total_price) VALUES (%s, %s, %s, %s, %s)",
                (supplier_id, medicine_id, quantity, purchase_date, total_price),
            )

            # Update medicine stock
            cursor.execute(
                "UPDATE medicine SET stock_quantity = stock_quantity + %s WHERE id = %s",
                (quantity, medicine_id)
            )

            conn.commit()

        except Exception as e:
            conn.rollback()
            return f"Error during purchase: {str(e)}", 500

    cursor.execute("SELECT * FROM purchase")
    purchases = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("purchase.html", purchases=purchases)


@app.route("/employee", methods=["GET", "POST"])
@login_required
def employee():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        role = request.form["role"]
        salary = request.form["salary"]

        cursor.execute("INSERT INTO employee (name, role, salary) VALUES (%s, %s, %s)", 
                      (name, role, salary))
        conn.commit()

    cursor.execute("SELECT * FROM employee")
    employees = cursor.fetchall()
    conn.close()

    return render_template("employee.html", employees=employees)

if __name__ == "__main__":
    app.run(debug=True)
