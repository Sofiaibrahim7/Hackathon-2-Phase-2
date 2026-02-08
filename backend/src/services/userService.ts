import { User, usersDb } from '../models/User';
import bcrypt from 'bcryptjs';

export const findUserByUsername = (username: string): User | undefined => {
  return usersDb.find(user => user.username === username);
};

export const findUserById = (id: string): User | undefined => {
  return usersDb.find(user => user.id === id);
};

export const validateUserPassword = async (user: User, password: string): Promise<boolean> => {
  return await bcrypt.compare(password, user.password_hash);
};