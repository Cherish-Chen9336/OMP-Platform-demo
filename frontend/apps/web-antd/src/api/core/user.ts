import type { UserInfo } from '@vben/types';

import { baseRequestClient } from '#/api/request';
import { useAccessStore } from '@vben/stores';

/**
 * 获取用户信息
 */
export async function getUserInfoApi(): Promise<UserInfo> {
  // Backend endpoint is /auth/me, not /user/info
  // Manually add Authorization header since baseRequestClient doesn't have the auth interceptor
  const accessStore = useAccessStore();
  const token = accessStore.accessToken;
  
  const response = await baseRequestClient.get<UserInfo>('/auth/me', {
    headers: {
      Authorization: token ? `Bearer ${token}` : ''
    }
  });
  
  console.log('Get user info response:', response); // Debug log
  
  // baseRequestClient wraps response in { data, status, headers, ... }
  const userInfo = response.data;
  
  if (!userInfo || !userInfo.id) {
    console.error('Invalid user info response:', response);
    throw new Error('Failed to get user info');
  }
  
  return userInfo as UserInfo;
}
