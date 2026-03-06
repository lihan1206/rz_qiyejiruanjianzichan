"use client"

import React, { useState } from 'react'
import { Layout, Menu, Button } from 'antd'
import {
    DashboardOutlined,
    AppstoreOutlined,
    VerifiedOutlined,
    MonitorOutlined,
    UserOutlined,
    FileTextOutlined,
    BellOutlined,
    SettingOutlined,
    MenuUnfoldOutlined,
    MenuFoldOutlined,
} from '@ant-design/icons'
import { useRouter, usePathname } from 'next/navigation'

const { Header, Sider, Content } = Layout

export default function AppLayout({ children }: { children: React.ReactNode }) {
    const [collapsed, setCollapsed] = useState(false)
    const router = useRouter()
    const pathname = usePathname()

    const menuItems = [
        { key: '/', icon: <DashboardOutlined />, label: '仪表盘' },
        { key: '/assets', icon: <AppstoreOutlined />, label: '软件资产' },
        { key: '/licenses', icon: <VerifiedOutlined />, label: '许可证' },
        { key: '/compliance', icon: <MonitorOutlined />, label: '合规监控' },
        { key: '/users', icon: <UserOutlined />, label: '用户设备' },
        { key: '/contracts', icon: <FileTextOutlined />, label: '采购合同' },
        { key: '/audits', icon: <MonitorOutlined />, label: '审计报告' },
        { key: '/alerts', icon: <BellOutlined />, label: '通知预警' },
        { key: '/settings', icon: <SettingOutlined />, label: '系统设置' },
    ]

    return (
        <Layout className="min-h-screen">
            <Sider trigger={null} collapsible collapsed={collapsed} theme="light" className="shadow-lg z-10">
                <div className="h-16 flex items-center justify-center border-b font-bold text-lg text-blue-600 overflow-hidden whitespace-nowrap">
                    {collapsed ? 'SAM' : '企业级软件资产管理及许可合规系统'}
                </div>
                <Menu
                    mode="inline"
                    selectedKeys={[pathname]}
                    onClick={({ key }) => router.push(key)}
                    items={menuItems}
                />
            </Sider>
            <Layout>
                <Header className="bg-white p-0 flex items-center justify-between shadow-sm pr-6">
                    <Button
                        type="text"
                        icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
                        onClick={() => setCollapsed(!collapsed)}
                        className="w-16 h-16"
                    />
                    <div className="flex items-center gap-4">
                        <Button icon={<BellOutlined />} type="text" />
                        <div className="flex items-center gap-2">
                            <UserOutlined className="text-blue-500" />
                            <span className="font-medium">管理员</span>
                        </div>
                    </div>
                </Header>
                <Content className="m-6 min-h-[280px]">
                    {children}
                </Content>
            </Layout>
        </Layout>
    )
}
