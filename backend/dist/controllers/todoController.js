"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.deleteTodo = exports.updateTodo = exports.getTodoById = exports.getTodos = exports.createTodo = void 0;
const todoService_1 = require("../services/todoService");
const createTodo = async (req, res) => {
    try {
        const { title, description } = req.body;
        const userId = req.userId;
        if (!title || typeof title !== 'string' || title.trim().length === 0) {
            return res.status(422).json({ detail: 'Title is required and must be a non-empty string' });
        }
        if (title.length > 200) {
            return res.status(422).json({ detail: 'Title must not exceed 200 characters' });
        }
        const newTodo = (0, todoService_1.createTodo)(title, description || null, userId);
        res.status(201).json(newTodo);
    }
    catch (error) {
        console.error('Error creating todo:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.createTodo = createTodo;
const getTodos = async (req, res) => {
    try {
        const userId = req.userId;
        const { status } = req.query;
        const userTodos = (0, todoService_1.getUserTodos)(userId, status);
        res.status(200).json({ todos: userTodos });
    }
    catch (error) {
        console.error('Error getting todos:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.getTodos = getTodos;
const getTodoById = async (req, res) => {
    try {
        const { id } = req.params;
        const userId = req.userId;
        const todo = (0, todoService_1.getTodoById)(id, userId);
        if (!todo) {
            return res.status(404).json({ detail: 'Todo not found or unauthorized' });
        }
        res.status(200).json(todo);
    }
    catch (error) {
        console.error('Error getting todo by id:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.getTodoById = getTodoById;
const updateTodo = async (req, res) => {
    try {
        const { id } = req.params;
        const { title, description, is_completed } = req.body;
        const userId = req.userId;
        if (title !== undefined) {
            if (typeof title !== 'string' || title.trim().length === 0) {
                return res.status(422).json({ detail: 'Title must be a non-empty string' });
            }
            if (title.length > 200) {
                return res.status(422).json({ detail: 'Title must not exceed 200 characters' });
            }
        }
        const updatedTodo = (0, todoService_1.updateTodo)(id, userId, {
            ...(title !== undefined && { title: title.trim() }),
            ...(description !== undefined && { description }),
            ...(is_completed !== undefined && { is_completed })
        });
        if (!updatedTodo) {
            return res.status(404).json({ detail: 'Todo not found or unauthorized' });
        }
        res.status(200).json(updatedTodo);
    }
    catch (error) {
        console.error('Error updating todo:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.updateTodo = updateTodo;
const deleteTodo = async (req, res) => {
    try {
        const { id } = req.params;
        const userId = req.userId;
        const deleted = (0, todoService_1.deleteTodo)(id, userId);
        if (!deleted) {
            return res.status(404).json({ detail: 'Todo not found or unauthorized' });
        }
        res.status(200).json({ message: 'Todo deleted successfully' });
    }
    catch (error) {
        console.error('Error deleting todo:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.deleteTodo = deleteTodo;
//# sourceMappingURL=todoController.js.map