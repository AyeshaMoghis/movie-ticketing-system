"""
ANALYSIS: Database Objects Usage in Python Code

This script analyzes whether the Python code is actually using the database objects
(functions, procedures, triggers, views) or bypassing them.
"""

print("=" * 100)
print("CRITICAL ANALYSIS: Are Database Objects Being Used?")
print("=" * 100)

analysis = {
    "FUNCTIONS": {
        "fn_get_available_seats": {
            "purpose": "Calculate available seats for a show",
            "used_in_python": False,
            "location": "routes/movies.py and routes/bookings.py",
            "python_code": """
            # Python bypasses the function and calculates directly:
            booked_query = text('''
                SELECT IFNULL(SUM(Seats), 0) as booked_seats
                FROM Booking WHERE Theater_ID = :theater_id AND ...
            ''')
            available_seats = theater.Capacity - booked_seats
            """,
            "should_use": "SELECT fn_get_available_seats(theater_id, movie_id, show_date, show_time)",
            "issue": "Returns NULL because it references non-existent 'show' table"
        },
        "fn_calculate_loyalty_discount": {
            "purpose": "Calculate discount based on loyalty points",
            "used_in_python": False,
            "location": "routes/bookings.py",
            "python_code": """
            # Python bypasses the function:
            discount_percent = 0
            if user.Loyalty_Points >= 100:
                discount_percent = 10
            elif user.Loyalty_Points >= 50:
                discount_percent = 5
            discount_amount = base_amount * (discount_percent / 100)
            """,
            "should_use": "SELECT fn_calculate_loyalty_discount(user_id, amount)",
            "issue": "Function works correctly but Python code doesn't call it"
        },
        "fn_get_user_booking_count": {
            "purpose": "Count confirmed bookings for a user",
            "used_in_python": False,
            "location": "Not used anywhere",
            "python_code": "# Not used at all in Python code",
            "should_use": "SELECT fn_get_user_booking_count(user_id)",
            "issue": "Function works but is never called"
        }
    },
    
    "STORED_PROCEDURES": {
        "sp_create_booking": {
            "purpose": "Create a new booking with validation",
            "used_in_python": False,
            "location": "routes/bookings.py",
            "python_code": """
            # Python creates booking manually:
            booking = Booking(
                User_ID=identity['id'],
                Show_ID=show_id_int,
                Theater_ID=data['theater_id'],
                ...
            )
            db.session.add(booking)
            user.Loyalty_Points += int(final_amount / 10)
            db.session.commit()
            """,
            "should_use": "CALL sp_create_booking(user_id, theater_id, movie_id, ...)",
            "issue": "Procedure expects 10 params, references non-existent 'show' table"
        },
        "sp_cancel_booking": {
            "purpose": "Cancel a booking and refund",
            "used_in_python": False,
            "location": "routes/bookings.py",
            "python_code": """
            # Python cancels booking manually:
            booking.Status = 'CANCELLED'
            db.session.commit()
            """,
            "should_use": "CALL sp_cancel_booking(booking_id)",
            "issue": "Procedure exists but Python code doesn't call it"
        },
        "sp_get_theater_stats": {
            "purpose": "Get statistics for a theater",
            "used_in_python": True,  # ONLY ONE USED!
            "location": "routes/theaters.py",
            "python_code": """
            query = text("CALL sp_get_theater_stats(:theater_id)")
            result = db.session.execute(query, {"theater_id": theater_id})
            """,
            "should_use": "CALL sp_get_theater_stats(theater_id)",
            "issue": "References non-existent 'show' table - FAILS!"
        }
    },
    
    "VIEWS": {
        "vw_popular_movies": {
            "purpose": "List popular movies by bookings",
            "used_in_python": True,  # USED!
            "location": "routes/movies.py - /api/movies/popular",
            "python_code": """
            query = text("SELECT * FROM vw_popular_movies LIMIT 10")
            result = db.session.execute(query)
            """,
            "should_use": "SELECT * FROM vw_popular_movies",
            "issue": "WORKS! Uses HAS table correctly"
        },
        "vw_theater_occupancy": {
            "purpose": "Theater occupancy statistics",
            "used_in_python": False,
            "location": "Not used anywhere",
            "python_code": "# View exists but is never queried",
            "should_use": "SELECT * FROM vw_theater_occupancy WHERE Theater_ID = ?",
            "issue": "NOW WORKS! Uses HAS table, but Python doesn't use it"
        },
        "vw_user_activity": {
            "purpose": "User activity and loyalty tier",
            "used_in_python": False,
            "location": "Not used anywhere",
            "python_code": "# View exists but is never queried",
            "should_use": "SELECT * FROM vw_user_activity WHERE User_ID = ?",
            "issue": "View works but is never called"
        }
    },
    
    "TRIGGERS": {
        "trg_check_capacity_before_booking": {
            "purpose": "Prevent overbooking",
            "used_in_python": "AUTOMATIC",
            "location": "Fires on INSERT to booking table",
            "status": "❌ BROKEN - references 'show' table"
        },
        "trg_audit_booking_changes": {
            "purpose": "Log booking changes to audit table",
            "used_in_python": "AUTOMATIC",
            "location": "Fires on UPDATE to booking table",
            "status": "✅ WORKS - logs to booking_audit"
        },
        "trg_auto_create_books_relation": {
            "purpose": "Create books relation after booking",
            "used_in_python": "AUTOMATIC",
            "location": "Fires on INSERT to booking table",
            "status": "✅ WORKS - creates books records"
        }
    }
}

