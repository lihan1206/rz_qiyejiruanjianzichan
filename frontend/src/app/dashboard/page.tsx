'use client';
import { useEffect, useState } from 'react';
import { Spin, message } from 'antd';
import {
    Package, Key, Shield, Monitor, Users, FileText,
    AlertTriangle, TrendingUp, CheckCircle, XCircle, AlertCircle
} from 'lucide-react';
import { RadialBarChart, RadialBar, PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { authAPI, licenseAPI, complianceAPI } from '@/lib/api';

const COLORS = ['#52c41a', '#faad14', '#ff4d4f'];

export default function DashboardPage() {
    const [stats, setStats] = useState<any>(null);
    const [complianceStats, setComplianceStats] = useState<any>(null);
    const [expiring, setExpiring] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        Promise.all([
            authAPI.getDashboardStats(),
            complianceAPI.getStats(),
            licenseAPI.getExpiring(60),
        ]).then(([s, c, e]) => {
            setStats(s.data);
            setComplianceStats(c.data);
            setExpiring(e.data.slice(0, 5));
        }).catch(() => message.error('数据加载失败')).finally(() => setLoading(false));
    }, []);

    if (loading) return (
        <div className="page-content" style={{ display: 'flex', justifyContent: 'center', paddingTop: 100 }}>
            <Spin size="large" tip="加载中..." />
        </div>
    );

    const statCards = [
        { label: '软件资产总数', value: stats?.total_software || 0, icon: Package, color: '#1677ff', bg: '#e6f4ff' },
        { label: '许可证总数', value: stats?.total_licenses || 0, icon: Key, color: '#722ed1', bg: '#f9f0ff' },
        { label: '终端设备', value: stats?.total_devices || 0, icon: Monitor, color: '#13c2c2', bg: '#e6fffb' },
        { label: '系统用户', value: stats?.total_users || 0, icon: Users, color: '#52c41a', bg: '#f6ffed' },
        { label: '即将到期', value: stats?.expiring_soon || 0, icon: AlertTriangle, color: '#fa8c16', bg: '#fff7e6' },
        { label: '合规率', value: `${stats?.compliance_rate || 0}%`, icon: TrendingUp, color: '#52c41a', bg: '#f6ffed' },
        { label: '违规项', value: stats?.violation_count || 0, icon: XCircle, color: '#ff4d4f', bg: '#fff2f0' },
        { label: '风险项', value: stats?.risk_count || 0, icon: AlertCircle, color: '#faad14', bg: '#fffbe6' },
    ];

    const pieData = complianceStats ? [
        { name: '合规', value: complianceStats.compliant, color: '#52c41a' },
        { name: '风险', value: complianceStats.risk, color: '#faad14' },
        { name: '违规', value: complianceStats.violation, color: '#ff4d4f' },
    ] : [];

    return (
        <div className="page-content">
            {/* Header */}
            <div style={{ marginBottom: 24 }}>
                <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>控制台</h1>
                <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>
                    系统概览 · 许可合规与资产管理
                </p>
            </div>

            {/* Stat Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 24 }}>
                {statCards.map((card) => {
                    const Icon = card.icon;
                    return (
                        <div key={card.label} className="stat-card">
                            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 12 }}>
                                <div className="icon-bg" style={{ background: card.bg }}>
                                    <Icon size={22} color={card.color} />
                                </div>
                            </div>
                            <div className="value">{card.value}</div>
                            <div className="label">{card.label}</div>
                        </div>
                    );
                })}
            </div>

            {/* Charts Row */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 24 }}>
                {/* Compliance Pie */}
                <div className="chart-card">
                    <h3 style={{ fontSize: 15, fontWeight: 600, color: '#1a1a2e', marginBottom: 16 }}>许可合规分布</h3>
                    <ResponsiveContainer width="100%" height={220}>
                        <PieChart>
                            <Pie data={pieData} cx="50%" cy="50%" innerRadius={60} outerRadius={90}
                                dataKey="value" label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                                labelLine={false} fontSize={12}>
                                {pieData.map((entry, index) => (
                                    <Cell key={index} fill={entry.color} />
                                ))}
                            </Pie>
                            <Tooltip />
                            <Legend />
                        </PieChart>
                    </ResponsiveContainer>
                </div>

                {/* Expiring Licenses */}
                <div className="chart-card">
                    <h3 style={{ fontSize: 15, fontWeight: 600, color: '#1a1a2e', marginBottom: 16 }}>🕐 即将到期许可证（60天内）</h3>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                        {expiring.length === 0 ? (
                            <div style={{ color: '#8c8c8c', textAlign: 'center', padding: 32 }}>暂无即将到期许可证</div>
                        ) : expiring.map((lic: any) => (
                            <div key={lic.id} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                                <div style={{ flex: 1 }}>
                                    <div style={{ fontSize: 13, fontWeight: 500, color: '#1a1a2e' }}>{lic.software_name}</div>
                                    <div style={{ fontSize: 11, color: '#8c8c8c' }}>{lic.license_type} · {lic.used_quantity}/{lic.quantity}</div>
                                </div>
                                <span className={`badge ${lic.days_left < 0 ? 'badge-error' : lic.days_left < 30 ? 'badge-warning' : 'badge-info'}`}>
                                    {lic.days_left < 0 ? `已过期${Math.abs(lic.days_left)}天` : `${lic.days_left}天后到期`}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* Compliance Details */}
            <div className="table-card">
                <div className="table-card-header">
                    <h3>合规摘要</h3>
                </div>
                <div style={{ padding: '16px 20px', display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16 }}>
                    {[
                        { label: '合规', count: complianceStats?.compliant || 0, icon: CheckCircle, color: '#52c41a' },
                        { label: '风险', count: complianceStats?.risk || 0, icon: AlertCircle, color: '#faad14' },
                        { label: '违规', count: complianceStats?.violation || 0, icon: XCircle, color: '#ff4d4f' },
                    ].map(item => {
                        const Icon = item.icon;
                        return (
                            <div key={item.label} style={{ textAlign: 'center', padding: 16, borderRadius: 10, border: '1px solid #f0f0f0' }}>
                                <Icon size={32} color={item.color} />
                                <div style={{ fontSize: 28, fontWeight: 700, color: item.color, marginTop: 4 }}>{item.count}</div>
                                <div style={{ fontSize: 13, color: '#8c8c8c' }}>{item.label}</div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
}
