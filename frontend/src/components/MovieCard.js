import React from 'react';

const MovieCard = ({ movie, onClick }) => {
  const [imgError, setImgError] = React.useState(false);
  
  // Construct full image URL - handle both local and external URLs
  const getImageUrl = (imageUrl) => {
    if (!imageUrl) return null;
    // If it's already a full URL (starts with http), use it directly
    if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
      return imageUrl;
    }
    // If it's a local path, prepend the backend server URL
    return `http://127.0.0.1:5000${imageUrl}`;
  };
  
  const imageUrl = getImageUrl(movie.image_url);
  
  return (
    <div className="col-md-4 col-lg-3 mb-4">
      <div className="card movie-card" onClick={() => onClick(movie.id)}>
        {imageUrl && !imgError ? (
          <img 
            src={imageUrl} 
            className="card-img-top" 
            alt={movie.title}
            style={{ height: '300px', objectFit: 'cover' }}
            onError={() => setImgError(true)}
          />
        ) : (
          <div className="card-img-top bg-secondary d-flex align-items-center justify-content-center" style={{ height: '300px' }}>
            <i className="bi bi-film" style={{ fontSize: '5rem', color: 'white' }}></i>
          </div>
        )}
        <div className="card-body">
          <h5 className="card-title">{movie.title}</h5>
          <p className="card-text text-muted mb-2">
            <i className="bi bi-tag me-2"></i>
            {movie.genre || 'Genre N/A'}
          </p>
          <div className="d-flex justify-content-between align-items-center">
            <small className="text-muted">
              <i className="bi bi-clock me-1"></i>
              {movie.duration} min
            </small>
            {movie.rating && (
              <span className="badge bg-warning text-dark">
                <i className="bi bi-star-fill me-1"></i>
                {movie.rating}
              </span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default MovieCard;
