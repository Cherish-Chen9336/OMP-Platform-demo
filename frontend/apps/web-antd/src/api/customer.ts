/**
 * Customer Management API
 * 
 * Handles customer CRUD, contacts, and opportunities
 */

import { requestClient } from './request';

export interface Customer {
  id: number;
  name: string;
  code: string;
  customer_type: string;
  industry?: string;
  region?: string;
  customer_level: string;
  risk_level: string;
  credit_limit?: number;
  payment_terms: string;
  sales_owner_id: number;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface Contact {
  id: number;
  customer_id: number;
  name: string;
  email: string;
  phone?: string;
  position?: string;
  is_primary: boolean;
}

export interface Opportunity {
  id: number;
  customer_id: number;
  opportunity_name: string;
  opportunity_code: string;
  stage: string;
  probability: number;
  estimated_amount: number;
  expected_close_date?: string;
  status: string;
}

export const customerApi = {
  // Customer CRUD
  list: (params?: any) => {
    return requestClient.get<{ items: Customer[], total: number }>('/customers', { params });
  },
  
  get: (id: number) => {
    return requestClient.get<Customer>(`/customers/${id}`);
  },
  
  create: (data: Partial<Customer>) => {
    return requestClient.post<Customer>('/customers', data);
  },
  
  update: (id: number, data: Partial<Customer>) => {
    return requestClient.put<Customer>(`/customers/${id}`, data);
  },
  
  delete: (id: number) => {
    return requestClient.delete(`/customers/${id}`);
  },

  // Contacts
  getContacts: (customerId: number) => {
    return requestClient.get<Contact[]>(`/customers/${customerId}/contacts`);
  },

  createContact: (customerId: number, data: Partial<Contact>) => {
    return requestClient.post<Contact>(`/customers/${customerId}/contacts`, data);
  },

  // Opportunities
  listOpportunities: (params?: any) => {
    return requestClient.get<{ items: Opportunity[], total: number }>('/opportunities', { params });
  },

  getOpportunity: (id: number) => {
    return requestClient.get<Opportunity>(`/opportunities/${id}`);
  },

  createOpportunity: (data: Partial<Opportunity>) => {
    return requestClient.post<Opportunity>('/opportunities', data);
  },

  updateOpportunity: (id: number, data: Partial<Opportunity>) => {
    return requestClient.put<Opportunity>(`/opportunities/${id}`, data);
  },
};
