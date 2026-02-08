import { Todo } from '../models/Todo';
export declare const createTodo: (title: string, description: string | null, ownerId: string) => Todo;
export declare const getUserTodos: (ownerId: string, status?: "completed" | "pending") => Todo[];
export declare const getTodoById: (id: string, ownerId: string) => Todo | undefined;
export declare const updateTodo: (id: string, ownerId: string, updates: Partial<Todo>) => Todo | null;
export declare const deleteTodo: (id: string, ownerId: string) => boolean;
//# sourceMappingURL=todoService.d.ts.map