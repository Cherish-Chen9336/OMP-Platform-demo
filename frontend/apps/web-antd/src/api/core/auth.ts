import { baseRequestClient, requestClient } from '#/api/request';

export namespace AuthApi {
  /** 登录接口参数 */
  export interface LoginParams {
    password?: string;
    email?: string;
    // For backward compatibility, keep username as optional
    username?: string;
  }

  /** 登录接口返回值 */
  export interface LoginResult {
    accessToken: string;
  }

  export interface RefreshTokenResult {
    data: string;
    status: number;
  }
}

/**
 * 登录
 */
export async function loginApi(data: AuthApi.LoginParams): Promise<AuthApi.LoginResult> {
  // Use login-json endpoint which accepts JSON format
  // Accept email field directly or fallback to username for backward compatibility
  // Only send email and password (filter out captcha, selectAccount, etc.)
  const loginData = {
    email: data.email || data.username,
    password: data.password
  };
  
  // Validate that we have the required fields
  if (!loginData.email || !loginData.password) {
    throw new Error('Email and password are required');
  }
  
  // Use baseRequestClient to avoid response interceptor issues
  // Backend returns snake_case (access_token), need to transform to camelCase (accessToken)
  try {
    const response: any = await baseRequestClient.post('/auth/login-json', loginData);
    
    console.log('Login API - Full response:', response); // Debug log
    console.log('Login API - Response data:', response.data); // Debug log
    
    // Axios response structure: { data: {...}, status, headers, ... }
    const responseData = response.data;
    const accessToken = responseData?.access_token;
    
    console.log('Login API - Extracted token:', accessToken); // Debug log
    
    if (!accessToken) {
      console.error('No access token in response:', response);
      throw new Error('Failed to get access token from login response');
    }
    
    return {
      accessToken
    };
  } catch (error) {
    console.error('Login API error:', error);
    throw error;
  }
}

/**
 * 刷新accessToken
 */
export async function refreshTokenApi() {
  return baseRequestClient.post<AuthApi.RefreshTokenResult>('/auth/refresh', {
    withCredentials: true,
  });
}

/**
 * 退出登录
 */
export async function logoutApi() {
  return baseRequestClient.post('/auth/logout', {
    withCredentials: true,
  });
}

/**
 * 获取用户权限码
 */
export async function getAccessCodesApi() {
  // Manually add Authorization header since baseRequestClient doesn't have the auth interceptor
  const { useAccessStore } = await import('@vben/stores');
  const accessStore = useAccessStore();
  const token = accessStore.accessToken;
  
  const response = await baseRequestClient.get<string[]>('/auth/codes', {
    headers: {
      Authorization: token ? `Bearer ${token}` : ''
    }
  });
  return response.data;
}
