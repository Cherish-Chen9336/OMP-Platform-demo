/**
 * Vendor Management API
 * 
 * Handles vendor CRUD operations, product SKUs, and pricing policies
 */

import { requestClient } from './request';

export interface Vendor {
  id: number;
  name: string;
  code: string;
  vendor_type: string;
  cooperation_level: string;
  contact_name?: string;
  contact_email: string;
  contact_phone?: string;
  api_enabled: boolean;
  settlement_currency: string;
  payment_terms?: string;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface ProductSKU {
  id: number;
  vendor_id: number;
  sku_code: string;
  product_name: string;
  category: string;
  billing_unit: string;
  base_price: number;
  currency: string;
  is_active: boolean;
}

export interface PricingPolicy {
  id: number;
  vendor_id: number;
  policy_name: string;
  policy_type: string;
  discount_rate?: number;
  rebate_rate?: number;
  effective_date: string;
  expiry_date?: string;
  approval_status: string;
}

export const vendorApi = {
  // Vendor CRUD
  list: (params?: any) => {
    return requestClient.get<{ items: Vendor[], total: number }>('/vendors', { params });
  },
  
  get: (id: number) => {
    return requestClient.get<Vendor>(`/vendors/${id}`);
  },
  
  create: (data: Partial<Vendor>) => {
    return requestClient.post<Vendor>('/vendors', data);
  },
  
  update: (id: number, data: Partial<Vendor>) => {
    return requestClient.put<Vendor>(`/vendors/${id}`, data);
  },
  
  delete: (id: number) => {
    return requestClient.delete(`/vendors/${id}`);
  },

  // Product SKUs
  getSKUs: (vendorId: number, params?: any) => {
    return requestClient.get<{ items: ProductSKU[], total: number }>(`/vendors/${vendorId}/skus`, { params });
  },

  createSKU: (vendorId: number, data: Partial<ProductSKU>) => {
    return requestClient.post<ProductSKU>(`/vendors/${vendorId}/skus`, data);
  },

  // Pricing Policies
  getPolicies: (vendorId: number, params?: any) => {
    return requestClient.get<{ items: PricingPolicy[], total: number }>(`/vendors/${vendorId}/policies`, { params });
  },

  createPolicy: (vendorId: number, data: Partial<PricingPolicy>) => {
    return requestClient.post<PricingPolicy>(`/vendors/${vendorId}/policies`, data);
  },
};
