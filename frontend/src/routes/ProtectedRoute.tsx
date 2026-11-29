import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import type { UserRole } from '../types';

interface ProtectedRouteProps {
  children: React.ReactNode;
  roles?: UserRole[];
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children, roles }) => {
  const { isAuthenticated, user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 text-slate-600 text-sm">
        Verifying session...
      </div>
    );
  }

  if (!isAuthenticated || !user) {
    return <Navigate to="/login" replace />;
  }

  if (roles && user.role !== 'ADMIN' && !roles.includes(user.role)) {
    return (
      <div className="p-8 text-center">
        <h2 className="text-lg font-semibold text-rose-700">Access Restricted</h2>
        <p className="text-sm text-slate-600 mt-1">
          Your role ({user.role}) does not have permission to access this module.
        </p>
      </div>
    );
  }

  return <>{children}</>;
};
