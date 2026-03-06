'use client';

import { useState, useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import Link from 'next/link';
import { Badge, Avatar, Dropdown } from 'antd';
import {
    LayoutDashboard, Package, Key, ShieldCheck, Monitor,
    Users, FileText, BarChart3, Bell, Settings, LogOut,
    ChevronRight, Building2
} from 'lucide-react';

const navItems = [
    { label: '控制台', icon: LayoutDashboard, href: '/dashboard', section: '概览' },
    { label: '软件资产', icon: Package, href: '/software', section: '资产管理' },
    { label: '许可证管理', icon: Key, href: '/licenses', section: '资产管理' },
    { label: '合规监控', icon: ShieldCheck, href: '/compliance', section: '合规管理' },
    { label: '用户管理', icon: Users, href: '/users', section: '资源管理' },
    { label: '设备管理', icon: Monitor, href: '/devices', section: '资源管理' },
    { label: '采购合同', icon: FileText, href: '/contracts', section: '采购管理' },
    { label: '审计报告', icon: BarChart3, href: '/audit', section: '审计' },
    { label: '通知预警', icon: Bell, href: '/alerts', section: '系统' },
];

export default function Sidebar() {
    const pathname = usePathname();
    const router = useRouter();
    const [user, setUser] = useState<any>(null);
    const [unreadCount, setUnreadCount] = useState(0);

    useEffect(() => {
        const userData = localStorage.getItem('user');
        if (userData) setUser(JSON.parse(userData));

        // Fetch unread count
        import('@/lib/api').then(({ alertAPI }) => {
            alertAPI.getUnreadCount().then(res => setUnreadCount(res.data.count)).catch(() => { });
        });
    }, []);

    const handleLogout = () => {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        router.push('/login');
    };

    const sections: string[] = [];
    navItems.forEach(item => {
        if (!sections.includes(item.section)) sections.push(item.section);
    });

    return (
        <aside className="sidebar">
            <div className="sidebar-logo">
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
                    <div style={{
                        width: 36, height: 36, borderRadius: 10,
                        background: 'linear-gradient(135deg, #1677ff, #0958d9)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        boxShadow: '0 4px 12px rgba(22,119,255,0.4)'
                    }}>
                        <Building2 size={18} color="#fff" />
                    </div>
                    <div>
                        <h1>企业级软件资产管理及许可合规系统</h1>

                    </div>
                </div>
            </div>

            <nav className="sidebar-nav">
                {sections.map(section => (
                    <div key={section}>
                        <div className="nav-section-label">{section}</div>
                        {navItems.filter(n => n.section === section).map(item => {
                            const Icon = item.icon;
                            const isActive = pathname === item.href;
                            return (
                                <Link
                                    key={item.href}
                                    href={item.href}
                                    className={`nav-item ${isActive ? 'active' : ''}`}
                                >
                                    <Icon size={16} />
                                    <span style={{ flex: 1 }}>{item.label}</span>
                                    {item.href === '/alerts' && unreadCount > 0 && (
                                        <span style={{
                                            background: '#ff4d4f', color: '#fff',
                                            borderRadius: 8, padding: '0 5px', fontSize: 10, minWidth: 16,
                                            textAlign: 'center', lineHeight: '16px'
                                        }}>{unreadCount}</span>
                                    )}
                                </Link>
                            );
                        })}
                    </div>
                ))}
            </nav>

            <div style={{
                padding: '12px 16px',
                borderTop: '1px solid rgba(255,255,255,0.08)',
            }}>
                <div style={{
                    display: 'flex', alignItems: 'center', gap: 10,
                    padding: '8px 8px', borderRadius: 8,
                    cursor: 'pointer',
                }}>
                    <Avatar size={32} style={{ background: '#1677ff', fontSize: 13, flexShrink: 0 }}>
                        {user?.full_name?.[0] || 'A'}
                    </Avatar>
                    <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ color: '#fff', fontSize: 13, fontWeight: 500, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {user?.full_name || '管理员'}
                        </div>
                        <div style={{ color: 'rgba(255,255,255,0.45)', fontSize: 11 }}>
                            {user?.role === 'admin' ? '系统管理员' : user?.role === 'auditor' ? '审计员' : '普通用户'}
                        </div>
                    </div>
                    <button
                        onClick={handleLogout}
                        style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'rgba(255,255,255,0.45)', padding: 4 }}
                        title="退出登录"
                    >
                        <LogOut size={14} />
                    </button>
                </div>
            </div>
        </aside>
    );
}
