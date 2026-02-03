from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    email = db.Column(db.String(120), unique=True, index=True)
    password_hash = db.Column(db.String(256))
    role = db.Column(db.String(20), default='customer') # 'admin', 'customer', 'staff'
    mobile = db.Column(db.String(15))
    address = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    connection_requests = db.relationship('ConnectionRequest', backref='user', lazy='dynamic')
    bookings = db.relationship('Booking', foreign_keys='Booking.user_id', backref='customer', lazy='dynamic')
    deliveries = db.relationship('Booking', foreign_keys='Booking.delivery_staff_id', backref='delivery_staff', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class ConnectionRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    request_number = db.Column(db.String(20), unique=True)
    connection_number = db.Column(db.String(20), unique=True, nullable=True) # Generated after approval
    status = db.Column(db.String(20), default='Pending') # Pending, Approved, Rejected, OnHold
    
    # Personal Details
    name = db.Column(db.String(100))
    gender = db.Column(db.String(10))
    dob = db.Column(db.Date)
    nationality = db.Column(db.String(50))
    marital_status = db.Column(db.String(20))
    address = db.Column(db.String(255))
    
    # Spouse/Father Details
    relative_name = db.Column(db.String(100))
    relation_type = db.Column(db.String(20)) # Spouse, Father
    
    remarks = db.Column(db.String(255))
    applied_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_date = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    submissions = db.relationship('Booking', backref='connection', lazy='dynamic')

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    connection_id = db.Column(db.Integer, db.ForeignKey('connection_request.id'))
    booking_number = db.Column(db.String(20), unique=True)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Booked') # Booked, Confirmed, On The Way, Delivered, Cancelled
    
    delivery_staff_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    remarks = db.Column(db.String(255))
    delivery_date = db.Column(db.DateTime, nullable=True)

class Staff(db.Model):
    # This might be redundant if we use User model with role='staff', but let's keep it if extra details needed
    # For now, I'll rely on User model with role='staff' and maybe this model for extra staff-specific info if needed.
    # To keep it simple as per requirements "Admin can manage staff", we will assume Staff are Users with role='staff'.
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    designation = db.Column(db.String(50))
    zone = db.Column(db.String(50))
