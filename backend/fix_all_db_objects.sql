-- ============================================================================
-- FIX ALL DATABASE OBJECTS TO USE HAS TABLE INSTEAD OF SHOW TABLE
-- ============================================================================

USE movie_booking_db;

-- Drop existing objects that reference 'show' table
DROP FUNCTION IF EXISTS fn_get_available_seats;
DROP PROCEDURE IF EXISTS sp_create_booking;
DROP PROCEDURE IF EXISTS sp_cancel_booking;
DROP PROCEDURE IF EXISTS sp_get_theater_stats;
DROP TRIGGER IF EXISTS trg_check_capacity_before_booking;

DELIMITER //

-- ============================================================================
-- FUNCTION 1: fn_get_available_seats (FIXED TO USE HAS TABLE)
-- ============================================================================
CREATE FUNCTION fn_get_available_seats(
    p_theater_id INT,
    p_movie_id INT,
    p_show_date DATE,
    p_show_time TIME
) RETURNS INT
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_capacity INT;
    DECLARE v_booked_seats INT;
    
    -- Get theater capacity
    SELECT Capacity INTO v_capacity
    FROM theater
    WHERE Theater_ID = p_theater_id AND Is_Active = TRUE;
    
    -- Check if show exists in HAS table
    IF NOT EXISTS (
        SELECT 1 FROM has 
        WHERE Theater_ID = p_theater_id 
          AND Movie_ID = p_movie_id
          AND Show_Date = p_show_date
          AND Show_Time = p_show_time
    ) THEN
        RETURN NULL;
    END IF;
    
    -- Get booked seats from booking table
    SELECT IFNULL(SUM(Seats), 0) INTO v_booked_seats
    FROM booking
    WHERE Theater_ID = p_theater_id
      AND Movie_ID = p_movie_id
      AND Show_Date = p_show_date
      AND Show_Time = p_show_time
      AND Status = 'CONFIRMED';
    
    RETURN v_capacity - v_booked_seats;
END //

