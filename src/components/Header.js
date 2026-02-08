import React from 'react';
import LogoutButton from '../components/LogoutButton';
import { useAuth } from '../context/AuthContext';

const Header = ({ user, onLogout }) => {
  const { user: currentUser } = useAuth();

  return (
    <header style={{
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      padding: '1rem',
      backgroundColor: '#f8f9fa',
      borderBottom: '1px solid #dee2e6'
    }}>
      <div>
        <h1>Todo Application</h1>
      </div>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '1rem'
      }}>
        {currentUser && (
          <span>Welcome, {currentUser.email || currentUser.username}!</span>
        )}
        <LogoutButton />
      </div>
    </header>
  );
};

export default Header;