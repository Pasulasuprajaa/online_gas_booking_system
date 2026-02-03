from flask import Flask, render_template, redirect, url_for, flash, request
from config import Config
from models import db, User, ConnectionRequest, Booking
from forms import LoginForm, RegistrationForm, ConnectionForm, BookingForm
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from flask_migrate import Migrate
import os

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)
login = LoginManager(app)
login.login_view = 'login'

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('login'))
        login_user(user)
        if user.role == 'admin':
             return redirect(url_for('admin_dashboard'))
        return redirect(url_for('customer_dashboard'))
    return render_template('auth/login.html', title='Sign In', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='customer') # Default role
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!', 'success')
        return redirect(url_for('login'))
    return render_template('auth/register.html', title='Register', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/customer/dashboard')
@login_required
def customer_dashboard():
    if current_user.role != 'customer':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    connection = ConnectionRequest.query.filter_by(user_id=current_user.id).first()
    return render_template('customer/dashboard.html', connection=connection)

@app.route('/customer/new_connection', methods=['GET', 'POST'])
@login_required
def new_connection():
    if current_user.role != 'customer':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    # Check if already applied
    if ConnectionRequest.query.filter_by(user_id=current_user.id).first():
        flash('You have already applied for a connection.', 'info')
        return redirect(url_for('customer_dashboard'))

    form = ConnectionForm()
    if form.validate_on_submit():
        import random
        req_num = str(random.randint(10000000, 99999999))
        
        conn_req = ConnectionRequest(
            user_id=current_user.id,
            request_number=req_num,
            status='Pending',
            name=form.name.data,
            gender=form.gender.data,
            dob=form.dob.data,
            nationality=form.nationality.data,
            marital_status=form.marital_status.data,
            address=form.address.data, # Note: using address for both potentially if zip code is appended or separate
            relative_name=form.relative_name.data,
            relation_type=form.relation_type.data
        )
        db.session.add(conn_req)
        db.session.commit()
        flash(f'Connection request submitted! Request # {req_num}', 'success')
        return redirect(url_for('customer_dashboard'))
        
    return render_template('customer/new_connection.html', title='New Connection', form=form)

@app.route('/customer/book_cylinder', methods=['GET', 'POST'])
@login_required
def book_cylinder():
    if current_user.role != 'customer':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    connection = ConnectionRequest.query.filter_by(user_id=current_user.id, status='Approved').first()
    if not connection:
        flash('You need an approved connection to book a cylinder.', 'danger')
        return redirect(url_for('customer_dashboard'))

    form = BookingForm()
    if form.validate_on_submit():
        print("Form Validated")
        import random
        booking_num = str(random.randint(10000000, 99999999))
        
        booking = Booking(
            user_id=current_user.id,
            connection_id=connection.id,
            booking_number=booking_num,
            status='Booked',
            remarks='Booking received'
        )
        db.session.add(booking)
        db.session.commit()
        print(f"Booking committed: {booking.id}")
        flash(f'Cylinder booked successfully! Booking # {booking_num}', 'success')
        return redirect(url_for('customer_dashboard'))
    else:
        print(f"Form Validation Failed: {form.errors}")
        
    return render_template('customer/book_cylinder.html', title='Book Cylinder', form=form, connection=connection)

@app.route('/customer/booking_history')
@login_required
def booking_history():
    if current_user.role != 'customer':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    print(f"User ID: {current_user.id}")
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.booking_date.desc()).all()
    print(f"Bookings found: {len(bookings)}")
    return render_template('customer/booking_history.html', bookings=bookings)

