// components/TodoList.js
'use client';

import { useState, useEffect } from 'react';

const TodoList = ({ todos, onUpdateTodo, onDeleteTodo }) => {
  const [filter, setFilter] = useState('all'); // 'all', 'completed', 'pending'
  const [loading, setLoading] = useState(false);

  const filteredTodos = todos.filter(todo => {
    if (filter === 'completed') return todo.is_completed;
    if (filter === 'pending') return !todo.is_completed;
    return true;
  });

  const handleToggleComplete = async (todo) => {
    setLoading(true);
    try {
      await onUpdateTodo(todo.id, {
        ...todo,
        is_completed: !todo.is_completed
      });
    } catch (err) {
      console.error('Error updating todo:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    setLoading(true);
    try {
      await onDeleteTodo(id);
    } catch (err) {
      console.error('Error deleting todo:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-md p-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 space-y-4 sm:space-y-0">
        <h2 className="text-xl font-semibold text-gray-800">Your Todos</h2>
        
        <div className="flex space-x-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg transition ${
              filter === 'all'
                ? 'bg-blue-500 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            All
          </button>
          <button
            onClick={() => setFilter('pending')}
            className={`px-4 py-2 rounded-lg transition ${
              filter === 'pending'
                ? 'bg-blue-500 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Pending
          </button>
          <button
            onClick={() => setFilter('completed')}
            className={`px-4 py-2 rounded-lg transition ${
              filter === 'completed'
                ? 'bg-blue-500 text-white'
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Completed
          </button>
        </div>
      </div>

      {loading && (
        <div className="text-center py-4">
          <div className="inline-block animate-spin rounded-full h-6 w-6 border-t-2 border-b-2 border-blue-500"></div>
        </div>
      )}

      {!loading && filteredTodos.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <p>No todos found</p>
        </div>
      ) : (
        <ul className="space-y-4">
          {filteredTodos.map(todo => (
            <li 
              key={todo.id}
              className={`todo-item border p-4 rounded-xl flex flex-col sm:flex-row justify-between items-start sm:items-center bg-white shadow-sm ${
                todo.is_completed ? 'completed' : ''
              }`}
            >
              <div className="flex items-start mb-3 sm:mb-0">
                <input
                  type="checkbox"
                  checked={todo.is_completed}
                  onChange={() => handleToggleComplete(todo)}
                  className="toggle-btn mt-1 h-5 w-5 text-blue-500 rounded focus:ring-blue-500 border-gray-300 cursor-pointer"
                />
                <div className="ml-3">
                  <h3 className={`font-medium ${
                    todo.is_completed 
                      ? 'line-through text-gray-500' 
                      : 'text-gray-800'
                  }`}>
                    {todo.title}
                  </h3>
                  {todo.description && (
                    <p className={`text-sm mt-1 ${
                      todo.is_completed 
                        ? 'line-through text-gray-400' 
                        : 'text-gray-600'
                    }`}>
                      {todo.description}
                    </p>
                  )}
                  <div className="text-xs text-gray-400 mt-1">
                    {new Date(todo.created_at).toLocaleDateString()}
                  </div>
                </div>
              </div>
              
              <div className="flex space-x-2">
                <button
                  onClick={() => handleDelete(todo.id)}
                  className="delete-btn text-red-500 hover:text-red-700 px-3 py-1 rounded-lg transition"
                >
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default TodoList;