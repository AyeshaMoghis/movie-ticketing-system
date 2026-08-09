CREATE TABLE Admin (
    Admin_ID INT PRIMARY KEY AUTO_INCREMENT,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Last_Login TIMESTAMP NULL,
    Is_Active BOOLEAN DEFAULT TRUE,
    INDEX idx_admin_email (Email)
) COMMENT = 'Stores administrator information';

CREATE TABLE Theater (
    Theater_ID INT PRIMARY KEY AUTO_INCREMENT,
    Owner_ID INT NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Location VARCHAR(255) NOT NULL,
    Capacity INT NOT NULL CHECK (Capacity > 0),
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Updated_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    Is_Active BOOLEAN DEFAULT TRUE,
    INDEX idx_theater_owner (Owner_ID),
    INDEX idx_theater_location (Location)
) COMMENT = 'Stores theater/cinema hall information';

CREATE TABLE OWNS (
    Admin_ID INT NOT NULL,
    Theater_ID INT NOT NULL,
    Ownership_Date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (Admin_ID, Theater_ID),
    FOREIGN KEY (Admin_ID) REFERENCES Admin(Admin_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Theater_ID) REFERENCES Theater(Theater_ID) ON DELETE CASCADE ON UPDATE CASCADE
) COMMENT = 'Relationship: Admin owns Theater (1:n)';

CREATE TABLE User (
    User_ID INT PRIMARY KEY AUTO_INCREMENT,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    Phone VARCHAR(20),
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Last_Login TIMESTAMP NULL,
    Is_Active BOOLEAN DEFAULT TRUE,
    Loyalty_Points INT DEFAULT 0,
    INDEX idx_user_email (Email)
) COMMENT = 'Stores customer/user information';

CREATE TABLE Movie (
    Movie_ID INT PRIMARY KEY AUTO_INCREMENT,
    Title VARCHAR(200) NOT NULL,
    Genre VARCHAR(50),
    Duration INT CHECK (Duration > 0),
    Release_Date DATE,
    Rating DECIMAL(3,1) CHECK (Rating >= 0 AND Rating <= 10),
    Description TEXT,
    Added_by INT,
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Is_Active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (Added_by) REFERENCES Admin(Admin_ID) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX idx_movie_genre (Genre),
    INDEX idx_movie_rating (Rating)
) COMMENT = 'Stores movie information';

