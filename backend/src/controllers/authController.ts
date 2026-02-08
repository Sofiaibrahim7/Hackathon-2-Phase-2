import { Request, Response } from 'express';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import { findUserByUsername, validateUserPassword } from '../services/userService';

// JWT secret - in a real application, this should be in environment variables
const JWT_SECRET = process.env.JWT_SECRET || 'fallback_jwt_secret_for_testing';

export const login = async (req: Request, res: Response) => {
  try {
    const { username, password } = req.body;

    // Validate request body
    if (!username || !password) {
      return res.status(422).json({ detail: 'Username and password are required' });
    }

    // Find user by username
    const user = findUserByUsername(username);

    if (!user) {
      return res.status(401).json({ detail: 'Authentication failed' });
    }

    // Verify password
    const isValidPassword = await validateUserPassword(user, password);

    if (!isValidPassword) {
      return res.status(401).json({ detail: 'Authentication failed' });
    }

    // Generate JWT token
    const token = jwt.sign(
      { userId: user.id, username: user.username },
      JWT_SECRET,
      { expiresIn: '24h' } // Token expires in 24 hours
    );

    res.status(200).json({
      access_token: token,
      token_type: 'bearer'
    });
  } catch (error) {
    console.error('Error during login:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};

export const validateToken = async (req: Request, res: Response) => {
  try {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1]; // Bearer TOKEN

    if (!token) {
      return res.status(401).json({ detail: 'Access token required' });
    }

    // Verify the token
    try {
      const decoded: any = jwt.verify(token, JWT_SECRET);

      // Return user context
      res.status(200).json({
        user_id: decoded.userId,
        username: decoded.username
      });
    } catch (verifyError) {
      return res.status(401).json({ detail: 'Invalid or expired token' });
    }
  } catch (error) {
    console.error('Error during token validation:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};