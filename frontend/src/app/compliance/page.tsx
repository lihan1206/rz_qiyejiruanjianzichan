'use client';
import { useEffect, useState } from 'react';
import { Table, Button, message, Tag, Space, Modal, Statistic, Row, Col, Card, Alert } from 'antd';
import { ScanOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { complianceAPI } from '@/lib/api';
import dayjs from 'dayjs';

export default function CompliancePage() {
    const [data, setData] = useState<any[]>([]);
    const [stats, setStats] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [scanning, setScanning] = useState(false);

    const load = async () => {
        setLoading(true);
        try {
            const [records, st] = await Promise.all([complianceAPI.getList(), complianceAPI.getStats()]);
            setData(records.data);
            setStats(st.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const handleScan = async () => {
        setScanning(true);
        try {
            const res = await complianceAPI.scan();
            message.success(res.data.message);
            load();
        } catch { message.error('扫描失败'); }
        finally { setScanning(false); }
    };

    const handleResolve = async (id: number) => {
        try { await complianceAPI.resolve(id); message.success('已标记为已解决'); load(); }
        catch { message.error('操作失败'); }
    };

    const statusConfig: Record<string, { label: string; color: string; cls: string }> = {
        compliant: { label: '合规', color: '#52c41a', cls: 'badge-success' },
        risk: { label: '风险', color: '#faad14', cls: 'badge-warning' },
        violation: { label: '违规', color: '#ff4d4f', cls: 'badge-error' },
    };

    const columns = [
        {
            title: '关联软件', dataIndex: ['software', 'name'], key: 'software',
            render: (v: string) => <span style={{ fontWeight: 500 }}>{v || '全局扫描'}</span>
        },
        {
            title: '状态', dataIndex: 'status', key: 'status', width: 90,
            render: (v: string) => {
                const cfg = statusConfig[v] || { label: v, cls: 'badge-default' };
                return <span className={`badge ${cfg.cls}`}>{cfg.label}</span>;
            }
        },
        {
            title: '扫描类型', dataIndex: 'scan_type', key: 'scan_type', width: 90,
            render: (v: string) => <Tag color={v === 'auto' ? 'blue' : 'purple'}>{v === 'auto' ? '自动' : '手动'}</Tag>
        },
        { title: '说明', dataIndex: 'details', key: 'details', ellipsis: true },
        {
            title: '扫描时间', dataIndex: 'scan_time', key: 'scan_time', width: 160,
            render: (v: string) => dayjs(v).format('YYYY-MM-DD HH:mm')
        },
        {
            title: '状态', dataIndex: 'resolved', key: 'resolved', width: 80,
            render: (v: boolean) => v ? <span className="badge badge-success">已解决</span> : <span className="badge badge-error">待处理</span>
        },
        {
            title: '操作', key: 'action', width: 90,
            render: (_: any, r: any) => !r.resolved && (
                <Button size="small" type="link" icon={<CheckCircleOutlined />} onClick={() => handleResolve(r.id)}>
                    解决
                </Button>
            )
        },
    ];

    return (
        <div className="page-content">
            <div style={{ marginBottom: 20, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>许可合规监控</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>实时监控软件合规状态，识别未授权使用与超配风险</p>
                </div>
                <Button type="primary" icon={<ScanOutlined />} loading={scanning} onClick={handleScan}>
                    立即扫描
                </Button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 20 }}>
                {[
                    { label: '合规率', value: `${stats?.compliance_rate || 0}%`, color: '#52c41a' },
                    { label: '合规项', value: stats?.compliant || 0, color: '#52c41a' },
                    { label: '风险项', value: stats?.risk || 0, color: '#faad14' },
                    { label: '违规项', value: stats?.violation || 0, color: '#ff4d4f' },
                ].map(s => (
                    <div key={s.label} className="stat-card">
                        <div className="value" style={{ color: s.color }}>{s.value}</div>
                        <div className="label">{s.label}</div>
                    </div>
                ))}
            </div>

            {stats?.violation > 0 && (
                <Alert type="error" showIcon message={`发现 ${stats.violation} 个违规项，请立即处理！`} style={{ marginBottom: 16 }} />
            )}
            {stats?.risk > 0 && (
                <Alert type="warning" showIcon message={`发现 ${stats.risk} 个风险项，请关注。`} style={{ marginBottom: 16 }} />
            )}

            <div className="table-card">
                <Table columns={columns} dataSource={data} rowKey="id" loading={loading}
                    pagination={{ pageSize: 10, showTotal: t => `共 ${t} 条` }}
                    rowClassName={(r) => r.status === 'violation' ? 'bg-red-50' : ''} />
            </div>
        </div>
    );
}
