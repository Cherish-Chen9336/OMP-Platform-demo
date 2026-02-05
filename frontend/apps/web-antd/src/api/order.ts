/**
 * Order Management API
 * 
 * Handles order creation, items, and lifecycle management
 */

import { requestClient } from './request';

export interface Order {
  id: number;
  customer_id: number;
  opportunity_id?: number;
  order_number: string;
  order_type: string;
  status: string;
  total_amount: number;
  cost_amount: number;
  margin_amount: number;
  margin_rate: number;
  currency: string;
  billing_cycle: string;
  start_date?: string;
  end_date?: string;
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: number;
  order_id: number;
  sku_id: number;
  quantity: number;
  unit_price: number;
  unit_cost: number;
  discount_rate: number;
  subtotal: number;
  item_cost: number;
  item_margin: number;
}

export const orderApi = {
  // Order CRUD
  list: (params?: any) => {
    return requestClient.get<{ items: Order[], total: number }>('/orders', { params });
  },
  
  get: (id: number) => {
    return requestClient.get<Order>(`/orders/${id}`);
  },
  
  create: (data: Partial<Order>) => {
    return requestClient.post<Order>('/orders', data);
  },
  
  update: (id: number, data: Partial<Order>) => {
    return requestClient.put<Order>(`/orders/${id}`, data);
  },
  
  delete: (id: number) => {
    return requestClient.delete(`/orders/${id}`);
  },

  // Order lifecycle
  approve: (id: number) => {
    return requestClient.post<Order>(`/orders/${id}/approve`);
  },

  cancel: (id: number, reason: string) => {
    return requestClient.post<Order>(`/orders/${id}/cancel`, { reason });
  },

  // Order items
  getItems: (orderId: number) => {
    return requestClient.get<OrderItem[]>(`/orders/${orderId}/items`);
  },

  addItem: (orderId: number, data: Partial<OrderItem>) => {
    return requestClient.post<OrderItem>(`/orders/${orderId}/items`, data);
  },

  updateItem: (orderId: number, itemId: number, data: Partial<OrderItem>) => {
    return requestClient.put<OrderItem>(`/orders/${orderId}/items/${itemId}`, data);
  },

  deleteItem: (orderId: number, itemId: number) => {
    return requestClient.delete(`/orders/${orderId}/items/${itemId}`);
  },
};