CREATE TABLE HAS (
    Theater_ID INT NOT NULL,
    Movie_ID INT NOT NULL,
    Show_Date DATE NOT NULL,
    Show_Time TIME NOT NULL,
    Ticket_Price DECIMAL(10, 2) NOT NULL CHECK (Ticket_Price > 0),
    Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (Theater_ID, Movie_ID, Show_Date, Show_Time),
    FOREIGN KEY (Theater_ID) REFERENCES Theater(Theater_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Movie_ID) REFERENCES Movie(Movie_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_has_show_date (Show_Date)
) COMMENT = 'Relationship: Theater has Movie (shows scheduling)';

CREATE TABLE WATCHES (
    User_ID INT NOT NULL,
    Movie_ID INT NOT NULL,
    Watch_Date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Rating INT CHECK (Rating >= 1 AND Rating <= 5),
    Review TEXT,
    PRIMARY KEY (User_ID, Movie_ID),
    FOREIGN KEY (User_ID) REFERENCES User(User_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Movie_ID) REFERENCES Movie(Movie_ID) ON DELETE CASCADE ON UPDATE CASCADE
) COMMENT = 'Relationship: User watches Movie (n:m)';

CREATE TABLE Booking (
    ID INT PRIMARY KEY AUTO_INCREMENT,
    User_ID INT NOT NULL,
    Show_ID INT NOT NULL,
    Theater_ID INT NOT NULL,
    Movie_ID INT NOT NULL,
    Seats INT NOT NULL CHECK (Seats > 0),
    Total_amount DECIMAL(10, 2) NOT NULL CHECK (Total_amount >= 0),
    Booking_Date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Show_Date DATE NOT NULL,
    Show_Time TIME NOT NULL,
    Status ENUM('CONFIRMED', 'CANCELLED', 'COMPLETED') DEFAULT 'CONFIRMED',
    Payment_Status ENUM('PENDING', 'PAID', 'REFUNDED') DEFAULT 'PENDING',
    FOREIGN KEY (User_ID) REFERENCES User(User_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Theater_ID) REFERENCES Theater(Theater_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Movie_ID) REFERENCES Movie(Movie_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_booking_user (User_ID),
    INDEX idx_booking_status (Status),
    INDEX idx_booking_show_date (Show_Date, Show_Time)
) COMMENT = 'Stores booking/ticket information';

CREATE TABLE BOOKS (
    User_ID INT NOT NULL,
    Booking_ID INT NOT NULL,
    Booking_Created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (User_ID, Booking_ID),
    FOREIGN KEY (User_ID) REFERENCES User(User_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Booking_ID) REFERENCES Booking(ID) ON DELETE CASCADE ON UPDATE CASCADE
) COMMENT = 'Relationship: User books Booking (1:n)';

CREATE TABLE Booking_Audit (
    Audit_ID INT PRIMARY KEY AUTO_INCREMENT,
    Booking_ID INT,
    Action VARCHAR(20) NOT NULL,
    Old_Seats INT,
    New_Seats INT,
    Old_Amount DECIMAL(10, 2),
    New_Amount DECIMAL(10, 2),
    Old_Status VARCHAR(20),
    New_Status VARCHAR(20),
    Changed_By VARCHAR(100),
    Changed_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_audit_booking (Booking_ID),
    INDEX idx_audit_action (Action)
) COMMENT = 'Audit trail for booking operations';

-- ============================================================================
-- SECTION 3: STORED FUNCTIONS (3 ESSENTIAL)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- FUNCTION 1: fn_get_available_seats
-- Description: Calculates available seats for a specific show
-- Usage: SELECT fn_get_available_seats(1, 2, '2025-11-01', '18:00:00');
-- ----------------------------------------------------------------------------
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
    
    SELECT Capacity INTO capacity
    FROM Theater
    WHERE Theater_ID = p_theater_id;
    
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

-- ----------------------------------------------------------------------------
-- FUNCTION 2: fn_calculate_loyalty_discount
-- Description: Calculates discounted price based on booking history
-- Tiers: 20+ bookings (20% off), 10-19 (10% off), 5-9 (5% off), <5 (0%)
-- Usage: SELECT fn_calculate_loyalty_discount(1, 500.00);
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE FUNCTION fn_calculate_loyalty_discount(user_id INT, base_amount DECIMAL(10,2))
RETURNS DECIMAL(10, 2)
DETERMINISTIC
READS SQL DATA
COMMENT 'Calculates loyalty discount based on booking history'
BEGIN
    DECLARE booking_count INT;
    DECLARE discount_percent DECIMAL(5, 2);
    DECLARE final_amount DECIMAL(10, 2);
    
    SELECT COUNT(*) INTO booking_count
    FROM Booking
    WHERE User_ID = user_id
      AND Status = 'CONFIRMED';
    
    IF booking_count >= 20 THEN
        SET discount_percent = 0.20;
    ELSEIF booking_count >= 10 THEN
        SET discount_percent = 0.10;
    ELSEIF booking_count >= 5 THEN
        SET discount_percent = 0.05;
    ELSE
        SET discount_percent = 0.00;
    END IF;
    
    SET final_amount = base_amount - (base_amount * discount_percent);
    
    RETURN final_amount;
END//
DELIMITER ;

-- ----------------------------------------------------------------------------
-- FUNCTION 3: fn_get_user_booking_count
-- Description: Returns total confirmed bookings for a user
-- Usage: SELECT fn_get_user_booking_count(1);
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE FUNCTION fn_get_user_booking_count(user_id INT)
RETURNS INT
DETERMINISTIC
READS SQL DATA
COMMENT 'Returns total booking count for a user'
BEGIN
    DECLARE booking_count INT;
    
    SELECT COUNT(*) INTO booking_count
    FROM Booking
    WHERE User_ID = user_id
      AND Status = 'CONFIRMED';
    
    RETURN booking_count;
END//
DELIMITER ;

-- ============================================================================
-- SECTION 4: STORED PROCEDURES (3 ESSENTIAL)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- PROCEDURE 1: sp_create_booking
-- Description: Creates a booking with validation and loyalty discount
-- Usage:
--   CALL sp_create_booking(1, 2, 3, '2025-11-01', '18:00:00', 3, 450.00,
--        @booking_id, @final_amount, @discount);
--   SELECT @booking_id, @final_amount, @discount;
-- ----------------------------------------------------------------------------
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
    
    IF NOT EXISTS (SELECT 1 FROM User WHERE User_ID = p_user_id AND Is_Active = TRUE) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'User does not exist or is inactive';
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM HAS 
        WHERE Theater_ID = p_theater_id 
          AND Movie_ID = p_movie_id 
          AND Show_Date = p_show_date 
          AND Show_Time = p_show_time
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Show does not exist';
    END IF;
    
    SET available_seats = fn_get_available_seats(
        p_theater_id, p_movie_id, p_show_date, p_show_time
    );
    
    IF p_seats > available_seats THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Not enough seats available';
    END IF;
    
    SET original_amount = p_base_amount;
    SET p_final_amount = fn_calculate_loyalty_discount(p_user_id, p_base_amount);
    SET p_discount_applied = ((original_amount - p_final_amount) / original_amount) * 100;
    
    INSERT INTO Booking (
        User_ID, Show_ID, Theater_ID, Movie_ID, 
        Seats, Total_amount, Show_Date, Show_Time,
        Status, Payment_Status
    )
    VALUES (
        p_user_id, 
        CONCAT(p_theater_id, '-', p_movie_id, '-', p_show_date, '-', p_show_time),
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
    
    UPDATE User 
    SET Loyalty_Points = Loyalty_Points + FLOOR(p_final_amount / 10)
    WHERE User_ID = p_user_id;
END//
DELIMITER ;

-- ----------------------------------------------------------------------------
-- PROCEDURE 2: sp_get_theater_stats
-- Description: Retrieves comprehensive statistics for a theater
-- Usage: CALL sp_get_theater_stats(1);
-- ----------------------------------------------------------------------------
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
        COUNT(DISTINCT h.Movie_ID) AS Movies_Shown,
        COUNT(DISTINCT b.User_ID) AS Unique_Customers,
        ROUND(
            (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
            NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time)), 0)) * 100, 
            2
        ) AS Average_Occupancy_Percentage
    FROM Theater t
    LEFT JOIN Booking b ON t.Theater_ID = b.Theater_ID
    LEFT JOIN HAS h ON t.Theater_ID = h.Theater_ID
    WHERE t.Theater_ID = p_theater_id
    GROUP BY t.Theater_ID;
