import { getTodoById, updateTodo, deleteTodo } from '@/services/todoService';

// PUT /api/todos/[id] - Update a specific todo
export async function PUT(
  request: Request,
  { params }: { params: { id: string } }
) {
  try {
    const id = parseInt(params.id);
    const { title, description, completed } = await request.json();

    if (!title || typeof title !== 'string') {
      return Response.json(
        { error: 'Title is required and must be a string' },
        { status: 400 }
      );
    }

    const updatedTodo = updateTodo(id, title, description || '', completed || false);

    if (!updatedTodo) {
      return Response.json(
        { error: 'Todo not found' },
        { status: 404 }
      );
    }

    return Response.json(updatedTodo);
  } catch (error) {
    return Response.json(
      { error: 'Failed to update todo' },
      { status: 500 }
    );
  }
}

// DELETE /api/todos/[id] - Delete a specific todo
export async function DELETE(
  request: Request,
  { params }: { params: { id: string } }
) {
  try {
    const id = parseInt(params.id);
    const success = deleteTodo(id);

    if (!success) {
      return Response.json(
        { error: 'Todo not found' },
        { status: 404 }
      );
    }

    return Response.json({ message: 'Todo deleted successfully' });
  } catch (error) {
    return Response.json(
      { error: 'Failed to delete todo' },
      { status: 500 }
    );
  }
}