-- ============================================================================
-- PROCEDURE 1: sp_create_booking (FIXED TO USE HAS TABLE)
-- ============================================================================
CREATE PROCEDURE sp_create_booking(
    IN p_user_id INT,
    IN p_theater_id INT,
    IN p_movie_id INT,
    IN p_show_date DATE,
    IN p_show_time TIME,
    IN p_seats INT,
    IN p_base_amount DECIMAL(10,2),
    OUT p_booking_id INT,
    OUT p_final_amount DECIMAL(10,2),
    OUT p_discount_percent DECIMAL(5,2)
)
BEGIN
    DECLARE v_available_seats INT;
    DECLARE v_loyalty_points INT;
    DECLARE v_discount_amount DECIMAL(10,2);
    DECLARE v_show_id INT;
    
    -- Check if show exists in HAS table
    IF NOT EXISTS (
        SELECT 1 FROM has 
        WHERE Theater_ID = p_theater_id 
          AND Movie_ID = p_movie_id
          AND Show_Date = p_show_date
          AND Show_Time = p_show_time
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Show does not exist';
    END IF;
    
    -- Check available seats
    SET v_available_seats = fn_get_available_seats(p_theater_id, p_movie_id, p_show_date, p_show_time);
    
    IF v_available_seats IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Show not found';
    END IF;
    
    IF p_seats > v_available_seats THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Not enough seats available';
    END IF;
    
    -- Calculate discount using the function
    SET p_final_amount = fn_calculate_loyalty_discount(p_user_id, p_base_amount);
    SET v_discount_amount = p_base_amount - p_final_amount;
    SET p_discount_percent = (v_discount_amount / p_base_amount) * 100;
    
    -- Generate Show_ID as hash
    SET v_show_id = ABS(CONV(SUBSTRING(MD5(CONCAT(p_theater_id, '-', p_movie_id, '-', p_show_date, '-', p_show_time)), 1, 8), 16, 10)) % 2147483647;
    
    -- Create booking
    INSERT INTO booking (
        User_ID, Show_ID, Theater_ID, Movie_ID, Show_Date, Show_Time,
        Seats, Total_amount, Status, Payment_Status
    ) VALUES (
        p_user_id, v_show_id, p_theater_id, p_movie_id, p_show_date, p_show_time,
        p_seats, p_final_amount, 'CONFIRMED', 'PENDING'
    );
    
    SET p_booking_id = LAST_INSERT_ID();
    
    -- Update loyalty points (10 points per ₹100)
    UPDATE user
    SET Loyalty_Points = Loyalty_Points + FLOOR(p_final_amount / 10)
    WHERE User_ID = p_user_id;
END //

-- ============================================================================
-- PROCEDURE 2: sp_cancel_booking (NO CHANGES NEEDED - doesn't reference show)
-- ============================================================================
CREATE PROCEDURE sp_cancel_booking(
    IN p_booking_id INT
)
BEGIN
    DECLARE v_status VARCHAR(20);
    DECLARE v_payment_status VARCHAR(20);
    
    -- Get booking status
    SELECT Status, Payment_Status INTO v_status, v_payment_status
    FROM booking
    WHERE Booking_ID = p_booking_id;
    
    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking not found';
    END IF;
    
    IF v_status = 'CANCELLED' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Booking already cancelled';
    END IF;
    
    -- Cancel the booking
    UPDATE booking
    SET Status = 'CANCELLED'
    WHERE Booking_ID = p_booking_id;
    
    -- If payment was made, process refund
    IF v_payment_status = 'PAID' THEN
        UPDATE booking
        SET Payment_Status = 'REFUNDED'
        WHERE Booking_ID = p_booking_id;
    END IF;
END //

-- ============================================================================
-- PROCEDURE 3: sp_get_theater_stats (FIXED TO USE HAS TABLE)
-- ============================================================================
CREATE PROCEDURE sp_get_theater_stats(
    IN p_theater_id INT
)
BEGIN
    SELECT 
        t.Theater_ID,
        t.Name,
        t.Location,
        t.Capacity,
        COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time, h.Movie_ID)) AS Total_Shows,
        IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Total_Booked_Seats,
        ROUND(
            (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
            NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time, h.Movie_ID)), 0)) * 100,
            2
        ) AS Occupancy_Percentage,
        IFNULL(SUM(CASE WHEN b.Payment_Status = 'PAID' THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue
    FROM theater t
    LEFT JOIN has h ON t.Theater_ID = h.Theater_ID
    LEFT JOIN booking b ON t.Theater_ID = b.Theater_ID 
        AND h.Movie_ID = b.Movie_ID
        AND h.Show_Date = b.Show_Date
        AND h.Show_Time = b.Show_Time
    WHERE t.Theater_ID = p_theater_id AND t.Is_Active = TRUE
    GROUP BY t.Theater_ID, t.Name, t.Location, t.Capacity;
END //

-- ============================================================================
-- TRIGGER 1: trg_check_capacity_before_booking (FIXED TO USE HAS TABLE)
-- ============================================================================
CREATE TRIGGER trg_check_capacity_before_booking
BEFORE INSERT ON booking
FOR EACH ROW
BEGIN
    DECLARE v_capacity INT;
    DECLARE v_booked_seats INT;
    
    -- Check if show exists in HAS table
    IF NOT EXISTS (
        SELECT 1 FROM has 
        WHERE Theater_ID = NEW.Theater_ID 
          AND Movie_ID = NEW.Movie_ID
          AND Show_Date = NEW.Show_Date
          AND Show_Time = NEW.Show_Time
    ) THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Show does not exist in schedule';
    END IF;
    
    -- Get theater capacity
    SELECT Capacity INTO v_capacity
    FROM theater
    WHERE Theater_ID = NEW.Theater_ID;
    
    -- Get already booked seats for this show
    SELECT IFNULL(SUM(Seats), 0) INTO v_booked_seats
    FROM booking
    WHERE Theater_ID = NEW.Theater_ID
      AND Movie_ID = NEW.Movie_ID
      AND Show_Date = NEW.Show_Date
      AND Show_Time = NEW.Show_Time
      AND Status = 'CONFIRMED';
    
    -- Check if new booking exceeds capacity
    IF (v_booked_seats + NEW.Seats) > v_capacity THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Booking exceeds theater capacity';
    END IF;
END //

DELIMITER ;

-- ============================================================================
-- VERIFY ALL OBJECTS
-- ============================================================================
SELECT 'Database objects fixed to use HAS table!' AS Status;

SELECT '✅ Functions:' AS Category, COUNT(*) AS Count
FROM information_schema.ROUTINES 
WHERE ROUTINE_TYPE = 'FUNCTION' AND ROUTINE_SCHEMA = 'movie_booking_db'
UNION ALL
SELECT '✅ Procedures:', COUNT(*)
FROM information_schema.ROUTINES 
WHERE ROUTINE_TYPE = 'PROCEDURE' AND ROUTINE_SCHEMA = 'movie_booking_db'
UNION ALL
SELECT '✅ Triggers:', COUNT(*)
FROM information_schema.TRIGGERS 
WHERE TRIGGER_SCHEMA = 'movie_booking_db'
UNION ALL
SELECT '✅ Views:', COUNT(*)
FROM information_schema.VIEWS 
WHERE TABLE_SCHEMA = 'movie_booking_db';
