/**
 * Authentication API Service
 * 
 * This module handles all authentication-related API calls to the backend.
 * It connects to the FastAPI backend at /api/v1/auth/*
 */

import { requestClient } from '#/api/request';

/**
 * Login Request Parameters
 */
export interface LoginParams {
  email: string;
  password: string;
}

/**
 * Login Response - JWT Token
 */
export interface LoginResult {
  access_token: string;
  token_type: string;
}

/**
 * User Information
 * Matches the backend UserResponse schema
 */
export interface UserInfo {
  id: number;
  email: string;
  username: string;
  full_name: string | null;
  role: string;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
  updated_at: string;
}

/**
 * Registration Parameters
 */
export interface RegisterParams {
  email: string;
  username: string;
  password: string;
  full_name?: string;
  role?: string;
}

/**
 * Login with email and password
 * 
 * @param data - Login credentials
 * @returns JWT token and token type
 * 
 * Backend endpoint: POST /api/v1/auth/login-json
 */
export async function login(data: LoginParams): Promise<LoginResult> {
  return requestClient.post<LoginResult>('/auth/login-json', data);
}

/**
 * Register a new user
 * 
 * @param data - Registration data
 * @returns Created user information
 * 
 * Backend endpoint: POST /api/v1/auth/register
 */
export async function register(data: RegisterParams): Promise<UserInfo> {
  return requestClient.post<UserInfo>('/auth/register', data);
}

/**
 * Get current authenticated user information
 * 
 * Requires valid JWT token in Authorization header
 * 
 * @returns Current user information
 * 
 * Backend endpoint: GET /api/v1/auth/me
 */
export async function getUserInfo(): Promise<UserInfo> {
  return requestClient.get<UserInfo>('/auth/me');
}

/**
 * Test if JWT token is valid
 * 
 * @returns User information if token is valid
 * 
 * Backend endpoint: POST /api/v1/auth/test-token
 */
export async function testToken(): Promise<UserInfo> {
  return requestClient.post<UserInfo>('/auth/test-token');
}

/**
 * Logout (client-side only)
 * 
 * Since we're using JWT tokens, we don't need a backend logout endpoint.
 * Just clear the token from localStorage/sessionStorage.
 * 
 * @returns Promise that resolves immediately
 */
export async function logout(): Promise<void> {
  // Backend doesn't have a logout endpoint for JWT
  // Token will expire naturally after 30 minutes
  // Just clear local storage
  localStorage.removeItem('access_token');
  localStorage.removeItem('user_info');
  return Promise.resolve();
}

/**
 * Save authentication token to localStorage
 * 
 * @param token - JWT access token
 */
export function saveToken(token: string): void {
  localStorage.setItem('access_token', token);
}

/**
 * Get authentication token from localStorage
 * 
 * @returns JWT token or null if not found
 */
export function getToken(): string | null {
  return localStorage.getItem('access_token');
}

/**
 * Check if user is authenticated
 * 
 * @returns true if token exists in localStorage
 */
export function isAuthenticated(): boolean {
  return !!getToken();
}
