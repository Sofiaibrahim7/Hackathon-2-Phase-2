import { getAllTodos, createTodo } from '@/services/todoService';

// GET /api/todos - Fetch all todos
export async function GET() {
  const todos = getAllTodos();
  return Response.json(todos);
}

// POST /api/todos - Create a new todo
export async function POST(request: Request) {
  try {
    const { title, description, completed } = await request.json();

    if (!title || typeof title !== 'string') {
      return Response.json(
        { error: 'Title is required and must be a string' },
        { status: 400 }
      );
    }

    const newTodo = createTodo(title, description || '', completed || false);

    return Response.json(newTodo, { status: 201 });
  } catch (error) {
    return Response.json(
      { error: 'Failed to create todo' },
      { status: 500 }
    );
  }
}