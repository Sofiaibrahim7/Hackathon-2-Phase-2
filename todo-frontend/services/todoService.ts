// Mock data stored in memory
let todos = [
  { id: 1, title: 'Sample Todo', description: 'This is a sample todo item', completed: false },
  { id: 2, title: 'Another Task', description: 'This is another task to complete', completed: true },
];

let nextId = 3;

// Export functions to manipulate the mock data
export const getAllTodos = () => todos;

export const getTodoById = (id: number) => {
  return todos.find(todo => todo.id === id);
};

export const createTodo = (title: string, description: string, completed: boolean) => {
  const newTodo = {
    id: nextId++,
    title,
    description: description || '',
    completed: completed || false,
  };
  
  todos.push(newTodo);
  return newTodo;
};

export const updateTodo = (id: number, title: string, description: string, completed: boolean) => {
  const todoIndex = todos.findIndex(todo => todo.id === id);
  
  if (todoIndex === -1) {
    return null;
  }
  
  const updatedTodo = {
    ...todos[todoIndex],
    title,
    description,
    completed,
  };
  
  todos[todoIndex] = updatedTodo;
  return updatedTodo;
};

export const deleteTodo = (id: number) => {
  const todoIndex = todos.findIndex(todo => todo.id === id);
  
  if (todoIndex === -1) {
    return false;
  }
  
  todos.splice(todoIndex, 1);
  return true;
};