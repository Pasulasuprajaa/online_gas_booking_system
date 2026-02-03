from app import app, db, User, Booking
with app.app_context():
    users = User.query.all()
    print("Users:")
    for u in users:
        print(f"ID: {u.id}, Name: {u.username}, Role: {u.role}")
    
    bookings = Booking.query.all()
    print("\nBookings:")
    for b in bookings:
        print(f"ID: {b.id}, UserID: {b.user_id}, Status: {b.status}")
