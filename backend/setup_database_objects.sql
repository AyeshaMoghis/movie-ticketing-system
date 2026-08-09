-- ============================================================================
-- SETUP DATABASE OBJECTS FOR MOVIE BOOKING SYSTEM
-- This script creates all functions, procedures, triggers, and views
-- Updated to work with the current database structure (Show table)
-- ============================================================================

USE movie_booking_db;

-- Drop existing objects if they exist
DROP FUNCTION IF EXISTS fn_get_available_seats;
DROP FUNCTION IF EXISTS fn_calculate_loyalty_discount;
DROP FUNCTION IF EXISTS fn_get_user_booking_count;
DROP PROCEDURE IF EXISTS sp_create_booking;
DROP PROCEDURE IF EXISTS sp_get_theater_stats;
DROP PROCEDURE IF EXISTS sp_cancel_booking;
DROP TRIGGER IF EXISTS trg_check_capacity_before_booking;
DROP TRIGGER IF EXISTS trg_audit_booking_changes;
DROP VIEW IF EXISTS vw_popular_movies;
DROP VIEW IF EXISTS vw_theater_occupancy;
DROP VIEW IF EXISTS vw_user_activity;

-- ============================================================================
-- SECTION 1: FUNCTIONS
-- ============================================================================

-- FUNCTION 1: fn_get_available_seats
-- Calculates available seats for a specific show
DELIMITER //
CREATE FUNCTION fn_get_available_seats(
    p_theater_id INT,
    p_movie_id INT,
    p_show_date DATE,
    p_show_time TIME
)
RETURNS INT
DETERMINISTIC
READS SQL DATA
COMMENT 'Returns available seats for a specific show'
BEGIN
    DECLARE capacity INT;
    DECLARE booked_seats INT;
    
    -- Get theater capacity
    SELECT Capacity INTO capacity
    FROM Theater
    WHERE Theater_ID = p_theater_id;
    
    -- Calculate booked seats
    SELECT IFNULL(SUM(Seats), 0) INTO booked_seats
    FROM Booking
    WHERE Theater_ID = p_theater_id
      AND Movie_ID = p_movie_id
      AND Show_Date = p_show_date
      AND Show_Time = p_show_time
      AND Status = 'CONFIRMED';
    
    RETURN capacity - booked_seats;
END//
DELIMITER ;

-- FUNCTION 2: fn_calculate_loyalty_discount
-- Calculates discounted price based on loyalty points (not booking count)
DELIMITER //
CREATE FUNCTION fn_calculate_loyalty_discount(p_user_id INT, base_amount DECIMAL(10,2))
RETURNS DECIMAL(10, 2)
DETERMINISTIC
READS SQL DATA
COMMENT 'Calculates loyalty discount based on loyalty points'
BEGIN
    DECLARE loyalty_points INT;
    DECLARE discount_percent DECIMAL(5, 2);
    DECLARE final_amount DECIMAL(10, 2);
    
    -- Get user's loyalty points
    SELECT Loyalty_Points INTO loyalty_points
    FROM User
    WHERE User_ID = p_user_id;
    
    -- Determine discount based on points
    IF loyalty_points >= 100 THEN
        SET discount_percent = 0.10;  -- 10% off
    ELSEIF loyalty_points >= 50 THEN
        SET discount_percent = 0.05;  -- 5% off
    ELSE
        SET discount_percent = 0.00;  -- No discount
    END IF;
    
    SET final_amount = base_amount - (base_amount * discount_percent);
    
    RETURN final_amount;
END//
DELIMITER ;

-- FUNCTION 3: fn_get_user_booking_count
-- Returns total confirmed bookings for a user
DELIMITER //
CREATE FUNCTION fn_get_user_booking_count(p_user_id INT)
RETURNS INT
DETERMINISTIC
READS SQL DATA
COMMENT 'Returns total booking count for a user'
BEGIN
    DECLARE booking_count INT;
    
    SELECT COUNT(*) INTO booking_count
    FROM Booking
    WHERE User_ID = p_user_id
      AND Status = 'CONFIRMED';
    
    RETURN booking_count;
END//
DELIMITER ;

-- ============================================================================
-- SECTION 2: STORED PROCEDURES
-- ============================================================================

