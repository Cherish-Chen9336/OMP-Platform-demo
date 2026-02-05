/**
 * Finance Management API
 * 
 * Handles AR, payments, and invoices
 */

import { requestClient } from './request';

export interface AccountReceivable {
  id: number;
  customer_id: number;
  order_id?: number;
  invoice_id?: number;
  amount: number;
  paid_amount: number;
  outstanding_amount: number;
  currency: string;
  due_date: string;
  status: string;
}

export interface Payment {
  id: number;
  customer_id: number;
  ar_id?: number;
  customer_bill_id?: number;
  payment_method: string;
  amount: number;
  currency: string;
  payment_date: string;
  reference_number?: string;
  notes?: string;
}

export interface Invoice {
  id: number;
  customer_id: number;
  invoice_number: string;
  invoice_type: string;
  subtotal_amount: number;
  tax_amount: number;
  total_amount: number;
  currency: string;
  tax_rate?: number;
  status: string;
  issue_date: string;
  due_date?: string;
}

export const financeApi = {
  // Account Receivables
  listAR: (params?: any) => {
    return requestClient.get<{ items: AccountReceivable[], total: number }>('/finance/receivables', { params });
  },

  getAR: (id: number) => {
    return requestClient.get<AccountReceivable>(`/finance/receivables/${id}`);
  },

  getOverdueAR: () => {
    return requestClient.get<AccountReceivable[]>('/finance/receivables/overdue');
  },

  // Payments
  listPayments: (params?: any) => {
    return requestClient.get<{ items: Payment[], total: number }>('/finance/payments', { params });
  },

  recordPayment: (data: Partial<Payment>) => {
    return requestClient.post<Payment>('/finance/payments', data);
  },

  allocatePayment: (paymentId: number, arId: number, amount: number) => {
    return requestClient.post(`/finance/payments/${paymentId}/allocate`, { ar_id: arId, amount });
  },

  // Invoices
  listInvoices: (params?: any) => {
    return requestClient.get<{ items: Invoice[], total: number }>('/finance/invoices', { params });
  },

  getInvoice: (id: number) => {
    return requestClient.get<Invoice>(`/finance/invoices/${id}`);
  },

  createInvoice: (data: Partial<Invoice>) => {
    return requestClient.post<Invoice>('/finance/invoices', data);
  },

  sendInvoice: (id: number) => {
    return requestClient.post<Invoice>(`/finance/invoices/${id}/send`);
  },

  downloadInvoice: (id: number) => {
    return requestClient.get(`/finance/invoices/${id}/download`, { responseType: 'blob' });
  },
};
