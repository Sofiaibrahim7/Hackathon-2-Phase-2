// Authentication-related types

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterCredentials {
  username: string;
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface User {
  user_id: string;
  username: string;
}

export interface ValidationError {
  loc: string[];
  msg: string;
  type: string;
}