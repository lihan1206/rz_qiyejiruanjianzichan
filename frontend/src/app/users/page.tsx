'use client';
import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, message, Popconfirm, Space, Tag, Avatar } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { userAPI } from '@/lib/api';

const { Option } = Select;

const roleConfig: Record<string, { label: string; color: string }> = {
    admin: { label: '管理员', color: 'red' },
    auditor: { label: '审计员', color: 'blue' },
    user: { label: '普通用户', color: 'default' },
};

export default function UsersPage() {
    const [data, setData] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<any>(null);
    const [form] = Form.useForm();

    const load = async () => {
        setLoading(true);
        try { const res = await userAPI.getList(); setData(res.data); }
        catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const openEdit = (record?: any) => {
        setEditing(record || null);
        form.setFieldsValue(record || { role: 'user', is_active: true });
        setOpen(true);
    };

    const handleSave = async (values: any) => {
        try {
            if (editing) await userAPI.update(editing.id, values);
            else await userAPI.create(values);
            message.success(editing ? '更新成功' : '创建成功');
            setOpen(false);
            load();
        } catch (e: any) { message.error(e.response?.data?.detail || '操作失败'); }
    };

    const handleDelete = async (id: number) => {
        try { await userAPI.delete(id); message.success('删除成功'); load(); }
        catch { message.error('删除失败'); }
    };

    const columns = [
        {
            title: '用户', key: 'user',
            render: (_: any, r: any) => (
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <Avatar size={32} style={{ background: '#1677ff', fontSize: 13 }}>{r.full_name?.[0]}</Avatar>
                    <div>
                        <div style={{ fontWeight: 500, fontSize: 13 }}>{r.full_name}</div>
                        <div style={{ fontSize: 11, color: '#8c8c8c' }}>{r.username}</div>
                    </div>
                </div>
            )
        },
        { title: '邮箱', dataIndex: 'email', key: 'email' },
        { title: '部门', dataIndex: 'department', key: 'department', width: 100 },
        {
            title: '角色', dataIndex: 'role', key: 'role', width: 100,
            render: (v: string) => {
                const cfg = roleConfig[v] || { label: v, color: 'default' };
                return <Tag color={cfg.color}>{cfg.label}</Tag>;
            }
        },
        {
            title: '状态', dataIndex: 'is_active', key: 'is_active', width: 80,
            render: (v: boolean) => <span className={`badge ${v ? 'badge-success' : 'badge-error'}`}>{v ? '启用' : '停用'}</span>
        },
        {
            title: '操作', key: 'action', width: 100,
            render: (_: any, record: any) => (
                <Space>
                    <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)} />
                    <Popconfirm title="确认删除该用户？" onConfirm={() => handleDelete(record.id)} okText="确认" cancelText="取消">
                        <Button size="small" danger icon={<DeleteOutlined />} />
                    </Popconfirm>
                </Space>
            )
        },
    ];

    return (
        <div className="page-content">
            <div style={{ marginBottom: 20, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>用户管理</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>管理系统用户、角色与权限，支持 RBAC 访问控制</p>
                </div>
                <Button type="primary" icon={<PlusOutlined />} onClick={() => openEdit()}>新建用户</Button>
            </div>

            <div className="table-card">
                <Table columns={columns} dataSource={data} rowKey="id" loading={loading}
                    pagination={{ pageSize: 10, showTotal: t => `共 ${t} 条` }} />
            </div>

            <Modal title={editing ? '编辑用户' : '创建用户'} open={open} onCancel={() => setOpen(false)}
                onOk={() => form.submit()} width={520} destroyOnClose>
                <Form form={form} layout="vertical" onFinish={handleSave}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                        {!editing && <Form.Item name="username" label="用户名" rules={[{ required: true }]}><Input /></Form.Item>}
                        <Form.Item name="full_name" label="姓名" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="email" label="邮箱"><Input /></Form.Item>
                        <Form.Item name="department" label="部门"><Input /></Form.Item>
                        <Form.Item name="role" label="角色">
                            <Select>
                                <Option value="admin">管理员</Option>
                                <Option value="auditor">审计员</Option>
                                <Option value="user">普通用户</Option>
                            </Select>
                        </Form.Item>
                        <Form.Item name="is_active" label="状态">
                            <Select>
                                <Option value={true}>启用</Option>
                                <Option value={false}>停用</Option>
                            </Select>
                        </Form.Item>
                        {!editing && <Form.Item name="password" label="密码" rules={[{ required: true }]}><Input.Password /></Form.Item>}
                    </div>
                </Form>
            </Modal>
        </div>
    );
}
