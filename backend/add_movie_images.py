from app import create_app
from database import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("=" * 80)
    print("ADDING IMAGE/THUMBNAIL SUPPORT TO MOVIES")
    print("=" * 80)
    
    # Step 1: Check if Image_URL column already exists
    print("\n1. Checking current movie table structure...")
    result = db.session.execute(text("DESCRIBE movie"))
    columns = [row[0] for row in result]
    
    print(f"   Current columns: {', '.join(columns)}")
    
    if 'Image_URL' in columns or 'image_url' in columns:
        print("   ℹ️  Image column already exists!")
    else:
        print("   ➕ Image column not found, adding it...")
        
        # Step 2: Add Image_URL column
        try:
            db.session.execute(text("""
                ALTER TABLE movie 
                ADD COLUMN Image_URL VARCHAR(500) NULL AFTER Description
            """))
            db.session.commit()
            print("   ✅ Added Image_URL column to movie table")
        except Exception as e:
            print(f"   ⚠️  Error adding column: {e}")
            db.session.rollback()
    
    # Step 3: Verify the change
    print("\n2. Verifying updated structure...")
    result = db.session.execute(text("DESCRIBE movie"))
    print("   Updated movie table columns:")
    for row in result:
        print(f"      {row[0]:<20} {row[1]}")
    
    # Step 4: Add sample images to existing movies
    print("\n3. Adding sample placeholder images to existing movies...")
    
    sample_images = {
        1: "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=400",  # Cinema themed
        2: "https://images.unsplash.com/photo-1574267432644-f74f8ec184a7?w=400",  # Thriller
        3: "https://images.unsplash.com/photo-1518676590629-3dcbd9c5a5c9?w=400",  # Romance
        4: "https://images.unsplash.com/photo-1594908900066-3f47337549d8?w=400",  # Sci-fi
        5: "https://images.unsplash.com/photo-1611162618071-b39a2ec055fb?w=400",  # Action
    }
    
    try:
        for movie_id, image_url in sample_images.items():
            db.session.execute(text("""
                UPDATE movie 
                SET Image_URL = :image_url 
                WHERE Movie_ID = :movie_id
            """), {'image_url': image_url, 'movie_id': movie_id})
        
        db.session.commit()
        print("   ✅ Added placeholder images to 5 movies")
    except Exception as e:
        print(f"   ⚠️  Error: {e}")
        db.session.rollback()
    
    # Step 5: Show updated movies
    print("\n4. Movies with images:")
    result = db.session.execute(text("SELECT Movie_ID, Title, Image_URL FROM movie LIMIT 5"))
    for row in result:
        image_status = "✅ Has image" if row[2] else "❌ No image"
        print(f"   {row[0]}. {row[1]:<30} {image_status}")
    
    print("\n" + "=" * 80)
    print("✅ DATABASE UPDATED - Movie table now supports images!")
    print("=" * 80)
    print("\nNext steps:")
    print("  1. Update Movie model in database.py")
    print("  2. Add image upload endpoint in backend")
    print("  3. Update admin UI to upload images")
    print("  4. Update movie cards to display images")
