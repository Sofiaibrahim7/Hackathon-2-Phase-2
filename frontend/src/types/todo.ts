// Todo-related types

export interface Todo {
  id: string;
  title: string;
  description?: string;
  is_completed: boolean;
  owner_id: string;
  created_at: string; // ISO date string
  updated_at: string; // ISO date string
}

export interface TodoCreate {
  title: string;
  description?: string;
}

export interface TodoUpdate {
  title?: string;
  description?: string;
  is_completed?: boolean;
}

export interface TodoListResponse {
  todos: Todo[];
}