END//
DELIMITER ;

-- ----------------------------------------------------------------------------
-- PROCEDURE 3: sp_cancel_booking
-- Description: Cancels a booking with validation and refund processing
-- Usage: CALL sp_cancel_booking(5, 1);
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE sp_cancel_booking(
    IN p_booking_id INT,
    IN p_user_id INT
)
BEGIN
    DECLARE v_show_date DATE;
    DECLARE v_booking_user INT;
    DECLARE v_status VARCHAR(20);
    DECLARE days_until_show INT;
    
    SELECT User_ID, Show_Date, Status INTO v_booking_user, v_show_date, v_status
    FROM Booking
    WHERE ID = p_booking_id;
    
    IF v_booking_user IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Booking does not exist';
    END IF;
    
    IF v_booking_user != p_user_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'User not authorized to cancel this booking';
    END IF;
    
    IF v_status = 'CANCELLED' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Booking is already cancelled';
    END IF;
    
    SET days_until_show = DATEDIFF(v_show_date, CURDATE());
    
    IF days_until_show < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot cancel booking for past shows';
    END IF;
    
    UPDATE Booking
    SET Status = 'CANCELLED',
        Payment_Status = 'REFUNDED'
    WHERE ID = p_booking_id;
    
    UPDATE User
    SET Loyalty_Points = GREATEST(0, Loyalty_Points - (
        SELECT FLOOR(Total_amount / 20) FROM Booking WHERE ID = p_booking_id
    ))
    WHERE User_ID = p_user_id;
    
    SELECT 'Booking cancelled successfully' AS Message, days_until_show AS Days_Before_Show;
END//
DELIMITER ;

-- ============================================================================
-- SECTION 5: TRIGGERS (3 ESSENTIAL)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- TRIGGER 1: trg_check_capacity_before_booking
-- Type: BEFORE INSERT on Booking
-- Description: Prevents overbooking by validating seat availability
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE TRIGGER trg_check_capacity_before_booking
BEFORE INSERT ON Booking
FOR EACH ROW
BEGIN
    DECLARE available_seats INT;
    
    SET available_seats = fn_get_available_seats(
        NEW.Theater_ID,
        NEW.Movie_ID,
        NEW.Show_Date,
        NEW.Show_Time
    );
    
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

