import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';

const BookingPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { show, movie } = location.state || {};
  
  const [seats, setSeats] = useState(1);
  const [loading, setLoading] = useState(false);

  if (!show || !movie) {
    return (
      <>
        <Navbar />
        <div className="container mt-5 text-center">
          <h3>Invalid booking request</h3>
          <button className="btn btn-primary mt-3" onClick={() => navigate('/user/dashboard')}>
            Go to Dashboard
          </button>
        </div>
      </>
    );
  }

  const ticketPrice = parseFloat(show.ticket_price);
  const baseAmount = seats * ticketPrice;

  const handleBooking = async () => {
    setLoading(true);
    try {
      const response = await axios.post('/api/bookings/create', {
        theater_id: show.theater_id,
        movie_id: show.movie_id,
        show_date: show.show_date,
        show_time: show.show_time,
        seats: seats,
        base_amount: baseAmount
      });

      alert(`Booking successful! ${response.data.discount_applied > 0 ? `You saved ₹${(baseAmount - response.data.final_amount).toFixed(2)} with loyalty discount!` : ''}`);
      navigate('/user/dashboard');
    } catch (error) {
      alert(error.response?.data?.error || 'Booking failed');
    }
    setLoading(false);
  };

  return (
    <>
      <Navbar />
      <div className="container mt-4">
        <button className="btn btn-outline-primary mb-4" onClick={() => navigate(-1)}>
          <i className="bi bi-arrow-left me-2"></i>
          Back
        </button>

        <div className="row justify-content-center">
          <div className="col-md-8 col-lg-6">
            <div className="card shadow-lg">
              <div className="card-header bg-primary text-white">
                <h4 className="mb-0">
                  <i className="bi bi-ticket-perforated me-2"></i>
                  Confirm Booking
                </h4>
              </div>
              <div className="card-body">
                <h5 className="mb-4">{movie.title}</h5>
                
                <div className="mb-3">
                  <p className="mb-2">
                    <i className="bi bi-building me-2"></i>
                    <strong>Theater:</strong> {show.theater?.name}
                  </p>
                  <p className="mb-2">
                    <i className="bi bi-geo-alt me-2"></i>
                    <strong>Location:</strong> {show.theater?.location}
                  </p>
                  <p className="mb-2">
                    <i className="bi bi-calendar3 me-2"></i>
                    <strong>Date:</strong> {show.show_date}
                  </p>
                  <p className="mb-2">
                    <i className="bi bi-clock me-2"></i>
                    <strong>Time:</strong> {show.show_time}
                  </p>
                  <p className="mb-2">
                    <i className="bi bi-cash me-2"></i>
                    <strong>Price per ticket:</strong> ₹{ticketPrice}
                  </p>
                </div>

                <hr />

                <div className="mb-4">
                  <label htmlFor="seats" className="form-label">
                    <i className="bi bi-people me-2"></i>
                    <strong>Number of Seats</strong>
                  </label>
                  <input
                    type="number"
                    className="form-control"
                    id="seats"
                    min="1"
                    max={show.available_seats}
                    value={seats}
                    onChange={(e) => setSeats(parseInt(e.target.value) || 1)}
                  />
                  <small className="text-muted">
                    Maximum available: {show.available_seats} seats
                  </small>
                </div>

                <div className="alert alert-info">
                  <h5 className="mb-3">Booking Summary</h5>
                  <div className="d-flex justify-content-between mb-2">
                    <span>Seats:</span>
                    <strong>{seats}</strong>
                  </div>
                  <div className="d-flex justify-content-between mb-2">
                    <span>Price per ticket:</span>
                    <strong>₹{ticketPrice}</strong>
                  </div>
                  <hr />
                  <div className="d-flex justify-content-between">
                    <span><strong>Total Amount:</strong></span>
                    <strong className="text-primary">₹{baseAmount.toFixed(2)}</strong>
                  </div>
                  <small className="text-muted mt-2 d-block">
                    <i className="bi bi-info-circle me-1"></i>
                    Loyalty discount will be applied if eligible
                  </small>
                </div>

                <button
                  className="btn btn-primary w-100 btn-lg"
                  onClick={handleBooking}
                  disabled={loading || seats < 1 || seats > show.available_seats}
                >
                  {loading ? (
                    <>
                      <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                      Processing...
                    </>
                  ) : (
                    <>
                      <i className="bi bi-check-circle me-2"></i>
                      Confirm Booking
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default BookingPage;
