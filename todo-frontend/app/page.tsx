'use client';

import { useState, useEffect } from 'react';
import TodoForm from '@/components/TodoForm';
import TodoList from '@/components/TodoList';

interface Todo {
  id: number;
  title: string;
  description: string;
  completed: boolean;
}

export default function Home() {
  const [todos, setTodos] = useState<Todo[]>([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  // Backend API base URL
  const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

  // Fetch todos from API
  const fetchTodos = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${BACKEND_URL}/todos`);
      if (response.ok) {
        const data = await response.json();
        setTodos(data);
      } else {
        showMessage('error', 'Failed to fetch todos');
      }
    } catch (error) {
      showMessage('error', 'An error occurred while fetching todos');
    } finally {
      setLoading(false);
    }
  };

  // Load todos on component mount
  useEffect(() => {
    fetchTodos();
  }, []);

  // Show temporary message
  const showMessage = (type: 'success' | 'error', text: string) => {
    setMessage({ type, text });
    setTimeout(() => setMessage(null), 3000); // Hide message after 3 seconds
  };

  // Add new todo
  const handleAddTodo = async (title: string, description: string) => {
    try {
      const response = await fetch(`${BACKEND_URL}/todos`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title,
          description,
          completed: false,
        }),
      });

      if (response.ok) {
        const newTodo = await response.json();
        setTodos([...todos, newTodo]);
        showMessage('success', 'Todo added successfully!');
      } else {
        showMessage('error', 'Failed to add todo');
      }
    } catch (error) {
      showMessage('error', 'An error occurred while adding the todo');
    }
  };

  // Toggle todo completion status
  const handleToggleComplete = async (id: number) => {
    try {
      const todo = todos.find(t => t.id === id);
      if (!todo) return;

      const response = await fetch(`${BACKEND_URL}/todos/${id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...todo,
          completed: !todo.completed,
        }),
      });

      if (response.ok) {
        const updatedTodo = await response.json();
        setTodos(todos.map(t => (t.id === id ? updatedTodo : t)));
        showMessage('success', `Todo marked as ${updatedTodo.completed ? 'completed' : 'pending'}!`);
      } else {
        showMessage('error', 'Failed to update todo');
      }
    } catch (error) {
      showMessage('error', 'An error occurred while updating the todo');
    }
  };

  // Delete todo
  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this todo?')) return;

    try {
      const response = await fetch(`${BACKEND_URL}/todos/${id}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        setTodos(todos.filter(todo => todo.id !== id));
        showMessage('success', 'Todo deleted successfully!');
      } else {
        showMessage('error', 'Failed to delete todo');
      }
    } catch (error) {
      showMessage('error', 'An error occurred while deleting the todo');
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-4xl font-extrabold text-gray-900 mb-4">Todo App</h1>
          <p className="text-lg text-gray-600">Manage your tasks efficiently with our beautiful interface</p>
        </div>

        {/* Message display */}
        {message && (
          <div
            className={`mb-6 p-4 rounded-lg text-center ${
              message.type === 'success' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
            }`}
          >
            {message.text}
          </div>
        )}

        {/* Loading indicator */}
        {loading && (
          <div className="flex justify-center items-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-green-500"></div>
          </div>
        )}

        {!loading && (
          <>
            <TodoForm onAddTodo={handleAddTodo} />
            <TodoList 
              todos={todos} 
              onToggleComplete={handleToggleComplete} 
              onDelete={handleDelete} 
            />
          </>
        )}
      </div>
    </div>
  );
}