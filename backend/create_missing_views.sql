-- Create the missing views compatible with current schema

USE movie_booking_db;

-- Drop if exists
DROP VIEW IF EXISTS vw_theater_occupancy;
DROP VIEW IF EXISTS vw_user_activity;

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

SELECT 'Missing views created successfully!' AS Status;
