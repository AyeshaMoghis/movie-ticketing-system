import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Navbar from '../components/Navbar';

const AdminDashboard = () => {
  const [activeTab, setActiveTab] = useState('movies');
  const [theaters, setTheaters] = useState([]);
  const [movies, setMovies] = useState([]);
  const [selectedTheater, setSelectedTheater] = useState('');
  const [loading, setLoading] = useState(true);
  
  // Image preview states
  const [imagePreview, setImagePreview] = useState(null);
  const [editImagePreview, setEditImagePreview] = useState(null);
  
  // Helper function to handle image URLs (external vs local)
  const getImageUrl = (imageUrl) => {
    if (!imageUrl) return null;
    // Check if URL is already a full URL (external image)
    if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
      return imageUrl;
    }
    // For local paths, prepend the backend URL
    return `http://127.0.0.1:5000${imageUrl}`;
  };
  
  // Edit movie state
  const [editingMovie, setEditingMovie] = useState(null);
  const [editMovieForm, setEditMovieForm] = useState({
    title: '',
    genre: '',
    duration: '',
    release_date: '',
    rating: '',
    description: '',
    image_data: null
  });
  
  // Movie form state
  const [movieForm, setMovieForm] = useState({
    title: '',
    genre: '',
    duration: '',
    release_date: '',
    rating: '',
    description: '',
    image_data: null
  });
  
  // Show form state
  const [showForm, setShowForm] = useState({
    theater_id: '',
    movie_id: '',
    show_date: '',
    show_time: '',
    ticket_price: ''
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      // Fetch theaters and movies separately to handle errors independently
      const theatersPromise = axios.get('/api/admin/theaters').catch(err => {
        console.error('Error fetching theaters:', err.response?.data || err.message);
        return { data: { theaters: [] } };
      });
      
      const moviesPromise = axios.get('/api/movies/').catch(err => {
        console.error('Error fetching movies:', err.response?.data || err.message);
        return { data: { movies: [] } };
      });
      
      const [theatersRes, moviesRes] = await Promise.all([theatersPromise, moviesPromise]);
      
      setTheaters(theatersRes.data.theaters || []);
      setMovies(moviesRes.data.movies || []);
      
      if (theatersRes.data.theaters && theatersRes.data.theaters.length > 0) {
        setSelectedTheater(theatersRes.data.theaters[0].id);
        setShowForm(prev => ({ ...prev, theater_id: theatersRes.data.theaters[0].id }));
      }
    } catch (error) {
      console.error('Error fetching data:', error);
    }
    setLoading(false);
  };

  const handleMovieSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/admin/movies', movieForm);
      alert('Movie added successfully!');
      setMovieForm({
        title: '',
        genre: '',
        duration: '',
        release_date: '',
        rating: '',
        description: '',
        image_data: null
      });
      setImagePreview(null);
      fetchData();
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to add movie');
    }
  };

  const handleMovieDelete = async (movieId) => {
    if (window.confirm('Are you sure you want to delete this movie?')) {
      try {
        await axios.delete(`/api/admin/movies/${movieId}`);
        alert('Movie deleted successfully!');
        fetchData();
      } catch (error) {
        alert('Failed to delete movie');
      }
    }
  };

  const handleEditMovie = (movie) => {
    setEditingMovie(movie);
    setEditMovieForm({
      title: movie.title || '',
      genre: movie.genre || '',
      duration: movie.duration || '',
      release_date: movie.release_date || '',
      rating: movie.rating || '',
      description: movie.description || '',
      image_data: null
    });
    // Set preview to existing image if available
    setEditImagePreview(getImageUrl(movie.image_url));
  };

  const handleMovieUpdate = async (e) => {
    e.preventDefault();
    try {
      await axios.put(`/api/admin/movies/${editingMovie.id}`, editMovieForm);
      alert('Movie updated successfully!');
      
      // Close the modal programmatically
      try {
        const modalElement = document.getElementById('editMovieModal');
        if (modalElement) {
          const modal = window.bootstrap.Modal.getInstance(modalElement) || new window.bootstrap.Modal(modalElement);
          modal.hide();
        }
      } catch (modalError) {
        console.error('Error closing modal:', modalError);
        // Fallback: use data attribute to close
        const closeButton = document.querySelector('#editMovieModal .btn-close');
        if (closeButton) closeButton.click();
      }
      
      setEditingMovie(null);
      setEditImagePreview(null);
      fetchData();
    } catch (error) {
      console.error('Update error:', error);
      alert(error.response?.data?.error || 'Failed to update movie');
    }
  };

  // Handle image file selection for add movie form
  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      // Validate file type
      if (!file.type.startsWith('image/')) {
        alert('Please select an image file');
        return;
      }
      
      // Validate file size (max 5MB)
      if (file.size > 5 * 1024 * 1024) {
        alert('Image size should be less than 5MB');
        return;
      }

      const reader = new FileReader();
      reader.onloadend = () => {
        setMovieForm({ ...movieForm, image_data: reader.result });
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  // Handle image file selection for edit movie form
  const handleEditImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      // Validate file type
      if (!file.type.startsWith('image/')) {
        alert('Please select an image file');
        return;
      }
      
      // Validate file size (max 5MB)
      if (file.size > 5 * 1024 * 1024) {
        alert('Image size should be less than 5MB');
        return;
      }

      const reader = new FileReader();
      reader.onloadend = () => {
        setEditMovieForm({ ...editMovieForm, image_data: reader.result });
        setEditImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleShowSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/admin/shows', showForm);
      alert('Show added successfully!');
      setShowForm({
        theater_id: selectedTheater,
        movie_id: '',
        show_date: '',
        show_time: '',
        ticket_price: ''
      });
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to add show');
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
              <i className="bi bi-shield-check me-2"></i>
              Admin Dashboard
            </h2>
          </div>
        </div>

        {theaters.length === 0 && (
          <div className="alert alert-warning">
            <i className="bi bi-exclamation-triangle me-2"></i>
            You don't have any theaters assigned. Please contact the system administrator.
          </div>
        )}

        <ul className="nav nav-tabs mb-4">
          <li className="nav-item">
            <button
              className={`nav-link ${activeTab === 'movies' ? 'active' : ''}`}
              onClick={() => setActiveTab('movies')}
            >
              <i className="bi bi-film me-2"></i>
              Manage Movies
            </button>
          </li>
          <li className="nav-item">
            <button
              className={`nav-link ${activeTab === 'shows' ? 'active' : ''}`}
              onClick={() => setActiveTab('shows')}
            >
              <i className="bi bi-calendar3 me-2"></i>
              Manage Shows
            </button>
          </li>
          <li className="nav-item">
            <button
              className={`nav-link ${activeTab === 'theaters' ? 'active' : ''}`}
              onClick={() => setActiveTab('theaters')}
            >
              <i className="bi bi-building me-2"></i>
              My Theaters
            </button>
          </li>
        </ul>

        {activeTab === 'movies' && (
          <>
            <div className="row mb-5">
              <div className="col-md-6">
                <div className="card">
                  <div className="card-header bg-primary text-white">
                    <h5 className="mb-0">
                      <i className="bi bi-plus-circle me-2"></i>
                      Add New Movie
                    </h5>
                  </div>
                  <div className="card-body">
                    <form onSubmit={handleMovieSubmit}>
                      <div className="mb-3">
                        <label className="form-label">Title *</label>
                        <input
                          type="text"
                          className="form-control"
                          value={movieForm.title}
                          onChange={(e) => setMovieForm({...movieForm, title: e.target.value})}
                          required
                        />
                      </div>
                      <div className="mb-3">
                        <label className="form-label">Genre</label>
                        <input
                          type="text"
                          className="form-control"
                          value={movieForm.genre}
                          onChange={(e) => setMovieForm({...movieForm, genre: e.target.value})}
                          placeholder="Action, Drama, Comedy, etc."
                        />
                      </div>
                      <div className="mb-3">
                        <label className="form-label">Duration (minutes)</label>
                        <input
                          type="number"
                          className="form-control"
                          value={movieForm.duration}
                          onChange={(e) => setMovieForm({...movieForm, duration: e.target.value})}
                        />
                      </div>
                      <div className="mb-3">
                        <label className="form-label">Release Date</label>
                        <input
                          type="date"
                          className="form-control"
                          value={movieForm.release_date}
                          onChange={(e) => setMovieForm({...movieForm, release_date: e.target.value})}
                        />
                      </div>
                      <div className="mb-3">
                        <label className="form-label">Rating (0-10)</label>
                        <input
                          type="number"
                          step="0.1"
                          min="0"
                          max="10"
                          className="form-control"
                          value={movieForm.rating}
                          onChange={(e) => setMovieForm({...movieForm, rating: e.target.value})}
                        />
                      </div>
                      <div className="mb-3">
                        <label className="form-label">Description</label>
                        <textarea
                          className="form-control"
                          rows="3"
                          value={movieForm.description}
                          onChange={(e) => setMovieForm({...movieForm, description: e.target.value})}
                        ></textarea>
                      </div>
                      <div className="mb-3">
                        <label className="form-label">
                          <i className="bi bi-image me-2"></i>
                          Movie Poster/Thumbnail
                        </label>
                        <input
                          type="file"
                          className="form-control"
                          accept="image/*"
                          onChange={handleImageChange}
                        />
                        <small className="text-muted">
                          Select an image file (JPG, PNG, etc.). Max size: 5MB
                        </small>
                        {imagePreview && (
                          <div className="mt-2">
                            <img 
                              src={imagePreview} 
                              alt="Preview" 
                              style={{maxWidth: '200px', maxHeight: '300px', objectFit: 'cover'}}
                              className="img-thumbnail"
                            />
                          </div>
                        )}
                      </div>
                      <button type="submit" className="btn btn-primary w-100">
                        <i className="bi bi-plus-circle me-2"></i>
                        Add Movie
                      </button>
                    </form>
                  </div>
                </div>
              </div>
              
              <div className="col-md-6">
                <div className="card">
                  <div className="card-header bg-secondary text-white">
                    <h5 className="mb-0">
                      <i className="bi bi-list-ul me-2"></i>
                      All Movies
                    </h5>
                  </div>
                  <div className="card-body" style={{ maxHeight: '600px', overflowY: 'auto' }}>
                    {movies.length === 0 ? (
                      <p className="text-muted">No movies available</p>
                    ) : (
                      <div className="list-group">
                        {movies.map(movie => (
                          <div key={movie.id} className="list-group-item">
                            <div className="d-flex justify-content-between align-items-start">
                              <div className="d-flex align-items-start flex-grow-1">
                                {movie.image_url && (
                                  <img 
                                    src={getImageUrl(movie.image_url)} 
                                    alt={movie.title}
                                    style={{width: '60px', height: '90px', objectFit: 'cover'}}
                                    className="me-3 rounded"
                                    onError={(e) => {
                                      e.target.style.display = 'none';
                                    }}
                                  />
                                )}
                                <div>
                                  <h6 className="mb-1">{movie.title}</h6>
                                  <small className="text-muted">
                                    {movie.genre} • {movie.duration} min
                                    {movie.rating && ` • ${movie.rating}/10`}
                                  </small>
                                </div>
                              </div>
                              <div className="btn-group">
                                <button
                                  className="btn btn-sm btn-outline-primary"
                                  onClick={() => handleEditMovie(movie)}
                                  data-bs-toggle="modal"
                                  data-bs-target="#editMovieModal"
                                >
                                  <i className="bi bi-pencil"></i>
                                </button>
                                <button
                                  className="btn btn-sm btn-danger"
                                  onClick={() => handleMovieDelete(movie.id)}
                                >
                                  <i className="bi bi-trash"></i>
                                </button>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </>
        )}

        {activeTab === 'shows' && (
          <div className="row">
            <div className="col-md-8 mx-auto">
              <div className="card">
                <div className="card-header bg-primary text-white">
                  <h5 className="mb-0">
                    <i className="bi bi-plus-circle me-2"></i>
                    Add Show to Theater
                  </h5>
                </div>
                <div className="card-body">
                  {theaters.length === 0 ? (
                    <div className="alert alert-warning">
                      <i className="bi bi-exclamation-triangle me-2"></i>
                      No theaters available. You need a theater to add shows.
                    </div>
                  ) : (
                    <form onSubmit={handleShowSubmit}>
                      <div className="mb-3">
                        <label className="form-label">Select Theater *</label>
                        <select
                          className="form-select"
                          value={showForm.theater_id}
                          onChange={(e) => setShowForm({...showForm, theater_id: e.target.value})}
                          required
                        >
                          <option value="">Choose...</option>
                          {theaters.map(theater => (
                            <option key={theater.id} value={theater.id}>
                              {theater.name} - {theater.location}
                            </option>
                          ))}
                        </select>
                      </div>
                      
                      <div className="mb-3">
                        <label className="form-label">Select Movie *</label>
                        <select
                          className="form-select"
                          value={showForm.movie_id}
                          onChange={(e) => setShowForm({...showForm, movie_id: e.target.value})}
                          required
                        >
                          <option value="">Choose...</option>
                          {movies.map(movie => (
                            <option key={movie.id} value={movie.id}>
                              {movie.title}
                            </option>
                          ))}
                        </select>
                      </div>
                      
                      <div className="mb-3">
                        <label className="form-label">Show Date *</label>
                        <input
                          type="date"
                          className="form-control"
                          value={showForm.show_date}
                          onChange={(e) => setShowForm({...showForm, show_date: e.target.value})}
                          min={new Date().toISOString().split('T')[0]}
                          required
                        />
                      </div>
                      
                      <div className="mb-3">
                        <label className="form-label">Show Time *</label>
                        <input
                          type="time"
                          className="form-control"
                          value={showForm.show_time}
                          onChange={(e) => setShowForm({...showForm, show_time: e.target.value})}
                          required
                        />
                      </div>
                      
                      <div className="mb-3">
                        <label className="form-label">Ticket Price (₹) *</label>
                        <input
                          type="number"
                          step="0.01"
                          min="0"
                          className="form-control"
                          value={showForm.ticket_price}
                          onChange={(e) => setShowForm({...showForm, ticket_price: e.target.value})}
                          required
                        />
                      </div>
                      
                      <button type="submit" className="btn btn-primary w-100">
                        <i className="bi bi-plus-circle me-2"></i>
                        Add Show
                      </button>
                    </form>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'theaters' && (
          <div className="row">
            {theaters.length === 0 ? (
              <div className="col-12 text-center py-5">
                <i className="bi bi-building" style={{ fontSize: '4rem', color: '#ccc' }}></i>
                <p className="text-muted mt-3">No theaters assigned to you</p>
              </div>
            ) : (
              theaters.map(theater => (
                <div key={theater.id} className="col-md-6 mb-4">
                  <div className="card stat-card">
                    <div className="card-body">
                      <h5 className="card-title">
                        <i className="bi bi-building me-2"></i>
                        {theater.name}
                      </h5>
                      <p className="card-text">
                        <i className="bi bi-geo-alt me-2"></i>
                        {theater.location}
                      </p>
                      <p className="card-text">
                        <i className="bi bi-people me-2"></i>
                        <strong>Capacity:</strong> {theater.capacity} seats
                      </p>
                      <div className="mt-3">
                        <span className={`badge ${theater.is_active ? 'bg-success' : 'bg-secondary'}`}>
                          {theater.is_active ? 'Active' : 'Inactive'}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>

      {/* Edit Movie Modal */}
      <div className="modal fade" id="editMovieModal" tabIndex="-1">
        <div className="modal-dialog modal-lg">
          <div className="modal-content">
            <div className="modal-header">
              <h5 className="modal-title">
                <i className="bi bi-pencil-square me-2"></i>
                Edit Movie
              </h5>
              <button type="button" className="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <form onSubmit={handleMovieUpdate}>
              <div className="modal-body">
                <div className="row">
                  <div className="col-md-6 mb-3">
                    <label className="form-label">Title *</label>
                    <input
                      type="text"
                      className="form-control"
                      required
                      value={editMovieForm.title}
                      onChange={(e) => setEditMovieForm({...editMovieForm, title: e.target.value})}
                    />
                  </div>
                  <div className="col-md-6 mb-3">
                    <label className="form-label">Genre</label>
                    <input
                      type="text"
                      className="form-control"
                      value={editMovieForm.genre}
                      onChange={(e) => setEditMovieForm({...editMovieForm, genre: e.target.value})}
                    />
                  </div>
                </div>
                <div className="row">
                  <div className="col-md-4 mb-3">
                    <label className="form-label">Duration (min)</label>
                    <input
                      type="number"
                      className="form-control"
                      value={editMovieForm.duration}
                      onChange={(e) => setEditMovieForm({...editMovieForm, duration: e.target.value})}
                    />
                  </div>
                  <div className="col-md-4 mb-3">
                    <label className="form-label">Release Date</label>
                    <input
                      type="date"
                      className="form-control"
                      value={editMovieForm.release_date}
                      onChange={(e) => setEditMovieForm({...editMovieForm, release_date: e.target.value})}
                    />
                  </div>
                  <div className="col-md-4 mb-3">
                    <label className="form-label">Rating (0-10)</label>
                    <input
                      type="number"
                      step="0.1"
                      min="0"
                      max="10"
                      className="form-control"
                      value={editMovieForm.rating}
                      onChange={(e) => setEditMovieForm({...editMovieForm, rating: e.target.value})}
                    />
                  </div>
                </div>
                <div className="mb-3">
                  <label className="form-label">Description</label>
                  <textarea
                    className="form-control"
                    rows="3"
                    value={editMovieForm.description}
                    onChange={(e) => setEditMovieForm({...editMovieForm, description: e.target.value})}
                  ></textarea>
                </div>
                <div className="mb-3">
                  <label className="form-label">
                    <i className="bi bi-image me-2"></i>
                    Movie Poster/Thumbnail
                  </label>
                  <input
                    type="file"
                    className="form-control"
                    accept="image/*"
                    onChange={handleEditImageChange}
                  />
                  <small className="text-muted">
                    Select a new image to replace the existing one. Max size: 5MB
                  </small>
                  {editImagePreview && (
                    <div className="mt-3 text-center">
                      <img 
                        src={editImagePreview} 
                        alt="Preview" 
                        style={{maxWidth: '200px', maxHeight: '300px', objectFit: 'cover'}}
                        className="img-thumbnail"
                      />
                    </div>
                  )}
                </div>
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" data-bs-dismiss="modal">
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" data-bs-dismiss="modal">
                  <i className="bi bi-check-circle me-2"></i>
                  Update Movie
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </>
  );
};

export default AdminDashboard;
