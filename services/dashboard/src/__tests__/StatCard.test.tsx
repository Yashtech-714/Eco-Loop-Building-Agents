import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { StatCard } from '../components/ui/StatCard'

describe('StatCard UI Component', () => {
  it('renders title, value, and unit correctly', () => {
    render(<StatCard title="Current Power" value={15.5} unit="kW" />)

    expect(screen.getByText('Current Power')).toBeDefined()
    expect(screen.getByText('15.5')).toBeDefined()
    expect(screen.getByText('kW')).toBeDefined()
  })
})
