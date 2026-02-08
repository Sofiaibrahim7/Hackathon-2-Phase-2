import { Todo, todosDb } from '../models/Todo';
import { v4 as uuidv4 } from 'uuid';

export const createTodo = (title: string, description: string | null, ownerId: string): Todo => {
  const newTodo: Todo = {
    id: uuidv4(),
    title: title.trim(),
    description: description || null,
    is_completed: false,
    owner_id: ownerId,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  };

  todosDb.push(newTodo);
  return newTodo;
};

export const getUserTodos = (ownerId: string, status?: 'completed' | 'pending'): Todo[] => {
  let userTodos = todosDb.filter(todo => todo.owner_id === ownerId);

  if (status) {
    if (status === 'completed') {
      userTodos = userTodos.filter(todo => todo.is_completed === true);
    } else if (status === 'pending') {
      userTodos = userTodos.filter(todo => todo.is_completed === false);
    }
  }

  return userTodos;
};

export const getTodoById = (id: string, ownerId: string): Todo | undefined => {
  return todosDb.find(todo => todo.id === id && todo.owner_id === ownerId);
};

export const updateTodo = (id: string, ownerId: string, updates: Partial<Todo>): Todo | null => {
  const todoIndex = todosDb.findIndex(todo => todo.id === id && todo.owner_id === ownerId);

  if (todoIndex === -1) {
    return null;
  }

  const updatedTodo = {
    ...todosDb[todoIndex],
    ...updates,
    updated_at: new Date().toISOString()
  };

  todosDb[todoIndex] = updatedTodo;

  return updatedTodo;
};

export const deleteTodo = (id: string, ownerId: string): boolean => {
  const todoIndex = todosDb.findIndex(todo => todo.id === id && todo.owner_id === ownerId);

  if (todoIndex === -1) {
    return false;
  }

  todosDb.splice(todoIndex, 1);
  return true;
};