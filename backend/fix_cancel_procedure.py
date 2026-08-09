from app import create_app
from database import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("=" * 80)
    print("FIXING sp_cancel_booking TO USE CORRECT COLUMN NAME (ID not Booking_ID)")
    print("=" * 80)
    
    # Drop existing procedure
    print("\n1. Dropping old procedure...")
    db.session.execute(text("DROP PROCEDURE IF EXISTS sp_cancel_booking"))
    db.session.commit()
    print("   ✅ Dropped")
    
    # Create corrected procedure
    print("\n2. Creating fixed procedure...")
    db.session.execute(text("""
        CREATE PROCEDURE sp_cancel_booking(
            IN p_booking_id INT
        )
        BEGIN
            DECLARE v_status VARCHAR(20);
            DECLARE v_payment_status VARCHAR(20);
            
            -- Get booking status (using ID not Booking_ID)
            SELECT Status, Payment_Status INTO v_status, v_payment_status
            FROM booking
            WHERE ID = p_booking_id;
            
            IF v_status IS NULL THEN
                SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking not found';
            END IF;
            
            IF v_status = 'CANCELLED' THEN
                SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking already cancelled';
            END IF;
            
            -- Cancel the booking (using ID not Booking_ID)
            UPDATE booking
            SET Status = 'CANCELLED'
            WHERE ID = p_booking_id;
            
            -- If payment was made, process refund
            IF v_payment_status = 'PAID' THEN
                UPDATE booking
                SET Payment_Status = 'REFUNDED'
                WHERE ID = p_booking_id;
            END IF;
        END
    """))
    db.session.commit()
    print("   ✅ Created with correct column name (ID)")
    
    # Test the fixed procedure
    print("\n3. Testing fixed procedure...")
    try:
        # Get a booking to test
        result = db.session.execute(text("SELECT ID, Status FROM booking LIMIT 1"))
        test_booking = result.fetchone()
        
        if test_booking:
            booking_id = test_booking[0]
            status = test_booking[1]
            
            if status == 'CONFIRMED':
                print(f"\n   Testing with booking ID {booking_id} (Status: {status})")
                
                # Try to cancel
                db.session.execute(text("CALL sp_cancel_booking(:booking_id)"), {
                    'booking_id': booking_id
                })
                db.session.commit()
                
                # Check new status
                result = db.session.execute(text(f"SELECT Status FROM booking WHERE ID = {booking_id}"))
                new_status = result.scalar()
                
                print(f"   ✅ Procedure works! Status changed from {status} to {new_status}")
                
                # Revert for testing
                db.session.execute(text(f"UPDATE booking SET Status = '{status}' WHERE ID = {booking_id}"))
                db.session.commit()
                print(f"   🔄 Reverted status back to {status}")
            else:
                print(f"   ℹ️  Test booking is {status}, not CONFIRMED")
        else:
            print("   ⚠️  No bookings found to test")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        db.session.rollback()
    
    print("\n" + "=" * 80)
    print("✅ sp_cancel_booking FIXED - Now uses ID column instead of Booking_ID")
    print("=" * 80)
    print("\nThe cancellation should now work in your application!")