# Print detailed analysis
for category, objects in analysis.items():
    print(f"\n{'=' * 100}")
    print(f"{category}")
    print("=" * 100)
    
    for name, details in objects.items():
        print(f"\n📌 {name}")
        print(f"   Purpose: {details['purpose']}")
        
        if category == "TRIGGERS":
            print(f"   Status: {details['status']}")
            print(f"   Location: {details['location']}")
        else:
            used = details.get('used_in_python', False)
            status = "✅ USED" if used else "❌ NOT USED"
            print(f"   Status: {status}")
            print(f"   Python Location: {details['location']}")
            
            if not used and category != "TRIGGERS":
                print(f"   Should use: {details['should_use']}")
            
            print(f"   Issue: {details['issue']}")

# Summary
print("\n" + "=" * 100)
print("SUMMARY")
print("=" * 100)

print("\n🔴 CRITICAL FINDINGS:")
print("   1. Only 1 view is actually used: vw_popular_movies ✅")
print("   2. Only 1 procedure is called: sp_get_theater_stats (but it FAILS!) ❌")
print("   3. NO FUNCTIONS are used in Python code ❌")
print("   4. Python code reimplements all logic instead of using DB objects ❌")

print("\n🟡 SCHEMA MISMATCH ISSUES:")
print("   • Many DB objects reference 'show' table (doesn't exist)")
print("   • Database uses 'HAS' table instead")
print("   • sp_get_theater_stats FAILS because of this")
print("   • fn_get_available_seats returns NULL because of this")
print("   • trg_check_capacity_before_booking is BROKEN because of this")

print("\n🟢 WHAT WORKS:")
print("   ✅ vw_popular_movies (fixed to use HAS table)")
print("   ✅ vw_theater_occupancy (fixed to use HAS table)")
print("   ✅ vw_user_activity (works correctly)")
print("   ✅ trg_audit_booking_changes (logs to audit table)")
print("   ✅ trg_auto_create_books_relation (creates books records)")
print("   ✅ fn_calculate_loyalty_discount (works but unused)")
print("   ✅ fn_get_user_booking_count (works but unused)")

print("\n🔧 RECOMMENDATIONS:")
print("   1. Fix all DB objects to use HAS table instead of show table")
print("   2. Update Python code to USE the database objects:")
print("      • Call fn_get_available_seats in movies.py and bookings.py")
print("      • Call fn_calculate_loyalty_discount in bookings.py")
print("      • Call sp_create_booking instead of manual booking creation")
print("      • Call sp_cancel_booking instead of manual cancellation")
print("      • Query vw_theater_occupancy for theater stats")
print("      • Query vw_user_activity for user dashboard")
print("   3. This will:")
print("      • Centralize business logic in database")
print("      • Improve performance (DB operations)")
print("      • Ensure consistency across the application")
print("      • Make code cleaner and more maintainable")

print("\n" + "=" * 100)
