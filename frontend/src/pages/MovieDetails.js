import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';

const MovieDetails = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [movie, setMovie] = useState(null);
  const [shows, setShows] = useState([]);
  const [selectedDate, setSelectedDate] = useState('');
  const [loading, setLoading] = useState(true);
  const [imgError, setImgError] = useState(false);
  
  // Helper function to get correct image URL
  const getImageUrl = (imageUrl) => {
    if (!imageUrl) return null;
    // If it's already a full URL (starts with http), use it directly
    if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
      return imageUrl;
    }
    // If it's a local path, prepend the backend server URL
    return `http://127.0.0.1:5000${imageUrl}`;
  };

  useEffect(() => {
    fetchMovieDetails();
  }, [id]);

  useEffect(() => {
    if (selectedDate) {
      fetchShows();
    }
  }, [selectedDate]);

  const fetchMovieDetails = async () => {
    try {
      const response = await axios.get(`/api/movies/${id}`);
      setMovie(response.data.movie);
      
      // Set default date to today
      const today = new Date().toISOString().split('T')[0];
      setSelectedDate(today);
      
      setLoading(false);
    } catch (error) {
      console.error('Error fetching movie details:', error);
      setLoading(false);
    }
  };

  const fetchShows = async () => {
    try {
      const response = await axios.get(`/api/movies/${id}/shows?date=${selectedDate}`);
      setShows(response.data.shows);
    } catch (error) {
      console.error('Error fetching shows:', error);
    }
  };

  const handleBookShow = (show) => {
    navigate(`/user/book/${id}`, { state: { show, movie } });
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

  if (!movie) {
    return (
      <>
        <Navbar />
        <div className="container mt-5 text-center">
          <h3>Movie not found</h3>
        </div>
      </>
    );
  }

  return (
    <>
      <Navbar />
      <div className="container mt-4">
        <button className="btn btn-outline-primary mb-4" onClick={() => navigate('/user/dashboard')}>
          <i className="bi bi-arrow-left me-2"></i>
          Back to Dashboard
        </button>

        <div className="row">
          <div className="col-md-4">
            <div className="card">
              {movie.image_url && !imgError ? (
                <img 
                  src={getImageUrl(movie.image_url)} 
                  className="card-img-top" 
                  alt={movie.title}
                  style={{ width: '100%', height: '400px', objectFit: 'cover' }}
                  onError={() => setImgError(true)}
                />
              ) : (
                <div className="card-body bg-secondary d-flex align-items-center justify-content-center" style={{ height: '400px' }}>
                  <i className="bi bi-film" style={{ fontSize: '8rem', color: 'white' }}></i>
                </div>
              )}
            </div>
          </div>
          
          <div className="col-md-8">
            <h2>{movie.title}</h2>
            <div className="mb-3">
              {movie.rating && (
                <span className="badge bg-warning text-dark me-2">
                  <i className="bi bi-star-fill me-1"></i>
                  {movie.rating}/10
                </span>
              )}
              <span className="badge bg-primary me-2">
                <i className="bi bi-tag me-1"></i>
                {movie.genre}
              </span>
              <span className="badge bg-secondary">
                <i className="bi bi-clock me-1"></i>
                {movie.duration} min
              </span>
            </div>
            
            {movie.release_date && (
              <p>
                <strong>Release Date:</strong> {movie.release_date}
              </p>
            )}
            
            {movie.description && (
              <div className="mt-3">
                <h5>Description</h5>
                <p className="text-muted">{movie.description}</p>
              </div>
            )}
          </div>
        </div>

        <hr className="my-5" />

        <div className="row">
          <div className="col-12">
            <h4 className="mb-4">
              <i className="bi bi-calendar3 me-2"></i>
              Select Show Date
            </h4>
            <input
              type="date"
              className="form-control w-auto mb-4"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              min={new Date().toISOString().split('T')[0]}
            />
          </div>
        </div>

        <div className="row">
          <div className="col-12">
            <h5 className="mb-3">Available Shows</h5>
            {shows.length === 0 ? (
              <div className="alert alert-info">
                <i className="bi bi-info-circle me-2"></i>
                No shows available for the selected date
              </div>
            ) : (
              <div className="row">
                {shows.map((show, index) => (
                  <div key={index} className="col-md-6 col-lg-4 mb-3">
                    <div className="card show-card" onClick={() => show.available_seats > 0 && handleBookShow(show)}>
                      <div className="card-body">
                        <h6 className="card-title">
                          <i className="bi bi-building me-2"></i>
                          {show.theater?.name}
                        </h6>
                        <p className="card-text text-muted mb-2">
                          <i className="bi bi-geo-alt me-2"></i>
                          {show.theater?.location}
                        </p>
                        <p className="card-text mb-2">
                          <i className="bi bi-clock me-2"></i>
                          <strong>Time:</strong> {show.show_time}
                        </p>
                        <p className="card-text mb-2">
                          <i className="bi bi-cash me-2"></i>
                          <strong>Price:</strong> ₹{show.ticket_price}
                        </p>
                        <p className="card-text">
                          <i className="bi bi-people me-2"></i>
                          <strong>Available Seats:</strong>{' '}
                          <span className={show.available_seats > 10 ? 'text-success' : 'text-warning'}>
                            {show.available_seats}
                          </span>
                        </p>
                        {show.available_seats > 0 ? (
                          <button className="btn btn-primary w-100 mt-2">
                            <i className="bi bi-ticket-perforated me-2"></i>
                            Book Now
                          </button>
                        ) : (
                          <button className="btn btn-secondary w-100 mt-2" disabled>
                            <i className="bi bi-x-circle me-2"></i>
                            Sold Out
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
};

export default MovieDetails;
