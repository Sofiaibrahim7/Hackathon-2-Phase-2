import { Router } from 'express';
import { login, validateToken } from '../controllers/authController';

const router = Router();

// POST /auth/login - Authenticate user and return JWT token
router.post('/login', login);

// GET /auth/validate - Validate JWT token and return user context
router.get('/validate', validateToken);

export default router;