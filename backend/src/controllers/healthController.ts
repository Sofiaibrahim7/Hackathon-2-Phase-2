import { Request, Response } from 'express';

export const getHealth = (req: Request, res: Response) => {
  res.status(200).json({
    status: 'OK',
    message: 'Server is running',
    timestamp: new Date().toISOString(),
    uptime: process.uptime()
  });
};

export const getHome = (req: Request, res: Response) => {
  res.status(200).json({
    message: 'Welcome to the Todo App Server!',
    routes: {
      health: '/health'
    }
  });
};