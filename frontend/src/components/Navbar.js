import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
  const { user, userType, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="navbar navbar-expand-lg navbar-dark bg-primary">
      <div className="container-fluid">
        <Link className="navbar-brand" to={userType === 'user' ? '/user/dashboard' : '/admin/dashboard'}>
          <i className="bi bi-film me-2"></i>
          MovieBook
        </Link>
        
        <button className="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span className="navbar-toggler-icon"></span>
        </button>
        
        <div className="collapse navbar-collapse" id="navbarNav">
          <ul className="navbar-nav ms-auto align-items-center">
            <li className="nav-item">
              <span className="navbar-text text-white me-3">
                <i className="bi bi-person-circle me-2"></i>
                {user?.name}
              </span>
            </li>
            {userType === 'user' && user?.loyalty_points !== undefined && (
              <li className="nav-item">
                <span className="badge bg-warning text-dark me-3">
                  <i className="bi bi-star-fill me-1"></i>
                  {user.loyalty_points} Points
                </span>
              </li>
            )}
            <li className="nav-item">
              <button className="btn btn-outline-light btn-sm" onClick={handleLogout}>
                <i className="bi bi-box-arrow-right me-1"></i>
                Logout
              </button>
            </li>
          </ul>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