@app.route('/customer/search', methods=['GET', 'POST'])
@login_required
def search_booking():
    if current_user.role != 'customer':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    booking = None
    if request.method == 'POST':
        booking_number = request.form.get('booking_number')
        booking = Booking.query.filter_by(booking_number=booking_number, user_id=current_user.id).first()
        if not booking:
            flash('No booking found with this number.', 'danger')
    
    return render_template('customer/search.html', booking=booking)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    # Stats logic here
    stats = {
        'new_connections': ConnectionRequest.query.filter_by(status='Pending').count(),
        'approved_connections': ConnectionRequest.query.filter_by(status='Approved').count(),
        'rejected_connections': ConnectionRequest.query.filter_by(status='Rejected').count(),
        'total_bookings': Booking.query.count(),
        # Add more stats as needed
    }
    return render_template('admin/dashboard.html', stats=stats)

@app.route('/admin/connections')
@login_required
def admin_connections():
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    connections = ConnectionRequest.query.order_by(ConnectionRequest.applied_date.desc()).all()
    return render_template('admin/connections.html', connections=connections)

@app.route('/admin/connection/<int:id>/update', methods=['POST'])
@login_required
def update_connection_status(id):
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    conn = ConnectionRequest.query.get_or_404(id)
    action = request.form.get('action')
    remarks = request.form.get('remarks')
    
    if action == 'Approve':
        conn.status = 'Approved'
        # Generate connection number
        import random
        conn.connection_number = f"CONN{random.randint(10000, 99999)}"
    elif action == 'Reject':
        conn.status = 'Rejected'
    elif action == 'OnHold':
        conn.status = 'OnHold'
        
    conn.remarks = remarks
    db.session.commit()
    flash(f'Connection request updated to {conn.status}', 'success')
    return redirect(url_for('admin_connections'))

@app.route('/admin/bookings')
@login_required
def admin_bookings():
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    # Mock staff for assignment dropdown (ideally fetch from User where role='staff')
    # For now, let's fetch all admins/staff
    staff_members = User.query.filter((User.role=='staff') | (User.role=='admin')).all() 
    return render_template('admin/bookings.html', bookings=bookings, staff=staff_members)

@app.route('/admin/booking/<int:id>/update', methods=['POST'])
@login_required
def update_booking_status(id):
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    booking = Booking.query.get_or_404(id)
    action = request.form.get('action')
    staff_id = request.form.get('staff_id')
    remarks = request.form.get('remarks')

    if action:
        # Status update
        if action == 'Confirm':
            booking.status = 'Confirmed'
        elif action == 'Deliver':
            booking.status = 'Delivered'
            booking.delivery_date = datetime.utcnow()
        elif action == 'Cancel':
            booking.status = 'Cancelled'
    
    if staff_id:
        booking.delivery_staff_id = int(staff_id)
        if booking.status == 'Booked':
             booking.status = 'Confirmed' # Auto confirm on assign
    
    if remarks:
        booking.remarks = remarks
        
    db.session.commit()
    flash('Booking updated successfully', 'success')
    return redirect(url_for('admin_bookings'))

@app.route('/admin/staff', methods=['GET', 'POST'])
@login_required
def admin_staff():
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        phone = request.form.get('phone')
        # Check if exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
        else:
            staff = User(username=username, email=email, mobile=phone, role='staff')
            staff.set_password('staff123') # Default password
            db.session.add(staff)
            db.session.commit()
            flash('Staff added successfully', 'success')
            return redirect(url_for('admin_staff'))

    staff_members = User.query.filter_by(role='staff').all()
    return render_template('admin/staff.html', staff=staff_members)

@app.route('/admin/reports', methods=['GET', 'POST'])
@login_required
def admin_reports():
    if current_user.role != 'admin':
        flash('Access Denied', 'warning')
        return redirect(url_for('index'))
    
    bookings = []
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        if start_date and end_date:
             bookings = Booking.query.filter(Booking.booking_date >= start_date, Booking.booking_date <= end_date).all()
    
    return render_template('admin/reports.html', bookings=bookings)

# Commands to create DB
@app.cli.command("init-db")
def init_db():
    db.create_all()
    # Create default admin if not exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', email='admin@ogbs.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin created")
    print("Database Initialized")

if __name__ == '__main__':
    app.run(debug=True)
