'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Form, Input, Button, message } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { Building2, Shield } from 'lucide-react';
import { authAPI } from '@/lib/api';

export default function LoginPage() {
    const router = useRouter();
    const [loading, setLoading] = useState(false);

    const handleLogin = async (values: { username: string; password: string }) => {
        setLoading(true);
        try {
            const res = await authAPI.login(values.username, values.password);
            localStorage.setItem('token', res.data.access_token);
            // Fetch user info
            const { authAPI: api2 } = await import('@/lib/api');
            const userRes = await api2.getMe();
            localStorage.setItem('user', JSON.stringify(userRes.data));
            message.success('登录成功，欢迎回来！');
            router.push('/dashboard');
        } catch (err: any) {
            message.error(err.response?.data?.detail || '登录失败，请检查用户名和密码');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-page">
            <div className="login-card">
                {/* Logo */}
                <div style={{ textAlign: 'center', marginBottom: 32 }}>
                    <div style={{
                        width: 60, height: 60, borderRadius: 16,
                        background: 'linear-gradient(135deg, #1677ff, #0958d9)',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        margin: '0 auto 16px',
                        boxShadow: '0 8px 24px rgba(22,119,255,0.4)'
                    }}>
                        <Building2 size={28} color="#fff" />
                    </div>
                    <h1 style={{ color: '#fff', fontSize: 22, fontWeight: 700, margin: 0 }}>
                        企业级软件资产管理及许可合规系统
                    </h1>
                    <p style={{ color: 'rgba(255,255,255,0.5)', fontSize: 13, margin: '6px 0 0' }}>
                        Enterprise Software Asset Management
                    </p>
                </div>

                <Form layout="vertical" onFinish={handleLogin} initialValues={{ username: 'admin', password: '123456' }}>
                    <Form.Item name="username" rules={[{ required: true, message: '请输入用户名' }]}>
                        <Input
                            prefix={<UserOutlined style={{ color: 'rgba(255,255,255,0.4)' }} />}
                            placeholder="用户名"
                            size="large"
                            style={{
                                background: 'rgba(255,255,255,0.06)',
                                border: '1px solid rgba(255,255,255,0.12)',
                                color: '#fff',
                                borderRadius: 10,
                            }}
                        />
                    </Form.Item>

                    <Form.Item name="password" rules={[{ required: true, message: '请输入密码' }]}>
                        <Input.Password
                            prefix={<LockOutlined style={{ color: 'rgba(255,255,255,0.4)' }} />}
                            placeholder="密码"
                            size="large"
                            style={{
                                background: 'rgba(255,255,255,0.06)',
                                border: '1px solid rgba(255,255,255,0.12)',
                                color: '#fff',
                                borderRadius: 10,
                            }}
                        />
                    </Form.Item>

                    <Button
                        type="primary"
                        htmlType="submit"
                        size="large"
                        loading={loading}
                        block
                        style={{
                            height: 48,
                            borderRadius: 10,
                            fontSize: 15,
                            fontWeight: 600,
                            background: 'linear-gradient(135deg, #1677ff, #0958d9)',
                            border: 'none',
                            boxShadow: '0 4px 16px rgba(22,119,255,0.4)',
                        }}
                    >
                        登录系统
                    </Button>
                </Form>

                <div style={{ marginTop: 24, padding: 16, background: 'rgba(255,255,255,0.04)', borderRadius: 10, border: '1px solid rgba(255,255,255,0.08)' }}>
                    <div style={{ color: 'rgba(255,255,255,0.5)', fontSize: 12, marginBottom: 8, display: 'flex', alignItems: 'center', gap: 6 }}>
                        <Shield size={12} />
                        <span>测试账号</span>
                    </div>
                    <div style={{ color: 'rgba(255,255,255,0.7)', fontSize: 12 }}>
                        <div>管理员：admin / 123456</div>
                        <div>审计员：auditor / 123456</div>
                    </div>
                </div>
            </div>
        </div>
    );
}
