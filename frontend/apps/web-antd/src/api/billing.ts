/**
 * Billing Management API
 * 
 * Handles vendor bills, customer bills, and cost reconciliation
 */

import { requestClient } from './request';

export interface VendorBill {
  id: number;
  vendor_id: number;
  bill_month: string;
  vendor_account_id: string;
  resource_id?: number;
  amount: number;
  currency: string;
  billing_item: string;
  usage_quantity?: number;
  usage_unit?: string;
  imported_at: string;
}

export interface CustomerBill {
  id: number;
  customer_id: number;
  order_id?: number;
  bill_number: string;
  bill_month: string;
  total_amount: number;
  currency: string;
  status: string;
  confirmed_at?: string;
  sent_at?: string;
  due_date?: string;
  paid_at?: string;
}

export interface Reconciliation {
  id: number;
  bill_month: string;
  customer_id?: number;
  vendor_id?: number;
  expected_amount: number;
  actual_amount: number;
  difference: number;
  difference_percentage?: number;
  status: string;
  notes?: string;
}

export const billingApi = {
  // Vendor Bills
  listVendorBills: (params?: any) => {
    return requestClient.get<{ items: VendorBill[], total: number }>('/billing/vendor-bills', { params });
  },

  importVendorBills: (vendorId: number, file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return requestClient.post(`/billing/vendor-bills/import/${vendorId}`, formData);
  },

  // Customer Bills
  listCustomerBills: (params?: any) => {
    return requestClient.get<{ items: CustomerBill[], total: number }>('/billing/customer-bills', { params });
  },

  generateCustomerBill: (billMonth: string) => {
    return requestClient.post<CustomerBill[]>('/billing/customer-bills/generate', { bill_month: billMonth });
  },

  confirmBill: (id: number) => {
    return requestClient.post<CustomerBill>(`/billing/customer-bills/${id}/confirm`);
  },

  sendBill: (id: number) => {
    return requestClient.post<CustomerBill>(`/billing/customer-bills/${id}/send`);
  },

  // Reconciliation
  listReconciliations: (params?: any) => {
    return requestClient.get<{ items: Reconciliation[], total: number }>('/billing/reconciliations', { params });
  },

  runReconciliation: (billMonth: string) => {
    return requestClient.post<Reconciliation[]>('/billing/reconciliations/run', { bill_month: billMonth });
  },

  resolveReconciliation: (id: number, notes: string) => {
    return requestClient.post<Reconciliation>(`/billing/reconciliations/${id}/resolve`, { notes });
  },
};