-- PROCEDURE 1: sp_create_booking
-- Creates a booking with validation and loyalty discount
-- NOTE: This is the updated version that works with Show table
DELIMITER //
CREATE PROCEDURE sp_create_booking(
    IN p_user_id INT,
    IN p_theater_id INT,
    IN p_movie_id INT,
    IN p_show_date DATE,
    IN p_show_time TIME,
    IN p_seats INT,
    IN p_base_amount DECIMAL(10, 2),
    OUT p_booking_id INT,
    OUT p_final_amount DECIMAL(10, 2),
    OUT p_discount_applied DECIMAL(5, 2)
)
BEGIN
    DECLARE available_seats INT;
    DECLARE original_amount DECIMAL(10, 2);
    DECLARE show_id_hash INT;
    
    -- Validate user exists and is active
    IF NOT EXISTS (SELECT 1 FROM User WHERE User_ID = p_user_id AND Is_Active = TRUE) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'User does not exist or is inactive';
    END IF;
    
    -- Validate show exists in Show table
    IF NOT EXISTS (
        SELECT 1 FROM `Show` 
        WHERE Theater_ID = p_theater_id 
          AND Movie_ID = p_movie_id 
          AND Show_Date = p_show_date 
          AND Show_Time = p_show_time
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Show does not exist';
    END IF;
    
    -- Check seat availability
    SET available_seats = fn_get_available_seats(
        p_theater_id, p_movie_id, p_show_date, p_show_time
    );
    
    IF p_seats > available_seats THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Not enough seats available';
    END IF;
    
    -- Calculate discount
    SET original_amount = p_base_amount;
    SET p_final_amount = fn_calculate_loyalty_discount(p_user_id, p_base_amount);
    SET p_discount_applied = ((original_amount - p_final_amount) / original_amount) * 100;
    
    -- Generate Show_ID hash (same logic as Python)
    SET show_id_hash = ABS(CRC32(CONCAT(p_theater_id, '-', p_movie_id, '-', p_show_date, '-', p_show_time)));
    
    -- Insert booking
    INSERT INTO Booking (
        User_ID, Show_ID, Theater_ID, Movie_ID, 
        Seats, Total_amount, Show_Date, Show_Time,
        Status, Payment_Status
    )
    VALUES (
        p_user_id, 
        show_id_hash,
        p_theater_id,
        p_movie_id,
        p_seats,
        p_final_amount,
        p_show_date,
        p_show_time,
        'CONFIRMED',
        'PENDING'
    );
    
    SET p_booking_id = LAST_INSERT_ID();
    
    -- Award loyalty points (10 points per ₹10 spent)
    UPDATE User 
    SET Loyalty_Points = Loyalty_Points + FLOOR(p_final_amount / 10)
    WHERE User_ID = p_user_id;
END//
DELIMITER ;

-- PROCEDURE 2: sp_get_theater_stats
-- Retrieves comprehensive statistics for a theater
DELIMITER //
CREATE PROCEDURE sp_get_theater_stats(IN p_theater_id INT)
BEGIN
    SELECT 
        t.Theater_ID,
        t.Name AS Theater_Name,
        t.Location,
        t.Capacity,
        COUNT(DISTINCT b.ID) AS Total_Bookings,
        IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Total_Seats_Booked,
        IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
            THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue,
        COUNT(DISTINCT s.Movie_ID) AS Movies_Shown,
        COUNT(DISTINCT b.User_ID) AS Unique_Customers,
        ROUND(
            (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
            NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(s.Show_Date, s.Show_Time)), 0)) * 100, 
            2
        ) AS Average_Occupancy_Percentage
    FROM Theater t
    LEFT JOIN Booking b ON t.Theater_ID = b.Theater_ID
    LEFT JOIN `Show` s ON t.Theater_ID = s.Theater_ID
    WHERE t.Theater_ID = p_theater_id
    GROUP BY t.Theater_ID;
END//
DELIMITER ;

-- PROCEDURE 3: sp_cancel_booking
-- Cancels a booking with validation
DELIMITER //
CREATE PROCEDURE sp_cancel_booking(
    IN p_booking_id INT,
    IN p_user_id INT
)
BEGIN
    DECLARE v_show_date DATE;
    DECLARE v_show_time TIME;
    DECLARE v_booking_user INT;
    DECLARE v_status VARCHAR(20);
    DECLARE v_total_amount DECIMAL(10,2);
    DECLARE v_payment_status VARCHAR(20);
    DECLARE show_datetime DATETIME;
    
    -- Get booking details
    SELECT User_ID, Show_Date, Show_Time, Status, Total_amount, Payment_Status
    INTO v_booking_user, v_show_date, v_show_time, v_status, v_total_amount, v_payment_status
    FROM Booking
    WHERE ID = p_booking_id;
    
    -- Validate booking exists
    IF v_booking_user IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Booking does not exist';
    END IF;
    
    -- Validate user owns this booking
    IF v_booking_user != p_user_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'User not authorized to cancel this booking';
    END IF;
    
    -- Check if already cancelled
    IF v_status = 'CANCELLED' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Booking is already cancelled';
    END IF;
    
    -- Check if show is in the future (at least 1 hour before)
    SET show_datetime = TIMESTAMP(v_show_date, v_show_time);
    IF NOW() >= DATE_SUB(show_datetime, INTERVAL 1 HOUR) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot cancel booking less than 1 hour before show';
    END IF;
    
    -- Cancel the booking
    UPDATE Booking
    SET Status = 'CANCELLED',
        Payment_Status = 'REFUNDED'
    WHERE ID = p_booking_id;
    
    -- Refund loyalty points if payment was made
    IF v_payment_status = 'PAID' THEN
        UPDATE User
        SET Loyalty_Points = GREATEST(0, Loyalty_Points - FLOOR(v_total_amount / 10))
        WHERE User_ID = p_user_id;
    END IF;
    
    SELECT 'Booking cancelled successfully' AS Message;
END//
DELIMITER ;

