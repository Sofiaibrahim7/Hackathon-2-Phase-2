export interface User {
  id: string;
  username: string;
  email: string;
  password_hash: string;
  created_at: string;
  updated_at: string;
  is_active: boolean;
}

// Mock database for users
export const usersDb: User[] = [
  {
    id: 'user1',
    username: 'testuser',
    email: 'test@example.com',
    password_hash: '$2a$10$8K1p/a0SIqh1z2/rWDJPOuI8L.HvzUaEeqlVfwYqZ4S6Qx6LPTN0K', // 'password123' hashed
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    is_active: true
  },
  {
    id: 'user2',
    username: 'demo',
    email: 'demo@example.com',
    password_hash: '$2a$10$N9qo8uLOickgx2ZMRZoMye.IjdQcVolIJgiyj.DqTHUm0r3BV4XPm', // 'demo123' hashed
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    is_active: true
  }
];