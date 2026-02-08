export interface Todo {
  id: string;
  title: string;
  description: string | null;
  is_completed: boolean;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

// Mock database for todos
export const todosDb: Todo[] = [];