-- ============================================================================
-- SECTION 3: TRIGGERS
-- ============================================================================

-- TRIGGER 1: trg_check_capacity_before_booking
-- Prevents overbooking by validating seat availability
DELIMITER //
CREATE TRIGGER trg_check_capacity_before_booking
BEFORE INSERT ON Booking
FOR EACH ROW
BEGIN
    DECLARE available_seats INT;
    
    -- Calculate available seats
    SET available_seats = fn_get_available_seats(
        NEW.Theater_ID,
        NEW.Movie_ID,
        NEW.Show_Date,
        NEW.Show_Time
    );
    
    -- Validate seats
    IF NEW.Seats > available_seats THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Booking exceeds available seats for this show';
    END IF;
    
    IF NEW.Seats <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Number of seats must be greater than zero';
    END IF;
    
    IF NEW.Total_amount < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Total amount cannot be negative';
    END IF;
END//
DELIMITER ;

-- TRIGGER 2: trg_audit_booking_changes
-- Logs all booking modifications to audit table
DELIMITER //
CREATE TRIGGER trg_audit_booking_changes
AFTER UPDATE ON Booking
FOR EACH ROW
BEGIN
    INSERT INTO Booking_Audit (
        Booking_ID, Action, 
        Old_Seats, New_Seats,
        Old_Amount, New_Amount,
        Old_Status, New_Status,
        Changed_By
    )
    VALUES (
        NEW.ID, 'UPDATE',
        OLD.Seats, NEW.Seats,
        OLD.Total_amount, NEW.Total_amount,
        OLD.Status, NEW.Status,
        USER()
    );
END//
DELIMITER ;

-- ============================================================================
-- SECTION 4: VIEWS
-- ============================================================================

-- VIEW 1: vw_popular_movies
-- Shows movies ranked by popularity (bookings and revenue)
CREATE VIEW vw_popular_movies AS
SELECT 
    m.Movie_ID,
    m.Title,
    m.Genre,
    m.Duration,
    m.Rating,
    m.Release_Date,
    COUNT(DISTINCT b.ID) AS Total_Bookings,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Total_Seats_Sold,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
        THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue
FROM Movie m
LEFT JOIN Booking b ON m.Movie_ID = b.Movie_ID
WHERE m.Is_Active = TRUE
GROUP BY m.Movie_ID, m.Title, m.Genre, m.Duration, m.Rating, m.Release_Date
ORDER BY Total_Bookings DESC, Total_Revenue DESC;

-- VIEW 2: vw_theater_occupancy
-- Shows real-time occupancy statistics for each theater
CREATE VIEW vw_theater_occupancy AS
SELECT 
    t.Theater_ID,
    t.Name AS Theater_Name,
    t.Location,
    t.Capacity,
    COUNT(DISTINCT CONCAT(s.Show_Date, s.Show_Time, s.Movie_ID)) AS Total_Shows,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Booked_Seats,
    ROUND(
        (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
        NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(s.Show_Date, s.Show_Time, s.Movie_ID)), 0)) * 100,
        2
    ) AS Occupancy_Percentage,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
        THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue
FROM Theater t
LEFT JOIN `Show` s ON t.Theater_ID = s.Theater_ID
LEFT JOIN Booking b ON t.Theater_ID = b.Theater_ID 
    AND s.Movie_ID = b.Movie_ID
    AND s.Show_Date = b.Show_Date
    AND s.Show_Time = b.Show_Time
WHERE t.Is_Active = TRUE
GROUP BY t.Theater_ID, t.Name, t.Location, t.Capacity;

-- VIEW 3: vw_user_activity
-- Comprehensive user activity and spending summary
CREATE VIEW vw_user_activity AS
SELECT 
    u.User_ID,
    u.Name,
    u.Email,
    u.Loyalty_Points,
    fn_get_user_booking_count(u.User_ID) AS Total_Bookings,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
        THEN b.Total_amount ELSE 0 END), 0) AS Total_Spent,
    MAX(b.Booking_Date) AS Last_Booking_Date,
    CASE
        WHEN u.Loyalty_Points >= 200 THEN 'Platinum'
        WHEN u.Loyalty_Points >= 100 THEN 'Gold'
        WHEN u.Loyalty_Points >= 50 THEN 'Silver'
        ELSE 'Bronze'
    END AS Loyalty_Tier
FROM User u
LEFT JOIN Booking b ON u.User_ID = b.User_ID
WHERE u.Is_Active = TRUE
GROUP BY u.User_ID, u.Name, u.Email, u.Loyalty_Points;

-- ============================================================================
-- VERIFICATION
-- ============================================================================
SELECT 'Database objects created successfully!' AS Status;
SELECT 'Functions: fn_get_available_seats, fn_calculate_loyalty_discount, fn_get_user_booking_count' AS Created;
SELECT 'Procedures: sp_create_booking, sp_get_theater_stats, sp_cancel_booking' AS Created;
SELECT 'Triggers: trg_check_capacity_before_booking, trg_audit_booking_changes' AS Created;
SELECT 'Views: vw_popular_movies, vw_theater_occupancy, vw_user_activity' AS Created;
