import { Request, Response } from 'express';
import { createTodo as createTodoService, getUserTodos, getTodoById as getTodoByIdService, updateTodo as updateTodoService, deleteTodo as deleteTodoService } from '../services/todoService';

export const createTodo = async (req: Request, res: Response) => {
  try {
    const { title, description } = req.body;
    const userId = (req as any).userId; // User ID is attached by auth middleware

    // Validate required fields
    if (!title || typeof title !== 'string' || title.trim().length === 0) {
      return res.status(422).json({ detail: 'Title is required and must be a non-empty string' });
    }

    if (title.length > 200) {
      return res.status(422).json({ detail: 'Title must not exceed 200 characters' });
    }

    const newTodo = createTodoService(title, description || null, userId);

    res.status(201).json(newTodo);
  } catch (error) {
    console.error('Error creating todo:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};

export const getTodos = async (req: Request, res: Response) => {
  try {
    const userId = (req as any).userId; // User ID is attached by auth middleware
    const { status } = req.query as { status?: 'completed' | 'pending' };

    const userTodos = getUserTodos(userId, status);

    res.status(200).json({ todos: userTodos });
  } catch (error) {
    console.error('Error getting todos:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};

export const getTodoById = async (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const userId = (req as any).userId; // User ID is attached by auth middleware

    const todo = getTodoByIdService(id, userId);

    if (!todo) {
      return res.status(404).json({ detail: 'Todo not found or unauthorized' });
    }

    res.status(200).json(todo);
  } catch (error) {
    console.error('Error getting todo by id:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};

export const updateTodo = async (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const { title, description, is_completed } = req.body;
    const userId = (req as any).userId; // User ID is attached by auth middleware

    // Validate title if provided
    if (title !== undefined) {
      if (typeof title !== 'string' || title.trim().length === 0) {
        return res.status(422).json({ detail: 'Title must be a non-empty string' });
      }
      if (title.length > 200) {
        return res.status(422).json({ detail: 'Title must not exceed 200 characters' });
      }
    }

    const updatedTodo = updateTodoService(id, userId, {
      ...(title !== undefined && { title: title.trim() }),
      ...(description !== undefined && { description }),
      ...(is_completed !== undefined && { is_completed })
    });

    if (!updatedTodo) {
      return res.status(404).json({ detail: 'Todo not found or unauthorized' });
    }

    res.status(200).json(updatedTodo);
  } catch (error) {
    console.error('Error updating todo:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};

export const deleteTodo = async (req: Request, res: Response) => {
  try {
    const { id } = req.params;
    const userId = (req as any).userId; // User ID is attached by auth middleware

    const deleted = deleteTodoService(id, userId);

    if (!deleted) {
      return res.status(404).json({ detail: 'Todo not found or unauthorized' });
    }

    res.status(200).json({ message: 'Todo deleted successfully' });
  } catch (error) {
    console.error('Error deleting todo:', error);
    res.status(500).json({ detail: 'Internal server error' });
  }
};