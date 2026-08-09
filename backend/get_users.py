from database import db, User, Admin
from app import create_app

app = create_app()
with app.app_context():
    print("=" * 60)
    print("USERS")
    print("=" * 60)
    users = User.query.all()
    print(f"Total Users: {len(users)}\n")
    for u in users:
        print(f"ID: {u.User_ID}")
        print(f"Name: {u.Name}")
        print(f"Email: {u.Email}")
        print(f"Phone: {u.Phone}")
        print(f"Loyalty Points: {u.Loyalty_Points}")
        print("-" * 60)
    
    print("\n" + "=" * 60)
    print("ADMINS")
    print("=" * 60)
    admins = Admin.query.all()
    print(f"Total Admins: {len(admins)}\n")
    for a in admins:
        print(f"ID: {a.Admin_ID}")
        print(f"Name: {a.Name}")
        print(f"Email: {a.Email}")
        print("-" * 60)
    
    print("\nNOTE: Passwords are hashed using bcrypt and cannot be retrieved.")
    print("To reset a password, you need to update the database with a new hashed password.")
