import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import Merchant from '../pages/Merchant'

describe('Merchant Portal', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    global.fetch = vi.fn().mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        total_customers: 150,
        active_customers: 120,
        returning_customers: 80,
        total_visits: 450,
        revenue_generated: 45000,
        reward_redemptions: 25,
        loyalty_participation_rate: 75,
        reward_redemption_rate: 60,
      }),
    })
  })

  it('renders the merchant portal', () => {
    render(<Merchant />)
    expect(screen.getByText('Merchant Owner')).toBeTruthy()
    expect(screen.getByText('Restaurant Management Dashboard')).toBeTruthy()
  })

  it('has analytics, loyalty, campaigns, and staff tabs', () => {
    render(<Merchant />)
    expect(screen.getByText('Analytics')).toBeTruthy()
    expect(screen.getByText('Loyalty Tiers')).toBeTruthy()
    expect(screen.getByText('Campaigns')).toBeTruthy()
    expect(screen.getByText('Staff')).toBeTruthy()
  })

  it('displays analytics on tab click', async () => {
    render(<Merchant />)
    await waitFor(() => {
      expect(screen.getByText(/Total Customers/)).toBeTruthy()
    })
  })

  it('can switch to loyalty tiers tab', () => {
    render(<Merchant />)
    const tab = screen.getByText('Loyalty Tiers')
    fireEvent.click(tab)
    expect(screen.getByText(/Loyalty Tier Configuration/)).toBeTruthy()
  })

  it('displays default loyalty tiers', () => {
    render(<Merchant />)
    const tab = screen.getByText('Loyalty Tiers')
    fireEvent.click(tab)
    expect(screen.getByText('Bronze')).toBeTruthy()
    expect(screen.getByText('Silver')).toBeTruthy()
    expect(screen.getByText('Gold')).toBeTruthy()
  })

  it('can switch to campaigns tab', () => {
    render(<Merchant />)
    const tab = screen.getByText('Campaigns')
    fireEvent.click(tab)
    expect(screen.getByText(/Promotions & Campaigns/)).toBeTruthy()
  })

  it('can add a new loyalty tier', () => {
    render(<Merchant />)
    const tab = screen.getByText('Loyalty Tiers')
    fireEvent.click(tab)

    const input = screen.getByRole('textbox')
    fireEvent.change(input, { target: { value: 'Platinum' } })

    const button = screen.getByText('Add Tier')
    fireEvent.click(button)

    // Check if tier was added
    expect(screen.getByText('Platinum')).toBeTruthy()
  })

  it('can switch to staff tab', () => {
    render(<Merchant />)
    const tab = screen.getByText('Staff')
    fireEvent.click(tab)
    expect(screen.getByText(/Staff Members/)).toBeTruthy()
  })
})
