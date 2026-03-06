'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Sidebar from '@/components/Sidebar';
import './globals.css';

export default function RootLayout({ children }: { children: React.ReactNode }) {
    return (
        <html lang="zh-CN">
            <head>
                <title>企业级软件资产管理及许可合规系统</title>
                <meta name="description" content="Enterprise Software Asset Management System - 许可证管理、合规监控、资产追踪" />
                <meta name="viewport" content="width=device-width, initial-scale=1" />
            </head>
            <body>
                <AppWrapper>{children}</AppWrapper>
            </body>
        </html>
    );
}

function AppWrapper({ children }: { children: React.ReactNode }) {
    const router = useRouter();
    const [ready, setReady] = useState(false);

    useEffect(() => {
        const token = localStorage.getItem('token');
        const isLoginPage = window.location.pathname === '/login';
        if (!token && !isLoginPage) {
            router.replace('/login');
        } else {
            setReady(true);
        }
    }, []);

    const isLoginPage = typeof window !== 'undefined' && window.location.pathname === '/login';

    if (!ready) return null;

    if (isLoginPage) {
        return <>{children}</>;
    }

    return (
        <div style={{ display: 'flex' }}>
            <Sidebar />
            <main className="main-content">
                {children}
            </main>
        </div>
    );
}
