import React, { useEffect, useState } from 'react';
import { auditApi } from '../api/modules';
import { DataTable, type Column } from '../components/ui/DataTable';
import { PageHeader } from '../components/ui/PageHeader';
import type { AuditLog } from '../types';

export const AuditPage: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);

  useEffect(() => {
    auditApi.list().then(setLogs);
  }, []);

  const columns: Column<AuditLog>[] = [
    { key: 'timestamp', header: 'Timestamp', render: (r) => new Date(r.timestamp).toLocaleString() },
    { key: 'username', header: 'User' },
    { key: 'module', header: 'Module' },
    { key: 'action', header: 'Action' },
    { key: 'entity_type', header: 'Entity' },
    { key: 'entity_id', header: 'ID', align: 'right' },
    { key: 'notes', header: 'Notes' },
  ];

  return (
    <div>
      <PageHeader
        title="System Audit Trail"
        subtitle="Append-only immutable audit log of all authentication, inventory, sales, production, and finance actions"
      />
      <DataTable data={logs} columns={columns} searchKeys={['username', 'module', 'action', 'entity_type']} pageSize={15} />
    </div>
  );
};
