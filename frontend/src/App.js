import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Login from './pages/Login';
import Register from './pages/Register';
import UserDashboard from './pages/UserDashboard';
import AdminDashboard from './pages/AdminDashboard';
import MovieDetails from './pages/MovieDetails';
import BookingPage from './pages/BookingPage';
import PrivateRoute from './components/PrivateRoute';

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/" element={<Navigate to="/login" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          <Route path="/user" element={<PrivateRoute userType="user" />}>
            <Route path="dashboard" element={<UserDashboard />} />
            <Route path="movie/:id" element={<MovieDetails />} />
            <Route path="book/:movieId" element={<BookingPage />} />
          </Route>
          
          <Route path="/admin" element={<PrivateRoute userType="admin" />}>
            <Route path="dashboard" element={<AdminDashboard />} />
          </Route>
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
