"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.deleteTodo = exports.updateTodo = exports.getTodoById = exports.getUserTodos = exports.createTodo = void 0;
const Todo_1 = require("../models/Todo");
const uuid_1 = require("uuid");
const createTodo = (title, description, ownerId) => {
    const newTodo = {
        id: (0, uuid_1.v4)(),
        title: title.trim(),
        description: description || null,
        is_completed: false,
        owner_id: ownerId,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
    };
    Todo_1.todosDb.push(newTodo);
    return newTodo;
};
exports.createTodo = createTodo;
const getUserTodos = (ownerId, status) => {
    let userTodos = Todo_1.todosDb.filter(todo => todo.owner_id === ownerId);
    if (status) {
        if (status === 'completed') {
            userTodos = userTodos.filter(todo => todo.is_completed === true);
        }
        else if (status === 'pending') {
            userTodos = userTodos.filter(todo => todo.is_completed === false);
        }
    }
    return userTodos;
};
exports.getUserTodos = getUserTodos;
const getTodoById = (id, ownerId) => {
    return Todo_1.todosDb.find(todo => todo.id === id && todo.owner_id === ownerId);
};
exports.getTodoById = getTodoById;
const updateTodo = (id, ownerId, updates) => {
    const todoIndex = Todo_1.todosDb.findIndex(todo => todo.id === id && todo.owner_id === ownerId);
    if (todoIndex === -1) {
        return null;
    }
    const updatedTodo = {
        ...Todo_1.todosDb[todoIndex],
        ...updates,
        updated_at: new Date().toISOString()
    };
    Todo_1.todosDb[todoIndex] = updatedTodo;
    return updatedTodo;
};
exports.updateTodo = updateTodo;
const deleteTodo = (id, ownerId) => {
    const todoIndex = Todo_1.todosDb.findIndex(todo => todo.id === id && todo.owner_id === ownerId);
    if (todoIndex === -1) {
        return false;
    }
    Todo_1.todosDb.splice(todoIndex, 1);
    return true;
};
exports.deleteTodo = deleteTodo;
//# sourceMappingURL=todoService.js.map