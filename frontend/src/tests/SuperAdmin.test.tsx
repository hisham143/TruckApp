import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import SuperAdmin from '../pages/SuperAdmin'

describe('Super Admin Portal', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    global.fetch = vi.fn().mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        total_customers: 5000,
        active_merchants: 120,
        platform_revenue: 500000,
        subscription_growth_last_30d: 15,
        merchant_churn: 2,
        top_performing_merchants: [
          { merchant_name: 'Taj Biryani', revenue: 50000 },
          { merchant_name: 'Pizza Palace', revenue: 45000 },
        ],
      }),
    })
  })

  it('renders the super admin portal', () => {
    render(<SuperAdmin />)
    expect(screen.getByText('Super Admin Dashboard')).toBeTruthy()
    expect(screen.getByText('Platform Control Center')).toBeTruthy()
  })

  it('has analytics, merchants, and billing tabs', () => {
    render(<SuperAdmin />)
    expect(screen.getByText('Analytics')).toBeTruthy()
    expect(screen.getByText('Merchants')).toBeTruthy()
    expect(screen.getByText('Billing')).toBeTruthy()
  })

  it('displays analytics metrics on initial load', async () => {
    render(<SuperAdmin />)
    await waitFor(() => {
      expect(screen.getByText('Platform Revenue')).toBeTruthy()
    })
  })

  it('can switch to merchants tab', () => {
    render(<SuperAdmin />)
    const tab = screen.getByText('Merchants')
    fireEvent.click(tab)
    expect(screen.getByText(/Merchant Accounts/)).toBeTruthy()
  })

  it('can switch to billing tab', () => {
    render(<SuperAdmin />)
    const tab = screen.getByText('Billing')
    fireEvent.click(tab)
    expect(screen.getByText(/Subscription Billing/)).toBeTruthy()
  })

  it('shows add merchant button on merchants tab', () => {
    render(<SuperAdmin />)
    const tab = screen.getByText('Merchants')
    fireEvent.click(tab)
    expect(screen.getByText(/Add Merchant/)).toBeTruthy()
  })

  it('can toggle merchant form', () => {
    render(<SuperAdmin />)
    const tab = screen.getByText('Merchants')
    fireEvent.click(tab)

    const button = screen.getByText(/Add Merchant/)
    fireEvent.click(button)

    expect(screen.getByText(/Create New Merchant/)).toBeTruthy()
  })

  it('displays MRR metrics on billing tab', async () => {
    render(<SuperAdmin />)
    const tab = screen.getByText('Billing')
    fireEvent.click(tab)

    await waitFor(() => {
      expect(screen.getByText('Monthly Recurring Revenue')).toBeTruthy()
    })
  })
})
