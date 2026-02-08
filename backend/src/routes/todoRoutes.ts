import { Router } from 'express';
import { 
  createTodo, 
  getTodos, 
  getTodoById, 
  updateTodo, 
  deleteTodo 
} from '../controllers/todoController';
import { authenticateToken } from '../middleware/authMiddleware';

const router = Router();

// POST /todos - Create a new todo
router.post('/', authenticateToken, createTodo);

// GET /todos - Retrieve all todos for the authenticated user
router.get('/', authenticateToken, getTodos);

// GET /todos/:id - Retrieve a specific todo by ID
router.get('/:id', authenticateToken, getTodoById);

// PUT /todos/:id - Update an existing todo
router.put('/:id', authenticateToken, updateTodo);

// DELETE /todos/:id - Delete a specific todo
router.delete('/:id', authenticateToken, deleteTodo);

export default router;