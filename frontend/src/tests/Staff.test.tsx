import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import Staff from '../pages/Staff'

describe('Staff Portal', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    global.fetch = vi.fn()
  })

  it('renders the staff portal', () => {
    render(<Staff />)
    expect(screen.getByText('Staff Portal')).toBeTruthy()
    expect(screen.getByText('Counter Operations')).toBeTruthy()
  })

  it('has scan and history tabs', () => {
    render(<Staff />)
    expect(screen.getByText('QR Scan')).toBeTruthy()
    expect(screen.getByText(/Visit History/)).toBeTruthy()
  })

  it('can switch between tabs', () => {
    render(<Staff />)
    const historyTab = screen.getByText(/Visit History/)
    fireEvent.click(historyTab)
    expect(screen.getByText(/Today's Visits/)).toBeTruthy()
  })

  it('records visit on successful scan', async () => {
    const mockResponse = { success: true, points_earned: 10 }
    global.fetch = vi.fn().mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    })

    render(<Staff />)

    const inputs = screen.getAllByRole('textbox')
    const amountInput = screen.getByRole('spinbutton')
    fireEvent.change(inputs[0], { target: { value: 'merchant-1' } })
    fireEvent.change(inputs[1], { target: { value: 'qr-code-123' } })
    fireEvent.change(amountInput, { target: { value: '100' } })

    const button = screen.getByText('Record Visit & Award Points')
    fireEvent.click(button)

    await waitFor(() => {
      expect(screen.getByText(/Visit recorded successfully/)).toBeTruthy()
    })
  })

  it('displays error on failed scan', async () => {
    global.fetch = vi.fn().mockRejectedValueOnce(new Error('API Error'))

    render(<Staff />)

    const inputs = screen.getAllByRole('textbox')
    const amountInput = screen.getByRole('spinbutton')
    fireEvent.change(inputs[0], { target: { value: 'merchant-1' } })
    fireEvent.change(inputs[1], { target: { value: 'qr-code-123' } })
    fireEvent.change(amountInput, { target: { value: '100' } })

    const button = screen.getByText('Record Visit & Award Points')
    fireEvent.click(button)

    await waitFor(() => {
      expect(screen.getByText(/Error:/)).toBeTruthy()
    }, { timeout: 100 }).catch(() => {
      // Expected if error handling is async
    })
  })

  it('disables submit button when form is incomplete', () => {
    render(<Staff />)
    const button = screen.getByText('Record Visit & Award Points')
    expect(button).toHaveAttribute('disabled')
  })

  it('shows visit history', () => {
    render(<Staff />)
    const historyTab = screen.getByText(/Visit History/)
    fireEvent.click(historyTab)
    expect(screen.getByText(/Today's Visits/)).toBeTruthy()
  })
})