-- ----------------------------------------------------------------------------
-- TRIGGER 2: trg_auto_create_books_relation
-- Type: AFTER INSERT on Booking
-- Description: Automatically creates BOOKS relationship entry
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE TRIGGER trg_auto_create_books_relation
AFTER INSERT ON Booking
FOR EACH ROW
BEGIN
    INSERT INTO BOOKS (User_ID, Booking_ID, Booking_Created)
    VALUES (NEW.User_ID, NEW.ID, NEW.Booking_Date);
    
    INSERT IGNORE INTO WATCHES (User_ID, Movie_ID, Watch_Date)
    VALUES (NEW.User_ID, NEW.Movie_ID, NEW.Booking_Date);
END//
DELIMITER ;

-- ----------------------------------------------------------------------------
-- TRIGGER 3: trg_audit_booking_changes
-- Type: AFTER UPDATE on Booking
-- Description: Logs all booking modifications to audit table
-- ----------------------------------------------------------------------------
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
-- SECTION 6: VIEWS (3 ESSENTIAL)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- VIEW 1: vw_popular_movies
-- Description: Shows movies ranked by popularity (bookings and revenue)
-- Usage: SELECT * FROM vw_popular_movies LIMIT 10;
-- ----------------------------------------------------------------------------
CREATE VIEW vw_popular_movies AS
SELECT 
    m.Movie_ID,
    m.Title,
    m.Genre,
    m.Duration,
    m.Rating,
    m.Release_Date,
    COUNT(DISTINCT b.ID) AS Total_Bookings,
    SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END) AS Total_Seats_Sold,
    SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
        THEN b.Total_amount ELSE 0 END) AS Total_Revenue,
    AVG(w.Rating) AS Average_User_Rating,
    COUNT(DISTINCT w.User_ID) AS Total_Watchers
FROM Movie m
LEFT JOIN Booking b ON m.Movie_ID = b.Movie_ID
LEFT JOIN WATCHES w ON m.Movie_ID = w.Movie_ID
WHERE m.Is_Active = TRUE
GROUP BY m.Movie_ID
ORDER BY Total_Bookings DESC, Total_Revenue DESC;

-- ----------------------------------------------------------------------------
-- VIEW 2: vw_theater_occupancy
-- Description: Shows real-time occupancy statistics for each theater
-- Usage: SELECT * FROM vw_theater_occupancy WHERE Occupancy_Percentage > 80;
-- ----------------------------------------------------------------------------
CREATE VIEW vw_theater_occupancy AS
SELECT 
    t.Theater_ID,
    t.Name AS Theater_Name,
    t.Location,
    t.Capacity,
    COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time, h.Movie_ID)) AS Total_Shows,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Booked_Seats,
    ROUND(
        (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
        NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time, h.Movie_ID)), 0)) * 100,
        2
    ) AS Occupancy_Percentage,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
        THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue
FROM Theater t
LEFT JOIN HAS h ON t.Theater_ID = h.Theater_ID
LEFT JOIN Booking b ON t.Theater_ID = b.Theater_ID 
    AND h.Movie_ID = b.Movie_ID
    AND h.Show_Date = b.Show_Date
    AND h.Show_Time = b.Show_Time
WHERE t.Is_Active = TRUE
GROUP BY t.Theater_ID;

-- ----------------------------------------------------------------------------
-- VIEW 3: vw_user_activity
-- Description: Comprehensive user activity and spending summary
-- Usage: SELECT * FROM vw_user_activity ORDER BY Total_Spent DESC;
-- ----------------------------------------------------------------------------
CREATE VIEW vw_user_activity AS
SELECT 
    u.User_ID,
    u.Name,
    u.Email,
    u.Loyalty_Points,
    fn_get_user_booking_count(u.User_ID) AS Total_Bookings,
    IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
        THEN b.Total_amount ELSE 0 END), 0) AS Total_Spent,
    COUNT(DISTINCT w.Movie_ID) AS Movies_Watched,
    AVG(w.Rating) AS Average_Rating_Given,
    MAX(b.Booking_Date) AS Last_Booking_Date,
    CASE
        WHEN fn_get_user_booking_count(u.User_ID) >= 20 THEN 'Platinum'
        WHEN fn_get_user_booking_count(u.User_ID) >= 10 THEN 'Gold'
        WHEN fn_get_user_booking_count(u.User_ID) >= 5 THEN 'Silver'
        ELSE 'Bronze'
    END AS Loyalty_Tier
FROM User u
LEFT JOIN Booking b ON u.User_ID = b.User_ID
LEFT JOIN WATCHES w ON u.User_ID = w.User_ID
WHERE u.Is_Active = TRUE
GROUP BY u.User_ID;
