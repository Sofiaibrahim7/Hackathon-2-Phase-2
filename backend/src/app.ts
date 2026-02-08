import express from 'express';
import cors from 'cors';
import healthRoutes from './routes/healthRoutes';
import todoRoutes from './routes/todoRoutes';
import authRoutes from './routes/authRoutes';

const app = express();

// Middleware
app.use(express.json());
app.use(cors());

// Routes
app.use('/', healthRoutes);
app.use('/auth', authRoutes);
app.use('/todos', todoRoutes);

export default app;