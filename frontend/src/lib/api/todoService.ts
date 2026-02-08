import { apiClient } from './client';
import { Todo, TodoCreate, TodoUpdate } from '@/types/todo';

/**
 * Todo API service
 */
class TodoService {
  /**
   * Create a new Todo
   */
  async create(todoData: TodoCreate): Promise<Todo> {
    const response = await apiClient.post<Todo>('/todos', todoData);
    return response.data;
  }

  /**
   * Get all Todos for the authenticated user
   */
  async getAll(status?: 'completed' | 'pending'): Promise<{ todos: Todo[] }> {
    const params = status ? { status } : {};
    const response = await apiClient.get<{ todos: Todo[] }>('/todos', { params });
    return response.data;
  }

  /**
   * Get a specific Todo by ID
   */
  async getById(id: string): Promise<Todo> {
    const response = await apiClient.get<Todo>(`/todos/${id}`);
    return response.data;
  }

  /**
   * Update an existing Todo
   */
  async update(id: string, todoData: TodoUpdate): Promise<Todo> {
    const response = await apiClient.put<Todo>(`/todos/${id}`, todoData);
    return response.data;
  }

  /**
   * Delete a Todo
   */
  async delete(id: string): Promise<{ message: string }> {
    const response = await apiClient.delete<{ message: string }>(`/todos/${id}`);
    return response.data;
  }
}

export const todoService = new TodoService();

export default todoService;