from app import app, db, User, ConnectionRequest, Booking
import random

with app.app_context():
    # 1. Get the customer
    user = User.query.filter_by(username='suppu').first() # Adjust username if needed, I saw 'suppu' in previous logs
    if not user:
        print("User 'suppu' not found.")
        # Try to find any customer
        user = User.query.filter_by(role='customer').first()
        if user:
            print(f"Found alternative customer: {user.username}")
        else:
            print("No customer found.")
            exit()
            
    print(f"Using User: {user.username} (ID: {user.id})")

    # 2. Get approved connection
    conn = ConnectionRequest.query.filter_by(user_id=user.id, status='Approved').first()
    if not conn:
        print("No approved connection found for this user.")
        # Check if there is ANY connection
        conn_any = ConnectionRequest.query.filter_by(user_id=user.id).first()
        if conn_any:
             print(f"Found connection with status: {conn_any.status}. Approving it for test...")
             conn_any.status = 'Approved'
             conn_any.connection_number = f"CONN{random.randint(10000, 99999)}"
             db.session.commit()
             conn = conn_any
             print("Connection approved successfully.")
        else:
             print("No connection request found at all.")
             exit()

    print(f"Using Connection: {conn.connection_number} (ID: {conn.id})")

    # 3. Create Booking
    booking_num = str(random.randint(10000000, 99999999))
    try:
        booking = Booking(
            user_id=user.id,
            connection_id=conn.id,
            booking_number=booking_num,
            status='Booked',
            remarks='Manual Test Booking'
        )
        db.session.add(booking)
        db.session.commit()
        print(f"Successfully created Booking #{booking_num} (ID: {booking.id})")
    except Exception as e:
        print(f"Failed to create booking: {e}")
        db.session.rollback()
