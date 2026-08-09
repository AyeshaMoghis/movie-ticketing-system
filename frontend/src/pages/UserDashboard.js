import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';
import MovieCard from '../components/MovieCard';

const UserDashboard = () => {
  const [bookings, setBookings] = useState([]);
  const [movies, setMovies] = useState([]);
  const [activeTab, setActiveTab] = useState('movies');
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      // Fetch bookings and movies separately to handle errors independently
      const bookingsPromise = axios.get('/api/bookings/').catch(err => {
        console.error('Error fetching bookings:', err);
        return { data: { bookings: [] } };
      });
      
      const moviesPromise = axios.get('/api/movies/').catch(err => {
        console.error('Error fetching movies:', err);
        return { data: { movies: [] } };
      });
      
      const [bookingsRes, moviesRes] = await Promise.all([bookingsPromise, moviesPromise]);
      
      setBookings(bookingsRes.data.bookings || []);
      setMovies(moviesRes.data.movies || []);
    } catch (error) {
      console.error('Error fetching data:', error);
    }
    setLoading(false);
  };

  const handleMovieClick = (movieId) => {
    navigate(`/user/movie/${movieId}`);
  };

  const handleCancelBooking = async (bookingId) => {
    if (window.confirm('Are you sure you want to cancel this booking?')) {
      try {
        await axios.post(`/api/bookings/${bookingId}/cancel`);
        alert('Booking cancelled successfully');
        fetchData();
      } catch (error) {
        alert(error.response?.data?.error || 'Failed to cancel booking');
      }
    }
  };

  const handlePayment = async (bookingId) => {
    try {
      await axios.post(`/api/bookings/${bookingId}/payment`);
      alert('Payment successful!');
      fetchData();
    } catch (error) {
      alert('Payment failed');
    }
  };

  if (loading) {
    return (
      <>
        <Navbar />
        <div className="d-flex justify-content-center align-items-center" style={{ minHeight: '80vh' }}>
          <div className="spinner-border text-primary" role="status">
            <span className="visually-hidden">Loading...</span>
          </div>
        </div>
      </>
    );
  }

  return (
    <>
      <Navbar />
      <div className="container mt-4">
        <div className="row mb-4">
          <div className="col">
            <h2>
              <i className="bi bi-house-door me-2"></i>
              Dashboard
            </h2>
          </div>
        </div>

        <ul className="nav nav-tabs mb-4">
          <li className="nav-item">
            <button
              className={`nav-link ${activeTab === 'movies' ? 'active' : ''}`}
              onClick={() => setActiveTab('movies')}
            >
              <i className="bi bi-film me-2"></i>
              Available Movies
            </button>
          </li>
          <li className="nav-item">
            <button
              className={`nav-link ${activeTab === 'bookings' ? 'active' : ''}`}
              onClick={() => setActiveTab('bookings')}
            >
              <i className="bi bi-ticket-perforated me-2"></i>
              My Bookings
              {bookings.length > 0 && (
                <span className="badge bg-primary ms-2">{bookings.length}</span>
              )}
            </button>
          </li>
        </ul>

        {activeTab === 'movies' && (
          <div className="row">
            {movies.length === 0 ? (
              <div className="col-12 text-center py-5">
                <i className="bi bi-film" style={{ fontSize: '4rem', color: '#ccc' }}></i>
                <p className="text-muted mt-3">No movies available at the moment</p>
              </div>
            ) : (
              movies.map(movie => (
                <MovieCard key={movie.id} movie={movie} onClick={handleMovieClick} />
              ))
            )}
          </div>
        )}

        {activeTab === 'bookings' && (
          <div className="row">
            {bookings.length === 0 ? (
              <div className="col-12 text-center py-5">
                <i className="bi bi-ticket-perforated" style={{ fontSize: '4rem', color: '#ccc' }}></i>
                <p className="text-muted mt-3">You haven't made any bookings yet</p>
              </div>
            ) : (
              bookings.map(booking => (
                <div key={booking.id} className="col-12 mb-3">
                  <div className={`card booking-card ${booking.status.toLowerCase()}`}>
                    <div className="card-body">
                      <div className="row align-items-center">
                        <div className="col-md-6">
                          <h5 className="card-title mb-2">
                            <i className="bi bi-film me-2"></i>
                            {booking.movie?.title}
                          </h5>
                          <p className="card-text mb-1">
                            <i className="bi bi-building me-2"></i>
                            <strong>Theater:</strong> {booking.theater?.name}
                          </p>
                          <p className="card-text mb-1">
                            <i className="bi bi-geo-alt me-2"></i>
                            <strong>Location:</strong> {booking.theater?.location}
                          </p>
                          <p className="card-text mb-1">
                            <i className="bi bi-calendar3 me-2"></i>
                            <strong>Show Date:</strong> {booking.show_date} at {booking.show_time}
                          </p>
                        </div>
                        <div className="col-md-3">
                          <p className="mb-1">
                            <i className="bi bi-people me-2"></i>
                            <strong>Seats:</strong> {booking.seats}
                          </p>
                          <p className="mb-1">
                            <i className="bi bi-cash me-2"></i>
                            <strong>Amount:</strong> ₹{booking.total_amount}
                          </p>
                          <div className="mt-2">
                            <span className={`badge bg-${
                              booking.status === 'CONFIRMED' ? 'success' :
                              booking.status === 'CANCELLED' ? 'danger' : 'secondary'
                            } me-2`}>
                              {booking.status}
                            </span>
                            <span className={`badge bg-${
                              booking.payment_status === 'PAID' ? 'success' :
                              booking.payment_status === 'REFUNDED' ? 'warning' : 'secondary'
                            }`}>
                              {booking.payment_status}
                            </span>
                          </div>
                        </div>
                        <div className="col-md-3 text-end">
                          {booking.status === 'CONFIRMED' && booking.payment_status === 'PENDING' && (
                            <button
                              className="btn btn-success btn-sm mb-2 w-100"
                              onClick={() => handlePayment(booking.id)}
                            >
                              <i className="bi bi-credit-card me-2"></i>
                              Pay Now
                            </button>
                          )}
                          {booking.status === 'CONFIRMED' && (
                            <button
                              className="btn btn-danger btn-sm w-100"
                              onClick={() => handleCancelBooking(booking.id)}
                            >
                              <i className="bi bi-x-circle me-2"></i>
                              Cancel Booking
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </>
  );
};

export default UserDashboard;
