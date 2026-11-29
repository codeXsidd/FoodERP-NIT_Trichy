import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import { DataTable, type Column } from '../components/ui/DataTable';
import { StatusBadge } from '../components/ui/StatusBadge';
import { LoginPage } from '../pages/LoginPage';

vi.mock('../contexts/AuthContext', () => ({
  useAuth: () => ({
    login: vi.fn(),
    logout: vi.fn(),
    user: null,
    token: null,
    isAuthenticated: false,
    loading: false,
  }),
}));

describe('FoodERP UI Components', () => {
  it('renders StatusBadge with formatted label', () => {
    render(<StatusBadge status="PENDING_APPROVAL" />);
    expect(screen.getByText('PENDING APPROVAL')).toBeTruthy();
  });

  it('filters DataTable rows by search input', () => {
    interface Row {
      code: string;
      name: string;
    }
    const rows: Row[] = [
      { code: 'FG-001', name: 'Murukku 200g' },
      { code: 'FG-002', name: 'Ribbon Pakoda' },
    ];
    const cols: Column<Row>[] = [
      { key: 'code', header: 'Code' },
      { key: 'name', header: 'Name' },
    ];

    render(<DataTable data={rows} columns={cols} searchKeys={['code', 'name']} />);
    expect(screen.getByText('Murukku 200g')).toBeTruthy();
    expect(screen.getByText('Ribbon Pakoda')).toBeTruthy();

    const searchInput = screen.getByPlaceholderText('Search records...');
    fireEvent.change(searchInput, { target: { value: 'Murukku' } });

    expect(screen.getByText('Murukku 200g')).toBeTruthy();
    expect(screen.queryByText('Ribbon Pakoda')).toBeNull();
  });

  it('renders LoginPage and populates credentials via quick-fill', () => {
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    expect(screen.getByText('FoodERP Sign In')).toBeTruthy();

    fireEvent.click(screen.getByText('Admin'));
    expect((screen.getByPlaceholderText('Enter username') as HTMLInputElement).value).toBe('admin');
    expect((screen.getByPlaceholderText('Enter password') as HTMLInputElement).value).toBe('admin123');
  });
});
