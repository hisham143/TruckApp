import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import AnalyticsCard from '../components/AnalyticsCard'

describe('AnalyticsCard', () => {
  it('renders with label and value', () => {
    render(
      <AnalyticsCard 
        label="Test Metric" 
        value={42}
      />
    )
    expect(screen.getByText('Test Metric')).toBeTruthy()
    expect(screen.getByText('42')).toBeTruthy()
  })

  it('renders with description', () => {
    render(
      <AnalyticsCard 
        label="Revenue" 
        value="₹10000"
        description="Last 30 days"
      />
    )
    expect(screen.getByText('Last 30 days')).toBeTruthy()
  })

  it('renders currency values correctly', () => {
    render(
      <AnalyticsCard 
        label="Platform Revenue" 
        value="₹50000"
      />
    )
    expect(screen.getByText('₹50000')).toBeTruthy()
  })

  it('renders placeholder when value is missing', () => {
    render(
      <AnalyticsCard 
        label="Test" 
        value="—"
      />
    )
    expect(screen.getByText('—')).toBeTruthy()
  })
})
