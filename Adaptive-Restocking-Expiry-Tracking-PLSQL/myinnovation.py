"""
Adaptive Restocking System - Oracle Database Edition

INSTALLATION:
1. Install the pure Python Oracle driver:
   pip install oracledb

2. Run the application:
   python inventory_system_oracle.py

3. Enter credentials in the login dialog:
   - Username: Honette
   - Password: [your password]
   - Host: localhost (or your Oracle server)
   - Service Name: TUE_27628_HONETTE_ADAPTIVERESTOCK_DB

No Oracle Client installation required! This uses the modern "thin" mode driver.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import csv
import os
from typing import Optional, List, Dict, Tuple
import calendar
from tkinter import font as tkfont
import oracledb

class OracleDatabase:
    """Oracle Database connection and operations"""
    
    def __init__(self, username="Honette", password="", host="localhost", port="1521", service_name="TUE_27628_HONETTE_ADAPTIVERESTOCK_DB"):
        self.username = username
        self.password = password
        self.host = host
        self.port = port
        self.service_name = service_name
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Establish connection to Oracle database"""
        try:
            # Initialize Oracle client in thin mode (no Oracle Client required)
            oracledb.init_oracle_client()
        except:
            pass  # Already initialized or using thin mode
        
        try:
            # Use thin mode connection (no Oracle Client installation needed)
            dsn = f"{self.host}:{self.port}/{self.service_name}"
            self.connection = oracledb.connect(
                user=self.username, 
                password=self.password, 
                dsn=dsn
            )
            self.cursor = self.connection.cursor()
            return True
        except oracledb.Error as error:
            messagebox.showerror("Connection Error", f"Failed to connect to database:\n{error}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def execute_query(self, query, params=None, commit=False):
        """Execute a query and return results"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            if commit:
                self.connection.commit()
                return None
            
            # Fetch results for SELECT queries
            columns = [desc[0] for desc in self.cursor.description] if self.cursor.description else []
            rows = self.cursor.fetchall()
            
            # Convert to list of dictionaries
            return [dict(zip(columns, row)) for row in rows]
        
        except oracledb.Error as error:
            messagebox.showerror("Query Error", f"Database error:\n{error}")
            return None
    
    # PROCEDURE: LOG_AUDIT
    def log_audit(self, action: str, table: str, status: str, message: str):
        """Log audit entry"""
        query = """
        BEGIN
            LOG_AUDIT(:action, :table_name, :status, :message);
        END;
        """
        try:
            self.cursor.execute(query, {
                'action': action,
                'table_name': table,
                'status': status,
                'message': message
            })
            self.connection.commit()
        except oracledb.Error as error:
            print(f"Audit log error: {error}")
    
    # FUNCTION: fn_is_low_stock
    def fn_is_low_stock(self, product_id: int) -> bool:
        """Check if product is low stock"""
        query = """
        SELECT pkg_inventory.is_low_stock(:product_id) as result FROM dual
        """
        try:
            self.cursor.execute(query, {'product_id': product_id})
            result = self.cursor.fetchone()
            return result[0] == 1 if result else False
        except oracledb.Error:
            # Fallback: check directly
            query = "SELECT stock_quantity FROM inventory WHERE product_id = :pid"
            self.cursor.execute(query, {'pid': product_id})
            result = self.cursor.fetchone()
            return result[0] < 20 if result else False
    
    # FUNCTION: fn_discount_price
    def fn_discount_price(self, price: float, discount: float) -> float:
        """Calculate discounted price"""
        query = "SELECT fn_discount_price(:price, :discount) as result FROM dual"
        try:
            self.cursor.execute(query, {'price': price, 'discount': discount})
            result = self.cursor.fetchone()
            return result[0] if result else price
        except oracledb.Error:
            return price - (price * discount / 100)
    
    # FUNCTION: fn_supplier_count
    def fn_supplier_count(self, product_id: int) -> int:
        """Count suppliers for a product"""
        query = "SELECT fn_supplier_count(:product_id) as result FROM dual"
        try:
            self.cursor.execute(query, {'product_id': product_id})
            result = self.cursor.fetchone()
            return result[0] if result else 0
        except oracledb.Error:
            query = "SELECT COUNT(*) FROM product_suppliers WHERE product_id = :pid"
            self.cursor.execute(query, {'pid': product_id})
            result = self.cursor.fetchone()
            return result[0] if result else 0
    
    # FUNCTION: IS_OPERATION_ALLOWED
    def is_operation_allowed(self) -> bool:
        """Check if operation is allowed based on day and holidays"""
        query = "SELECT IS_OPERATION_ALLOWED() as result FROM dual"
        try:
            self.cursor.execute(query)
            result = self.cursor.fetchone()
            return result[0] == 1 if result else True
        except oracledb.Error:
            return True
    
    # PROCEDURE: pr_process_sale
    def pr_process_sale(self, product_id: int, quantity: int) -> int:
        """Process complete sale transaction"""
        query = """
        DECLARE
            v_sale_id NUMBER;
        BEGIN
            pkg_inventory.process_sale(:product_id, :quantity, v_sale_id);
            :sale_id := v_sale_id;
        END;
        """
        try:
            sale_id_var = self.cursor.var(oracledb.NUMBER)
            self.cursor.execute(query, {
                'product_id': product_id,
                'quantity': quantity,
                'sale_id': sale_id_var
            })
            self.connection.commit()
            return int(sale_id_var.getvalue())
        except oracledb.Error as error:
            self.connection.rollback()
            raise Exception(f"Sale processing failed: {error}")
    
    # PROCEDURE: pr_create_restock
    def pr_create_restock(self, product_id: int, qty: int = 100):
        """Create restock request"""
        query = """
        BEGIN
            pr_create_restock(:product_id, :qty);
        END;
        """
        try:
            self.cursor.execute(query, {'product_id': product_id, 'qty': qty})
            self.connection.commit()
        except oracledb.Error as error:
            pass  # Ignore duplicate errors
    
    # PROCEDURE: pr_remove_expired_discounts
    def pr_remove_expired_discounts(self):
        """Remove expired discounts"""
        query = """
        BEGIN
            pr_remove_expired_discounts();
        END;
        """
        try:
            self.cursor.execute(query)
            self.connection.commit()
        except oracledb.Error as error:
            raise Exception(f"Error removing expired discounts: {error}")
    
    # PROCEDURE: generate_bi_summary_report
    def generate_bi_summary_report(self, start_date=None, end_date=None):
        """Generate BI summary report"""
        if not start_date:
            start_date = datetime.now() - timedelta(days=30)
        if not end_date:
            end_date = datetime.now()
        
        query = """
        BEGIN
            generate_bi_summary_report(:start_date, :end_date);
        END;
        """
        try:
            self.cursor.execute(query, {
                'start_date': start_date,
                'end_date': end_date
            })
            # Get DBMS_OUTPUT
            output = []
            status_var = self.cursor.var(oracledb.NUMBER)
            line_var = self.cursor.var(oracledb.STRING)
            
            self.cursor.callproc("dbms_output.enable")
            while True:
                self.cursor.callproc("dbms_output.get_line", (line_var, status_var))
                if status_var.getvalue() != 0:
                    break
                output.append(line_var.getvalue())
            
            return "\n".join(output)
        except oracledb.Error as error:
            return f"Error generating report: {error}"
    
    # Get data methods
    def get_products(self):
        """Get all products"""
        query = "SELECT * FROM products ORDER BY product_id"
        return self.execute_query(query) or []
    
    def get_inventory(self):
        """Get all inventory"""
        query = "SELECT * FROM inventory ORDER BY product_id"
        return self.execute_query(query) or []
    
    def get_sales(self, limit=50):
        """Get recent sales"""
        query = f"SELECT * FROM (SELECT * FROM sales ORDER BY sale_date DESC) WHERE ROWNUM <= {limit}"
        return self.execute_query(query) or []
    
    def get_restock_requests(self):
        """Get all restock requests"""
        query = "SELECT * FROM restock_requests ORDER BY request_date DESC"
        return self.execute_query(query) or []
    
    def get_suppliers(self):
        """Get all suppliers"""
        query = "SELECT * FROM suppliers ORDER BY supplier_id"
        return self.execute_query(query) or []
    
    def get_audit_log(self, limit=100):
        """Get audit log"""
        query = f"SELECT * FROM (SELECT * FROM audit_log ORDER BY action_date DESC) WHERE ROWNUM <= {limit}"
        return self.execute_query(query) or []
    
    def get_error_log(self, limit=100):
        """Get error log"""
        query = f"SELECT * FROM (SELECT * FROM error_log ORDER BY error_date DESC) WHERE ROWNUM <= {limit}"
        return self.execute_query(query) or []
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        stats = {}
        
        # Total products
        result = self.execute_query("SELECT COUNT(*) as cnt FROM products")
        stats['total_products'] = result[0]['CNT'] if result else 0
        
        # Total sales
        result = self.execute_query("SELECT COUNT(*) as cnt FROM sales")
        stats['total_sales'] = result[0]['CNT'] if result else 0
        
        # Low stock items
        result = self.execute_query("SELECT COUNT(*) as cnt FROM inventory WHERE stock_quantity <= 10")
        stats['low_stock'] = result[0]['CNT'] if result else 0
        
        # Pending restocks
        result = self.execute_query("SELECT COUNT(*) as cnt FROM restock_requests WHERE status = 'PENDING'")
        stats['pending_restocks'] = result[0]['CNT'] if result else 0
        
        # Total suppliers
        result = self.execute_query("SELECT COUNT(*) as cnt FROM suppliers")
        stats['total_suppliers'] = result[0]['CNT'] if result else 0
        
        return stats
    
    def get_category_stocks(self):
        """Get stock by category"""
        query = """
        SELECT p.category, SUM(i.stock_quantity) as total_stock
        FROM products p
        JOIN inventory i ON p.product_id = i.product_id
        GROUP BY p.category
        ORDER BY total_stock DESC
        """
        return self.execute_query(query) or []


class InventorySystemApp:
    """Main application window"""
    
    # Color scheme
    COLORS = {
        'primary': '#2C3E50',      # Dark blue-gray
        'secondary': '#3498DB',    # Blue
        'success': '#27AE60',      # Green
        'warning': '#F39C12',      # Orange
        'danger': '#E74C3C',       # Red
        'light': '#ECF0F1',        # Light gray
        'dark': '#34495E',         # Dark gray
        'bg': '#F8F9FA',           # Background
        'card_bg': '#FFFFFF',      # Card background
        'text': '#2C3E50',         # Text color
        'accent': '#9B59B6',       # Purple
        'info': '#3498DB',         # Info blue
    }
    
    def __init__(self, root):
        self.root = root
        self.root.title("Adaptive Restocking System - Oracle Edition")
        self.root.geometry("1400x900")
        self.root.configure(bg=self.COLORS['bg'])
        
        # Initialize database connection
        self.db = None
        self.show_login_dialog()
    
    def show_login_dialog(self):
        """Show login dialog to get database credentials"""
        login_window = tk.Toplevel(self.root)
        login_window.title("Adaptive Restocking System - Login")
        login_window.geometry("500x550")
        login_window.configure(bg=self.COLORS['bg'])
        login_window.transient(self.root)
        login_window.grab_set()
        
        # Prevent closing without proper action
        login_window.protocol("WM_DELETE_WINDOW", lambda: self.root.quit())
        
        # Center the window
        login_window.update_idletasks()
        x = (login_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (login_window.winfo_screenheight() // 2) - (550 // 2)
        login_window.geometry(f"500x550+{x}+{y}")
        
        # Header frame with color
        header_frame = tk.Frame(login_window, bg=self.COLORS['primary'], height=120)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Title
        tk.Label(header_frame, text="🏪", font=('Segoe UI', 48), 
                bg=self.COLORS['primary'], fg='white').pack(pady=(15, 0))
        tk.Label(header_frame, text="Adaptive Restocking System", 
                font=('Segoe UI', 16, 'bold'), bg=self.COLORS['primary'], 
                fg='white').pack()
        tk.Label(header_frame, text="Oracle Database Edition", 
                font=('Segoe UI', 10), bg=self.COLORS['primary'], 
                fg=self.COLORS['light']).pack()
        
        # Main content frame
        content_frame = tk.Frame(login_window, bg=self.COLORS['bg'])
        content_frame.pack(fill='both', expand=True, padx=40, pady=30)
        
        # Welcome message
        tk.Label(content_frame, text="Please enter your credentials", 
                font=('Segoe UI', 11), bg=self.COLORS['bg'], 
                fg=self.COLORS['text']).pack(pady=(0, 20))
        
        # Username
        tk.Label(content_frame, text="Username", font=('Segoe UI', 10, 'bold'),
                bg=self.COLORS['bg'], fg=self.COLORS['text']).pack(anchor='w', pady=(10, 5))
        username_var = tk.StringVar(value="Honette")
        username_entry = ttk.Entry(content_frame, textvariable=username_var, 
                                   font=('Segoe UI', 11))
        username_entry.pack(fill='x', ipady=8)
        
        # Password
        tk.Label(content_frame, text="Password", font=('Segoe UI', 10, 'bold'),
                bg=self.COLORS['bg'], fg=self.COLORS['text']).pack(anchor='w', pady=(15, 5))
        password_var = tk.StringVar()
        password_entry = ttk.Entry(content_frame, textvariable=password_var, 
                                   show="●", font=('Segoe UI', 11))
        password_entry.pack(fill='x', ipady=8)
        
        # Show/Hide password checkbox
        show_password_var = tk.BooleanVar()
        def toggle_password():
            if show_password_var.get():
                password_entry.config(show="")
            else:
                password_entry.config(show="●")
        
        tk.Checkbutton(content_frame, text="Show password", variable=show_password_var,
                      command=toggle_password, bg=self.COLORS['bg'], 
                      font=('Segoe UI', 9), fg=self.COLORS['text'],
                      activebackground=self.COLORS['bg']).pack(anchor='w', pady=(5, 0))
        
        # Host
        tk.Label(content_frame, text="Host", font=('Segoe UI', 10, 'bold'),
                bg=self.COLORS['bg'], fg=self.COLORS['text']).pack(anchor='w', pady=(15, 5))
        host_var = tk.StringVar(value="localhost")
        host_entry = ttk.Entry(content_frame, textvariable=host_var, 
                              font=('Segoe UI', 11))
        host_entry.pack(fill='x', ipady=8)
        
        # Service Name
        tk.Label(content_frame, text="Service Name", font=('Segoe UI', 10, 'bold'),
                bg=self.COLORS['bg'], fg=self.COLORS['text']).pack(anchor='w', pady=(15, 5))
        service_var = tk.StringVar(value="TUE_27628_HONETTE_ADAPTIVERESTOCK_DB")
        service_entry = ttk.Entry(content_frame, textvariable=service_var, 
                                 font=('Segoe UI', 11))
        service_entry.pack(fill='x', ipady=8)
        
        # Status label
        status_label = tk.Label(content_frame, text="", font=('Segoe UI', 9),
                               bg=self.COLORS['bg'], fg=self.COLORS['danger'])
        status_label.pack(pady=(10, 0))
        
        # Button frame
        button_frame = tk.Frame(content_frame, bg=self.COLORS['bg'])
        button_frame.pack(fill='x', pady=(20, 0))
        
        def login():
            """Attempt to connect to database"""
            # Validate inputs
            if not username_var.get().strip():
                status_label.config(text="⚠️ Username is required", fg=self.COLORS['danger'])
                username_entry.focus()
                return
            
            if not password_var.get():
                status_label.config(text="⚠️ Password is required", fg=self.COLORS['danger'])
                password_entry.focus()
                return
            
            if not host_var.get().strip():
                status_label.config(text="⚠️ Host is required", fg=self.COLORS['danger'])
                host_entry.focus()
                return
            
            if not service_var.get().strip():
                status_label.config(text="⚠️ Service Name is required", fg=self.COLORS['danger'])
                service_entry.focus()
                return
            
            # Update status
            status_label.config(text="🔄 Connecting to database...", fg=self.COLORS['info'])
            login_window.update()
            
            # Attempt connection
            self.db = OracleDatabase(
                username=username_var.get().strip(),
                password=password_var.get(),
                host=host_var.get().strip(),
                service_name=service_var.get().strip()
            )
            
            if self.db.connect():
                status_label.config(text="✓ Connected successfully!", fg=self.COLORS['success'])
                login_window.update()
                login_window.after(500)  # Brief pause to show success
                login_window.destroy()
                self.setup_ui()
            else:
                self.db = None
                status_label.config(text="⚠️ Connection failed. Check credentials.", 
                                  fg=self.COLORS['danger'])
        
        def cancel():
            """Cancel login and exit application"""
            self.root.quit()
        
        # Login button (primary action)
        login_btn = tk.Button(button_frame, text="🔐 Login", command=login,
                             bg=self.COLORS['success'], fg='white',
                             font=('Segoe UI', 12, 'bold'), relief=tk.FLAT,
                             cursor='hand2', padx=30, pady=12)
        login_btn.pack(side='left', expand=True, fill='x', padx=(0, 5))
        
        # Hover effects for login button
        def on_enter_login(e):
            login_btn.config(bg='#229954')
        def on_leave_login(e):
            login_btn.config(bg=self.COLORS['success'])
        login_btn.bind('<Enter>', on_enter_login)
        login_btn.bind('<Leave>', on_leave_login)
        
        # Cancel button
        cancel_btn = tk.Button(button_frame, text="❌ Cancel", command=cancel,
                              bg=self.COLORS['danger'], fg='white',
                              font=('Segoe UI', 11, 'bold'), relief=tk.FLAT,
                              cursor='hand2', padx=20, pady=12)
        cancel_btn.pack(side='right', padx=(5, 0))
        
        # Hover effects for cancel button
        def on_enter_cancel(e):
            cancel_btn.config(bg='#C0392B')
        def on_leave_cancel(e):
            cancel_btn.config(bg=self.COLORS['danger'])
        cancel_btn.bind('<Enter>', on_enter_cancel)
        cancel_btn.bind('<Leave>', on_leave_cancel)
        
        # Enter key binding
        def on_enter_key(event):
            login()
        
        username_entry.bind('<Return>', on_enter_key)
        password_entry.bind('<Return>', on_enter_key)
        host_entry.bind('<Return>', on_enter_key)
        service_entry.bind('<Return>', on_enter_key)
        
        # Focus on password field if username is filled, else username
        if username_var.get():
            password_entry.focus()
        else:
            username_entry.focus()
    
    def setup_ui(self):
        """Setup the main UI after connection"""
        # Configure styles
        self.setup_styles()
        
        # Create UI
        self.create_menu()
        self.create_tabs()
    
    def setup_styles(self):
        """Configure ttk styles with custom colors"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TFrame', background=self.COLORS['bg'])
        style.configure('TLabel', background=self.COLORS['bg'], 
                       foreground=self.COLORS['text'], font=('Segoe UI', 10))
        style.configure('TLabelframe', background=self.COLORS['bg'], 
                       foreground=self.COLORS['primary'], font=('Segoe UI', 10, 'bold'))
        style.configure('TLabelframe.Label', background=self.COLORS['bg'], 
                       foreground=self.COLORS['primary'], font=('Segoe UI', 11, 'bold'))
        
        # Notebook styling
        style.configure('TNotebook', background=self.COLORS['bg'], borderwidth=0)
        style.configure('TNotebook.Tab', background=self.COLORS['light'], 
                       foreground=self.COLORS['text'], padding=[20, 10],
                       font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab', background=[('selected', self.COLORS['secondary'])],
                 foreground=[('selected', 'white')])
        
        # Button styling
        style.configure('TButton', background=self.COLORS['secondary'], 
                       foreground='white', padding=[15, 8], font=('Segoe UI', 10, 'bold'),
                       borderwidth=0)
        style.map('TButton', background=[('active', self.COLORS['primary'])])
        
        # Primary button
        style.configure('Primary.TButton', background=self.COLORS['success'], 
                       foreground='white', padding=[20, 10], font=('Segoe UI', 11, 'bold'))
        style.map('Primary.TButton', background=[('active', '#229954')])
        
        # Danger button
        style.configure('Danger.TButton', background=self.COLORS['danger'], 
                       foreground='white', padding=[15, 8], font=('Segoe UI', 10, 'bold'))
        style.map('Danger.TButton', background=[('active', '#C0392B')])
        
        # Treeview styling
        style.configure('Treeview', background='white', foreground=self.COLORS['text'],
                       fieldbackground='white', font=('Segoe UI', 9))
        style.configure('Treeview.Heading', background=self.COLORS['primary'],
                       foreground='white', font=('Segoe UI', 10, 'bold'))
        style.map('Treeview.Heading', background=[('active', self.COLORS['dark'])])
        
        # Entry styling
        style.configure('TEntry', fieldbackground='white', font=('Segoe UI', 10))
        style.configure('TCombobox', fieldbackground='white', font=('Segoe UI', 10))
        
    def create_menu(self):
        """Create menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export to CSV", command=self.export_all_tables)
        file_menu.add_command(label="Generate BI Report", command=self.generate_bi_report)
        file_menu.add_separator()
        file_menu.add_command(label="Disconnect", command=self.disconnect_and_exit)
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Operations menu
        ops_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Operations", menu=ops_menu)
        ops_menu.add_command(label="Remove Expired Discounts", 
                            command=self.remove_expired_discounts)
        ops_menu.add_command(label="Refresh All", command=self.refresh_all)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Audit Log", command=self.view_audit_log)
        view_menu.add_command(label="Error Log", command=self.view_error_log)
    
    def create_tabs(self):
        """Create tabbed interface"""
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Dashboard tab (first)
        dashboard_frame = ttk.Frame(notebook)
        notebook.add(dashboard_frame, text="📊 Dashboard")
        self.create_dashboard_tab(dashboard_frame)
        
        # Sales tab
        sales_frame = ttk.Frame(notebook)
        notebook.add(sales_frame, text="💳 Sales")
        self.create_sales_tab(sales_frame)
        
        # Inventory tab
        inventory_frame = ttk.Frame(notebook)
        notebook.add(inventory_frame, text="📦 Inventory")
        self.create_inventory_tab(inventory_frame)
        
        # Products tab
        products_frame = ttk.Frame(notebook)
        notebook.add(products_frame, text="🛍️ Products")
        self.create_products_tab(products_frame)
        
        # Restock tab
        restock_frame = ttk.Frame(notebook)
        notebook.add(restock_frame, text="🔄 Restocks")
        self.create_restock_tab(restock_frame)
        
        # Suppliers tab
        suppliers_frame = ttk.Frame(notebook)
        notebook.add(suppliers_frame, text="🚚 Suppliers")
        self.create_suppliers_tab(suppliers_frame)
    
    def create_sales_tab(self, parent):
        """Create sales processing tab"""
        parent.configure(style='TFrame')
        
        # Input frame with colored header
        input_container = tk.Frame(parent, bg=self.COLORS['bg'])
        input_container.pack(fill='x', padx=15, pady=15)
        
        input_frame = ttk.LabelFrame(input_container, text="💳 Process New Sale", 
                                    padding=20)
        input_frame.pack(fill='x')
        
        ttk.Label(input_frame, text="Product:", font=('Segoe UI', 10, 'bold')).grid(
            row=0, column=0, sticky='w', pady=8)
        self.sale_product_var = tk.StringVar()
        self.sale_product_combo = ttk.Combobox(input_frame, textvariable=self.sale_product_var, 
                                     state='readonly', width=40, font=('Segoe UI', 10))
        self.sale_product_combo.grid(row=0, column=1, sticky='ew', pady=8, padx=10)
        
        ttk.Label(input_frame, text="Quantity:", font=('Segoe UI', 10, 'bold')).grid(
            row=1, column=0, sticky='w', pady=8)
        self.sale_qty_var = tk.StringVar(value="1")
        qty_entry = ttk.Entry(input_frame, textvariable=self.sale_qty_var, 
                             font=('Segoe UI', 10))
        qty_entry.grid(row=1, column=1, sticky='ew', pady=8, padx=10)
        
        ttk.Button(input_frame, text="🛒 Process Sale", style='Primary.TButton',
                  command=self.process_sale).grid(row=2, column=0, columnspan=2, 
                                                 pady=15)
        
        input_frame.columnconfigure(1, weight=1)
        
        # Sales history frame
        history_frame = ttk.LabelFrame(parent, text="📊 Recent Sales History", 
                                      padding=15)
        history_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Add refresh button
        btn_frame = ttk.Frame(history_frame)
        btn_frame.pack(fill='x', pady=(0, 10))
        ttk.Button(btn_frame, text="🔄 Refresh", 
                  command=self.refresh_sales).pack(side='left')
        
        columns = ('sale_id', 'product', 'quantity', 'date')
        self.sales_tree = ttk.Treeview(history_frame, columns=columns, 
                                      show='headings', height=15)
        
        self.sales_tree.heading('sale_id', text='Sale ID')
        self.sales_tree.heading('product', text='Product')
        self.sales_tree.heading('quantity', text='Quantity')
        self.sales_tree.heading('date', text='Date & Time')
        
        self.sales_tree.column('sale_id', width=80, anchor='center')
        self.sales_tree.column('product', width=250)
        self.sales_tree.column('quantity', width=100, anchor='center')
        self.sales_tree.column('date', width=180, anchor='center')
        
        scrollbar = ttk.Scrollbar(history_frame, orient='vertical', 
                                 command=self.sales_tree.yview)
        self.sales_tree.configure(yscrollcommand=scrollbar.set)
        
        self.sales_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_sales()
    
    def create_inventory_tab(self, parent):
        """Create inventory view tab"""
        parent.configure(style='TFrame')
        
        # Controls frame
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill='x', padx=15, pady=15)
        
        ttk.Button(controls_frame, text="🔄 Refresh", 
                  command=self.refresh_inventory).pack(side='left', padx=5)
        ttk.Button(controls_frame, text="⚠️ Check Low Stock", 
                  command=self.check_low_stock, 
                  style='Danger.TButton').pack(side='left', padx=5)
        
        # Legend
        legend_frame = ttk.Frame(controls_frame)
        legend_frame.pack(side='right', padx=10)
        
        legends = [
            ("🟢 In Stock", self.COLORS['success']),
            ("🟡 Low Stock", self.COLORS['warning']),
            ("🔴 Out of Stock", self.COLORS['danger'])
        ]
        
        for text, color in legends:
            lbl = tk.Label(legend_frame, text=text, bg=self.COLORS['bg'],
                          fg=color, font=('Segoe UI', 9, 'bold'))
            lbl.pack(side='left', padx=10)
        
        # Inventory frame
        inv_frame = ttk.LabelFrame(parent, text="📦 Current Inventory Levels", 
                                  padding=15)
        inv_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        # Inventory tree
        columns = ('inv_id', 'product', 'stock', 'expiry', 'status', 'updated')
        self.inventory_tree = ttk.Treeview(inv_frame, columns=columns, 
                                          show='headings', height=18)
        
        self.inventory_tree.heading('inv_id', text='ID')
        self.inventory_tree.heading('product', text='Product Name')
        self.inventory_tree.heading('stock', text='Stock Quantity')
        self.inventory_tree.heading('expiry', text='Expiry Date')
        self.inventory_tree.heading('status', text='Status')
        self.inventory_tree.heading('updated', text='Last Updated')
        
        self.inventory_tree.column('inv_id', width=60, anchor='center')
        self.inventory_tree.column('product', width=220)
        self.inventory_tree.column('stock', width=120, anchor='center')
        self.inventory_tree.column('expiry', width=120, anchor='center')
        self.inventory_tree.column('status', width=120, anchor='center')
        self.inventory_tree.column('updated', width=160, anchor='center')
        
        scrollbar = ttk.Scrollbar(inv_frame, orient='vertical', 
                                 command=self.inventory_tree.yview)
        self.inventory_tree.configure(yscrollcommand=scrollbar.set)
        
        self.inventory_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_inventory()
    
    def create_products_tab(self, parent):
        """Create products tab"""
        parent.configure(style='TFrame')
        
        # Controls
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill='x', padx=15, pady=15)
        ttk.Button(controls_frame, text="🔄 Refresh", 
                  command=self.refresh_products).pack(side='left')
        
        # Products frame
        prod_frame = ttk.LabelFrame(parent, text="🛍️ Product Catalog", padding=15)
        prod_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        columns = ('id', 'name', 'category', 'price', 'shelf_life', 'suppliers')
        self.products_tree = ttk.Treeview(prod_frame, columns=columns, 
                                         show='headings', height=18)
        
        self.products_tree.heading('id', text='ID')
        self.products_tree.heading('name', text='Product Name')
        self.products_tree.heading('category', text='Category')
        self.products_tree.heading('price', text='Unit Price')
        self.products_tree.heading('shelf_life', text='Shelf Life (days)')
        self.products_tree.heading('suppliers', text='Suppliers')
        
        self.products_tree.column('id', width=60, anchor='center')
        self.products_tree.column('name', width=220)
        self.products_tree.column('category', width=120, anchor='center')
        self.products_tree.column('price', width=100, anchor='center')
        self.products_tree.column('shelf_life', width=130, anchor='center')
        self.products_tree.column('suppliers', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(prod_frame, orient='vertical', 
                                 command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        self.products_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_products()
    
    def create_restock_tab(self, parent):
        """Create restock requests tab"""
        parent.configure(style='TFrame')
        
        # Controls
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill='x', padx=15, pady=15)
        ttk.Button(controls_frame, text="🔄 Refresh", 
                  command=self.refresh_restocks).pack(side='left')
        
        # Restock frame
        restock_frame = ttk.LabelFrame(parent, text="🔄 Restock Requests", padding=15)
        restock_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        columns = ('id', 'product', 'qty', 'date', 'status')
        self.restock_tree = ttk.Treeview(restock_frame, columns=columns, 
                                        show='headings', height=18)
        
        self.restock_tree.heading('id', text='Request ID')
        self.restock_tree.heading('product', text='Product')
        self.restock_tree.heading('qty', text='Quantity')
        self.restock_tree.heading('date', text='Request Date')
        self.restock_tree.heading('status', text='Status')
        
        self.restock_tree.column('id', width=100, anchor='center')
        self.restock_tree.column('product', width=250)
        self.restock_tree.column('qty', width=100, anchor='center')
        self.restock_tree.column('date', width=150, anchor='center')
        self.restock_tree.column('status', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(restock_frame, orient='vertical', 
                                 command=self.restock_tree.yview)
        self.restock_tree.configure(yscrollcommand=scrollbar.set)
        
        self.restock_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_restocks()
    
    def create_suppliers_tab(self, parent):
        """Create suppliers tab"""
        parent.configure(style='TFrame')
        
        # Controls
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill='x', padx=15, pady=15)
        ttk.Button(controls_frame, text="🔄 Refresh", 
                  command=self.refresh_suppliers).pack(side='left')
        
        # Suppliers frame
        supp_frame = ttk.LabelFrame(parent, text="🚚 Supplier Directory", padding=15)
        supp_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        columns = ('id', 'name', 'phone', 'email', 'status')
        self.suppliers_tree = ttk.Treeview(supp_frame, columns=columns, 
                                          show='headings', height=18)
        
        self.suppliers_tree.heading('id', text='ID')
        self.suppliers_tree.heading('name', text='Supplier Name')
        self.suppliers_tree.heading('phone', text='Phone')
        self.suppliers_tree.heading('email', text='Email')
        self.suppliers_tree.heading('status', text='Status')
        
        self.suppliers_tree.column('id', width=60, anchor='center')
        self.suppliers_tree.column('name', width=250)
        self.suppliers_tree.column('phone', width=150, anchor='center')
        self.suppliers_tree.column('email', width=220)
        self.suppliers_tree.column('status', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(supp_frame, orient='vertical', 
                                 command=self.suppliers_tree.yview)
        self.suppliers_tree.configure(yscrollcommand=scrollbar.set)
        
        self.suppliers_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_suppliers()
    
    def create_dashboard_tab(self, parent):
        """Create enhanced dashboard with stock visualization"""
        parent.configure(style='TFrame')
        
        # Main container with padding
        main_container = ttk.Frame(parent)
        main_container.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Top row - KPI Cards
        kpi_frame = ttk.Frame(main_container)
        kpi_frame.pack(fill='x', pady=(0, 15))
        
        # Create KPI cards
        self.create_kpi_card(kpi_frame, "Total Products", "0", 
                           self.COLORS['info'], "product_count", 0)
        self.create_kpi_card(kpi_frame, "Total Sales", "0", 
                           self.COLORS['success'], "sales_count", 1)
        self.create_kpi_card(kpi_frame, "Low Stock Alert", "0", 
                           self.COLORS['warning'], "low_stock_count", 2)
        self.create_kpi_card(kpi_frame, "Pending Restocks", "0", 
                           self.COLORS['danger'], "pending_count", 3)
        self.create_kpi_card(kpi_frame, "Total Suppliers", "0", 
                           self.COLORS['accent'], "supplier_count", 4)
        
        # Middle row - Stock Visualization
        stock_frame = ttk.LabelFrame(main_container, text="📊 Inventory Stock Levels", 
                                     padding=15)
        stock_frame.pack(fill='both', expand=True, pady=(0, 15))
        
        # Canvas for stock bars
        canvas_frame = ttk.Frame(stock_frame)
        canvas_frame.pack(fill='both', expand=True)
        
        self.stock_canvas = tk.Canvas(canvas_frame, bg='white', height=300, 
                                     highlightthickness=0)
        self.stock_canvas.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Bottom row - Two columns
        bottom_frame = ttk.Frame(main_container)
        bottom_frame.pack(fill='both', expand=True)
        
        # Left column - Category breakdown
        category_frame = ttk.LabelFrame(bottom_frame, text="📦 Stock by Category", 
                                       padding=15)
        category_frame.pack(side='left', fill='both', expand=True, padx=(0, 8))
        
        self.category_canvas = tk.Canvas(category_frame, bg='white', height=200,
                                        highlightthickness=0)
        self.category_canvas.pack(fill='both', expand=True)
        
        # Right column - Recent activity
        activity_frame = ttk.LabelFrame(bottom_frame, text="📋 Recent Activity", 
                                       padding=15)
        activity_frame.pack(side='right', fill='both', expand=True, padx=(8, 0))
        
        self.activity_text = scrolledtext.ScrolledText(activity_frame, height=10, 
                                                       font=('Segoe UI', 9),
                                                       wrap=tk.WORD, bg='white',
                                                       relief=tk.FLAT)
        self.activity_text.pack(fill='both', expand=True)
        
        # Refresh button
        refresh_btn = ttk.Button(main_container, text="🔄 Refresh Dashboard", 
                               style='Primary.TButton',
                               command=self.refresh_dashboard)
        refresh_btn.pack(pady=(10, 0))
        
        self.refresh_dashboard()
    
    def create_kpi_card(self, parent, title, value, color, var_name, column):
        """Create a KPI card widget"""
        card = tk.Frame(parent, bg=color, relief=tk.FLAT, borderwidth=0)
        card.grid(row=0, column=column, padx=8, sticky='ew')
        parent.columnconfigure(column, weight=1)
        
        # Add padding frame
        inner_frame = tk.Frame(card, bg=color)
        inner_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Title
        title_label = tk.Label(inner_frame, text=title, bg=color, fg='white',
                              font=('Segoe UI', 10), anchor='w')
        title_label.pack(anchor='w')
        
        # Value
        value_label = tk.Label(inner_frame, text=value, bg=color, fg='white',
                             font=('Segoe UI', 28, 'bold'), anchor='w')
        value_label.pack(anchor='w', pady=(5, 0))
        
        # Store reference
        setattr(self, f'kpi_{var_name}', value_label)
    
    def draw_stock_bars(self):
        """Draw horizontal bar chart for stock levels"""
        self.stock_canvas.delete('all')
        
        products = self.db.get_products()
        inventory = self.db.get_inventory()
        
        if not products:
            return
        
        canvas_width = self.stock_canvas.winfo_width()
        canvas_height = self.stock_canvas.winfo_height()
        
        if canvas_width <= 1:
            self.stock_canvas.update()
            canvas_width = self.stock_canvas.winfo_width()
            canvas_height = self.stock_canvas.winfo_height()
        
        # Get product stocks
        product_stocks = []
        for product in products[:8]:
            total_stock = sum(inv['STOCK_QUANTITY'] for inv in inventory 
                            if inv['PRODUCT_ID'] == product['PRODUCT_ID'])
            product_stocks.append({
                'name': product['PRODUCT_NAME'],
                'stock': total_stock,
                'product_id': product['PRODUCT_ID']
            })
        
        if not product_stocks:
            return
        
        # Calculate dimensions
        bar_height = 30
        spacing = 15
        left_margin = 150
        right_margin = 100
        top_margin = 20
        
        max_stock = max(ps['stock'] for ps in product_stocks) or 100
        chart_width = canvas_width - left_margin - right_margin
        
        # Draw bars
        y_pos = top_margin
        for ps in product_stocks:
            # Determine color based on stock level
            if ps['stock'] == 0:
                color = self.COLORS['danger']
                status = "OUT"
            elif ps['stock'] <= 10:
                color = self.COLORS['warning']
                status = "LOW"
            else:
                color = self.COLORS['success']
                status = "OK"
            
            # Product name
            self.stock_canvas.create_text(10, y_pos + bar_height/2, 
                                         text=ps['name'][:20], anchor='w',
                                         font=('Segoe UI', 9, 'bold'),
                                         fill=self.COLORS['text'])
            
            # Bar background
            self.stock_canvas.create_rectangle(left_margin, y_pos,
                                              left_margin + chart_width, 
                                              y_pos + bar_height,
                                              fill='#E8E8E8', outline='')
            
            # Bar foreground
            bar_width = (ps['stock'] / max_stock) * chart_width if max_stock > 0 else 0
            self.stock_canvas.create_rectangle(left_margin, y_pos,
                                              left_margin + bar_width, 
                                              y_pos + bar_height,
                                              fill=color, outline='')
            
            # Stock value
            self.stock_canvas.create_text(left_margin + chart_width + 10, 
                                         y_pos + bar_height/2,
                                         text=f"{ps['stock']} ({status})", 
                                         anchor='w',
                                         font=('Segoe UI', 9, 'bold'),
                                         fill=color)
            
            y_pos += bar_height + spacing
    
    def draw_category_chart(self):
        """Draw category visualization"""
        self.category_canvas.delete('all')
        
        canvas_width = self.category_canvas.winfo_width()
        canvas_height = self.category_canvas.winfo_height()
        
        if canvas_width <= 1:
            self.category_canvas.update()
            canvas_width = self.category_canvas.winfo_width()
            canvas_height = self.category_canvas.winfo_height()
        
        # Get category stocks from database
        category_data = self.db.get_category_stocks()
        
        if not category_data:
            return
        
        # Colors for categories
        cat_colors = [
            self.COLORS['info'], self.COLORS['success'], 
            self.COLORS['warning'], self.COLORS['danger'],
            self.COLORS['accent'], '#1ABC9C'
        ]
        
        # Draw horizontal bars for categories
        total_stock = sum(cat['TOTAL_STOCK'] for cat in category_data)
        y_pos = 20
        bar_height = 25
        spacing = 15
        left_margin = 100
        right_margin = 80
        
        chart_width = canvas_width - left_margin - right_margin
        
        for i, cat in enumerate(category_data):
            color = cat_colors[i % len(cat_colors)]
            category = cat['CATEGORY']
            stock = cat['TOTAL_STOCK']
            
            # Category name
            self.category_canvas.create_text(10, y_pos + bar_height/2,
                                           text=category, anchor='w',
                                           font=('Segoe UI', 9, 'bold'),
                                           fill=self.COLORS['text'])
            
            # Bar
            bar_width = (stock / total_stock) * chart_width if total_stock > 0 else 0
            self.category_canvas.create_rectangle(left_margin, y_pos,
                                                 left_margin + bar_width,
                                                 y_pos + bar_height,
                                                 fill=color, outline='')
            
            # Percentage
            percentage = (stock / total_stock * 100) if total_stock > 0 else 0
            self.category_canvas.create_text(left_margin + chart_width + 10,
                                           y_pos + bar_height/2,
                                           text=f"{stock} ({percentage:.1f}%)",
                                           anchor='w',
                                           font=('Segoe UI', 9, 'bold'),
                                           fill=color)
            
            y_pos += bar_height + spacing
    
    # Button actions and refresh methods
    def process_sale(self):
        """Process a sale"""
        try:
            product_str = self.sale_product_var.get()
            if not product_str:
                messagebox.showwarning("Warning", "Please select a product")
                return
            
            product_id = int(product_str.split(':')[0])
            quantity = int(self.sale_qty_var.get())
            
            if quantity <= 0:
                messagebox.showwarning("Warning", "Quantity must be positive")
                return
            
            # Process sale through database
            sale_id = self.db.pr_process_sale(product_id, quantity)
            
            messagebox.showinfo("Success", 
                              f"Sale processed successfully!\nSale ID: {sale_id}")
            
            # Refresh views
            self.refresh_sales()
            self.refresh_inventory()
            self.refresh_restocks()
            self.refresh_dashboard()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process sale:\n{str(e)}")
    
    def refresh_sales(self):
        """Refresh sales tree"""
        self.sales_tree.delete(*self.sales_tree.get_children())
        
        sales = self.db.get_sales()
        products = self.db.get_products()
        
        # Update product combo
        self.sale_product_combo['values'] = [
            f"{p['PRODUCT_ID']}: {p['PRODUCT_NAME']}" for p in products
        ]
        
        for sale in sales:
            product = next((p for p in products 
                          if p['PRODUCT_ID'] == sale['PRODUCT_ID']), None)
            product_name = product['PRODUCT_NAME'] if product else 'Unknown'
            
            sale_date = sale['SALE_DATE']
            if isinstance(sale_date, datetime):
                date_str = sale_date.strftime('%Y-%m-%d %H:%M:%S')
            else:
                date_str = str(sale_date)
            
            self.sales_tree.insert('', 'end', values=(
                sale['SALE_ID'],
                product_name,
                sale['QUANTITY'],
                date_str
            ))
    
    def refresh_inventory(self):
        """Refresh inventory tree"""
        self.inventory_tree.delete(*self.inventory_tree.get_children())
        
        inventory = self.db.get_inventory()
        products = self.db.get_products()
        
        for inv in inventory:
            product = next((p for p in products 
                          if p['PRODUCT_ID'] == inv['PRODUCT_ID']), None)
            product_name = product['PRODUCT_NAME'] if product else 'Unknown'
            
            # Determine status
            stock_qty = inv['STOCK_QUANTITY']
            if stock_qty == 0:
                status = 'OUT_OF_STOCK'
                tag = 'out_of_stock'
            elif stock_qty <= 10:
                status = 'LOW_STOCK'
                tag = 'low_stock'
            else:
                status = 'IN_STOCK'
                tag = 'in_stock'
            
            expiry_date = inv['EXPIRY_DATE']
            if isinstance(expiry_date, datetime):
                expiry_str = expiry_date.strftime('%Y-%m-%d')
            else:
                expiry_str = str(expiry_date)
            
            last_updated = inv['LAST_UPDATED']
            if isinstance(last_updated, datetime):
                updated_str = last_updated.strftime('%Y-%m-%d %H:%M:%S')
            else:
                updated_str = str(last_updated)
            
            self.inventory_tree.insert('', 'end', values=(
                inv['INVENTORY_ID'],
                product_name,
                stock_qty,
                expiry_str,
                status,
                updated_str
            ), tags=(tag,))
        
        # Configure tags
        self.inventory_tree.tag_configure('out_of_stock', background='#ffcccc')
        self.inventory_tree.tag_configure('low_stock', background='#ffffcc')
        self.inventory_tree.tag_configure('in_stock', background='#ccffcc')
    
    def refresh_products(self):
        """Refresh products tree"""
        self.products_tree.delete(*self.products_tree.get_children())
        
        products = self.db.get_products()
        
        for product in products:
            supplier_count = self.db.fn_supplier_count(product['PRODUCT_ID'])
            
            self.products_tree.insert('', 'end', values=(
                product['PRODUCT_ID'],
                product['PRODUCT_NAME'],
                product['CATEGORY'],
                f"${product['UNIT_PRICE']:.2f}",
                product['SHELF_LIFE_DAYS'] or 0,
                supplier_count
            ))
    
    def refresh_restocks(self):
        """Refresh restock requests tree"""
        self.restock_tree.delete(*self.restock_tree.get_children())
        
        restocks = self.db.get_restock_requests()
        products = self.db.get_products()
        
        for restock in restocks:
            product = next((p for p in products 
                          if p['PRODUCT_ID'] == restock['PRODUCT_ID']), None)
            product_name = product['PRODUCT_NAME'] if product else 'Unknown'
            
            request_date = restock['REQUEST_DATE']
            if isinstance(request_date, datetime):
                date_str = request_date.strftime('%Y-%m-%d')
            else:
                date_str = str(request_date)
            
            self.restock_tree.insert('', 'end', values=(
                restock['RESTOCK_ID'],
                product_name,
                restock['REQUESTED_QTY'],
                date_str,
                restock['STATUS']
            ))
    
    def refresh_suppliers(self):
        """Refresh suppliers tree"""
        self.suppliers_tree.delete(*self.suppliers_tree.get_children())
        
        suppliers = self.db.get_suppliers()
        
        for supplier in suppliers:
            self.suppliers_tree.insert('', 'end', values=(
                supplier['SUPPLIER_ID'],
                supplier['SUPPLIER_NAME'],
                supplier['PHONE'] or '',
                supplier['EMAIL'] or '',
                supplier['STATUS']
            ))
    
    def refresh_dashboard(self):
        """Refresh dashboard statistics and visualizations"""
        stats = self.db.get_dashboard_stats()
        
        # Update KPI cards
        self.kpi_product_count.config(text=str(stats['total_products']))
        self.kpi_sales_count.config(text=str(stats['total_sales']))
        self.kpi_low_stock_count.config(text=str(stats['low_stock']))
        self.kpi_pending_count.config(text=str(stats['pending_restocks']))
        self.kpi_supplier_count.config(text=str(stats['total_suppliers']))
        
        # Draw visualizations
        self.root.after(100, self.draw_stock_bars)
        self.root.after(100, self.draw_category_chart)
        
        # Update activity log
        self.activity_text.delete(1.0, tk.END)
        
        audit_log = self.db.get_audit_log(15)
        
        # Configure tags for colored text
        self.activity_text.tag_config('success', foreground=self.COLORS['success'], 
                                     font=('Segoe UI', 9, 'bold'))
        self.activity_text.tag_config('failed', foreground=self.COLORS['danger'], 
                                     font=('Segoe UI', 9, 'bold'))
        self.activity_text.tag_config('timestamp', foreground=self.COLORS['text'], 
                                     font=('Segoe UI', 8))
        
        for audit in audit_log:
            action_date = audit['ACTION_DATE']
            if isinstance(action_date, datetime):
                timestamp = f"[{action_date.strftime('%Y-%m-%d %H:%M:%S')}] "
            else:
                timestamp = f"[{str(action_date)}] "
            
            self.activity_text.insert(tk.END, timestamp, 'timestamp')
            
            # Insert action with color based on status
            action_text = f"{audit['ACTION_TYPE']} on {audit['TABLE_NAME']}: {audit['MESSAGE']}"
            
            if audit['STATUS'] == 'SUCCESS':
                self.activity_text.insert(tk.END, action_text + '\n', 'success')
            else:
                self.activity_text.insert(tk.END, action_text + '\n', 'failed')
    
    def refresh_all(self):
        """Refresh all views"""
        try:
            self.refresh_dashboard()
            self.refresh_sales()
            self.refresh_inventory()
            self.refresh_products()
            self.refresh_restocks()
            self.refresh_suppliers()
            messagebox.showinfo("Success", "All views refreshed successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh:\n{str(e)}")
    
    def check_low_stock(self):
        """Check and display low stock items"""
        inventory = self.db.get_inventory()
        products = self.db.get_products()
        
        low_stock_items = []
        for inv in inventory:
            if inv['STOCK_QUANTITY'] <= 10:
                product = next((p for p in products 
                              if p['PRODUCT_ID'] == inv['PRODUCT_ID']), None)
                if product:
                    low_stock_items.append(
                        f"{product['PRODUCT_NAME']}: {inv['STOCK_QUANTITY']} units")
        
        if low_stock_items:
            messagebox.showwarning("Low Stock Alert", 
                                  "Low stock items:\n\n" + "\n".join(low_stock_items))
        else:
            messagebox.showinfo("Stock Status", "All items have adequate stock levels")
    
    def remove_expired_discounts(self):
        """Remove expired discounts"""
        try:
            self.db.pr_remove_expired_discounts()
            messagebox.showinfo("Success", "Expired discounts removed successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to remove discounts:\n{str(e)}")
    
    def view_audit_log(self):
        """View audit log in new window"""
        window = tk.Toplevel(self.root)
        window.title("Audit Log")
        window.geometry("1000x500")
        
        columns = ('id', 'user', 'action', 'table', 'date', 'status', 'message')
        tree = ttk.Treeview(window, columns=columns, show='headings')
        
        tree.heading('id', text='ID')
        tree.heading('user', text='User')
        tree.heading('action', text='Action')
        tree.heading('table', text='Table')
        tree.heading('date', text='Date')
        tree.heading('status', text='Status')
        tree.heading('message', text='Message')
        
        tree.column('id', width=50, anchor='center')
        tree.column('user', width=80)
        tree.column('action', width=100)
        tree.column('table', width=120)
        tree.column('date', width=150, anchor='center')
        tree.column('status', width=80, anchor='center')
        tree.column('message', width=350)
        
        audit_log = self.db.get_audit_log(100)
        for audit in audit_log:
            action_date = audit['ACTION_DATE']
            if isinstance(action_date, datetime):
                date_str = action_date.strftime('%Y-%m-%d %H:%M:%S')
            else:
                date_str = str(action_date)
            
            tree.insert('', 'end', values=(
                audit['AUDIT_ID'],
                audit['USERNAME'],
                audit['ACTION_TYPE'],
                audit['TABLE_NAME'],
                date_str,
                audit['STATUS'],
                audit['MESSAGE']
            ))
        
        scrollbar = ttk.Scrollbar(window, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def view_error_log(self):
        """View error log in new window"""
        window = tk.Toplevel(self.root)
        window.title("Error Log")
        window.geometry("900x400")
        
        columns = ('id', 'message', 'date')
        tree = ttk.Treeview(window, columns=columns, show='headings')
        
        tree.heading('id', text='Error ID')
        tree.heading('message', text='Error Message')
        tree.heading('date', text='Date')
        
        tree.column('id', width=80, anchor='center')
        tree.column('message', width=600)
        tree.column('date', width=150, anchor='center')
        
        error_log = self.db.get_error_log(100)
        for error in error_log:
            error_date = error['ERROR_DATE']
            if isinstance(error_date, datetime):
                date_str = error_date.strftime('%Y-%m-%d %H:%M:%S')
            else:
                date_str = str(error_date)
            
            tree.insert('', 'end', values=(
                error['ERROR_ID'],
                error['ERROR_MSG'],
                date_str
            ))
        
        scrollbar = ttk.Scrollbar(window, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def export_all_tables(self):
        """Export all tables to CSV"""
        try:
            export_dir = 'exports'
            os.makedirs(export_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Export each table
            tables_to_export = [
                ('products', self.db.get_products()),
                ('inventory', self.db.get_inventory()),
                ('sales', self.db.get_sales(1000)),
                ('restock_requests', self.db.get_restock_requests()),
                ('suppliers', self.db.get_suppliers()),
                ('audit_log', self.db.get_audit_log(1000)),
            ]
            
            for table_name, data in tables_to_export:
                if data:
                    filename = f'{export_dir}/BI_EXPORT_{table_name.upper()}_{timestamp}.csv'
                    
                    with open(filename, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.DictWriter(f, fieldnames=data[0].keys())
                        writer.writeheader()
                        writer.writerows(data)
            
            messagebox.showinfo("Success", 
                              f"All tables exported to {export_dir}/ directory")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed:\n{str(e)}")
    
    def generate_bi_report(self):
        """Generate BI summary report"""
        window = tk.Toplevel(self.root)
        window.title("BI Summary Report")
        window.geometry("700x500")
        
        text = scrolledtext.ScrolledText(window, wrap=tk.WORD, 
                                        font=('Courier', 10))
        text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Generate report
        stats = self.db.get_dashboard_stats()
        
        report = []
        report.append("=" * 60)
        report.append("BI SUMMARY REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 60)
        report.append("")
        report.append(f"Total Products: {stats['total_products']}")
        report.append(f"Total Sales: {stats['total_sales']}")
        report.append(f"Low Stock Items: {stats['low_stock']}")
        report.append(f"Pending Restocks: {stats['pending_restocks']}")
        report.append(f"Total Suppliers: {stats['total_suppliers']}")
        report.append("")
        report.append("=" * 60)
        
        text.insert(tk.END, "\n".join(report))
        text.config(state='disabled')
    
    def disconnect_and_exit(self):
        """Disconnect from database and exit"""
        if self.db:
            self.db.disconnect()
            messagebox.showinfo("Disconnected", "Database connection closed")
        self.root.quit()


def main():
    root = tk.Tk()
    app = InventorySystemApp(root)
    root.protocol("WM_DELETE_WINDOW", app.disconnect_and_exit)
    root.mainloop()


if __name__ == "__main__":
    main()