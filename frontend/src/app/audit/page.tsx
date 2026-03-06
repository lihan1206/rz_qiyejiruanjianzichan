'use client';
import { useEffect, useState } from 'react';
import { Table, Button, message, Avatar, Tag, Card, Statistic, Row, Col } from 'antd';
import { DownloadOutlined, ReloadOutlined } from '@ant-design/icons';
import { auditAPI } from '@/lib/api';
import dayjs from 'dayjs';

const actionConfig: Record<string, string> = {
    '创建软件': 'green', '更新软件': 'blue', '删除软件': 'red',
    '添加许可证': 'purple', '创建合同': 'cyan', '用户登录': 'default',
    '执行合规扫描': 'orange', '创建用户': 'green', '添加设备': 'blue',
    '创建预警规则': 'volcano', '生成合规报告': 'geekblue',
};

export default function AuditPage() {
    const [data, setData] = useState<any[]>([]);
    const [report, setReport] = useState<any>(null);
    const [loading, setLoading] = useState(false);

    const load = async () => {
        setLoading(true);
        try {
            const [logs, rpt] = await Promise.all([auditAPI.getList({ limit: 100 }), auditAPI.getReport()]);
            setData(logs.data);
            setReport(rpt.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const columns = [
        {
            title: '操作人', key: 'user',
            render: (_: any, r: any) => (
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <Avatar size={28} style={{ background: '#1677ff', fontSize: 11 }}>
                        {r.user?.full_name?.[0] || '系'}
                    </Avatar>
                    <span style={{ fontSize: 13 }}>{r.user?.full_name || '系统'}</span>
                </div>
            )
        },
        {
            title: '操作', dataIndex: 'action', key: 'action',
            render: (v: string) => <Tag color={actionConfig[v] || 'default'}>{v}</Tag>
        },
        { title: '对象类型', dataIndex: 'entity_type', key: 'entity_type', width: 100 },
        { title: '详细说明', dataIndex: 'details', key: 'details', ellipsis: true },
        { title: 'IP地址', dataIndex: 'ip_address', key: 'ip_address', width: 130 },
        {
            title: '时间', dataIndex: 'timestamp', key: 'timestamp', width: 160,
            render: (v: string) => dayjs(v).format('YYYY-MM-DD HH:mm:ss')
        },
    ];

    return (
        <div className="page-content">
            <div style={{ marginBottom: 20, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>审计与报告</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>系统操作审计日志与合规分析报告</p>
                </div>
                <Button icon={<ReloadOutlined />} onClick={load}>刷新</Button>
            </div>

            {/* Report Summary */}
            {report && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 20 }}>
                    {[
                        { label: '软件资产', value: report.summary?.software_count || 0, color: '#1677ff' },
                        { label: '许可证', value: report.summary?.license_count || 0, color: '#722ed1' },
                        { label: '设备数量', value: report.summary?.device_count || 0, color: '#13c2c2' },
                        { label: '合规率', value: `${report.compliance?.rate || 0}%`, color: '#52c41a' },
                    ].map(s => (
                        <div key={s.label} className="stat-card">
                            <div className="value" style={{ color: s.color }}>{s.value}</div>
                            <div className="label">{s.label}</div>
                        </div>
                    ))}
                </div>
            )}

            <div className="table-card">
                <div className="table-card-header">
                    <h3>操作审计日志</h3>
                    <span style={{ color: '#8c8c8c', fontSize: 12 }}>共 {data.length} 条记录</span>
                </div>
                <Table columns={columns} dataSource={data} rowKey="id" loading={loading}
                    pagination={{ pageSize: 15, showTotal: t => `共 ${t} 条` }} />
            </div>
        </div>
    );
}
