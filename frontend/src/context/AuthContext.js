import React, { createContext, useState, useContext, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [userType, setUserType] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in
    const token = localStorage.getItem('token');
    const storedUserType = localStorage.getItem('userType');
    
    if (token && storedUserType) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchCurrentUser(storedUserType);
    } else {
      setLoading(false);
    }
  }, []);

  const fetchCurrentUser = async (type) => {
    try {
      const response = await axios.get('/api/auth/me');
      setUser(response.data[type]);
      setUserType(response.data.type);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching current user:', error);
      logout();
      setLoading(false);
    }
  };

  const login = async (email, password, type) => {
    try {
      // For admin, send as 'username', for user send as 'email'
      const payload = type === 'admin' 
        ? { username: email, password }
        : { email, password };
      
      const response = await axios.post(`/api/auth/login/${type}`, payload);
      const { access_token, user: userData, admin: adminData } = response.data;
      
      localStorage.setItem('token', access_token);
      localStorage.setItem('userType', type);
      axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
      
      setUser(type === 'user' ? userData : adminData);
      setUserType(type);
      
      return { success: true };
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.error || 'Login failed' 
      };
    }
  };

  const register = async (name, email, password, phone, type) => {
    try {
      await axios.post(`/api/auth/register/${type}`, { 
        name, 
        email, 
        password, 
        ...(type === 'user' && phone ? { phone } : {})
      });
      return { success: true };
    } catch (error) {
      return { 
        success: false, 
        error: error.response?.data?.error || 'Registration failed' 
      };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userType');
    delete axios.defaults.headers.common['Authorization'];
    setUser(null);
    setUserType(null);
  };

  const value = {
    user,
    userType,
    loading,
    login,
    register,
    logout
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
