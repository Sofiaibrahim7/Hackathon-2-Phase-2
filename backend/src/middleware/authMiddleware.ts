import { Request, Response, NextFunction } from 'express';
import jwt from 'jsonwebtoken';

// JWT secret - in a real application, this should be in environment variables
const JWT_SECRET = process.env.JWT_SECRET || 'fallback_jwt_secret_for_testing';

export const authenticateToken = (req: Request, res: Response, next: NextFunction) => {
  const authHeader = req.headers['authorization'];
  const token = authHeader && authHeader.split(' ')[1]; // Bearer TOKEN

  if (!token) {
    return res.status(401).json({ detail: 'Access token required' });
  }

  try {
    // Verify the JWT token
    const decoded: any = jwt.verify(token, JWT_SECRET);

    // Attach user info to the request object
    (req as any).userId = decoded.userId;
    (req as any).username = decoded.username;

    next();
  } catch (error) {
    console.error('Token verification error:', error);
    return res.status(403).json({ detail: 'Invalid or expired token' });
  }
};