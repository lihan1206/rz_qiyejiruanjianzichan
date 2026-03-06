'use client';
import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, message, Popconfirm, Space, Tag, Badge } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { deviceAPI, userAPI } from '@/lib/api';

const { Option } = Select;

export default function DevicesPage() {
    const [data, setData] = useState<any[]>([]);
    const [users, setUsers] = useState<any[]>([]);
    const [stats, setStats] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<any>(null);
    const [form] = Form.useForm();

    const load = async () => {
        setLoading(true);
        try {
            const [devs, usrs, st] = await Promise.all([deviceAPI.getList(), userAPI.getList(), deviceAPI.getStats()]);
            setData(devs.data);
            setUsers(usrs.data);
            setStats(st.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const openEdit = (record?: any) => {
        setEditing(record || null);
        form.setFieldsValue(record || { status: 'online' });
        setOpen(true);
    };

    const handleSave = async (values: any) => {
        try {
            if (editing) await deviceAPI.update(editing.id, values);
            else await deviceAPI.create(values);
            message.success(editing ? '更新成功' : '创建成功');
            setOpen(false);
            load();
        } catch (e: any) { message.error(e.response?.data?.detail || '操作失败'); }
    };

    const handleDelete = async (id: number) => {
        try { await deviceAPI.delete(id); message.success('删除成功'); load(); }
        catch { message.error('删除失败'); }
    };

    const statusBadge: Record<string, any> = {
        online: { status: 'success', text: '在线' },
        offline: { status: 'default', text: '离线' },
        inactive: { status: 'error', text: '停用' },
    };

    const columns = [
        { title: '设备名称', dataIndex: 'name', key: 'name', render: (v: string) => <span style={{ fontWeight: 500 }}>{v}</span> },
        {
            title: '类型', dataIndex: 'device_type', key: 'device_type', width: 90,
            render: (v: string) => <Tag color="geekblue">{v}</Tag>
        },
        { title: 'IP地址', dataIndex: 'ip_address', key: 'ip_address', width: 140 },
        { title: 'MAC地址', dataIndex: 'mac_address', key: 'mac_address', width: 150 },
        { title: '操作系统', dataIndex: 'os_info', key: 'os_info', width: 150, ellipsis: true },
        { title: '归属部门', dataIndex: 'department', key: 'department', width: 100 },
        { title: '负责人', dataIndex: ['owner', 'full_name'], key: 'owner', width: 90 },
        {
            title: '状态', dataIndex: 'status', key: 'status', width: 80,
            render: (v: string) => {
                const cfg = statusBadge[v] || { status: 'default', text: v };
                return <Badge status={cfg.status} text={cfg.text} />;
            }
        },
        {
            title: '操作', key: 'action', width: 100,
            render: (_: any, record: any) => (
                <Space>
                    <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)} />
                    <Popconfirm title="确认删除该设备？" onConfirm={() => handleDelete(record.id)} okText="确认" cancelText="取消">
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
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>设备管理</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>管理企业终端设备，含服务器、PC、笔记本及虚拟机</p>
                </div>
                <Button type="primary" icon={<PlusOutlined />} onClick={() => openEdit()}>新增设备</Button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 20 }}>
                {[
                    { label: '设备总数', value: stats?.total || 0, color: '#1677ff' },
                    { label: '在线设备', value: stats?.online || 0, color: '#52c41a' },
                    { label: '离线设备', value: stats?.offline || 0, color: '#8c8c8c' },
                    { label: '停用设备', value: stats?.inactive || 0, color: '#ff4d4f' },
                ].map(s => (
                    <div key={s.label} className="stat-card">
                        <div className="value" style={{ color: s.color }}>{s.value}</div>
                        <div className="label">{s.label}</div>
                    </div>
                ))}
            </div>

            <div className="table-card">
                <Table columns={columns} dataSource={data} rowKey="id" loading={loading}
                    pagination={{ pageSize: 10, showTotal: t => `共 ${t} 条` }} />
            </div>

            <Modal title={editing ? '编辑设备' : '新增设备'} open={open} onCancel={() => setOpen(false)}
                onOk={() => form.submit()} width={560} destroyOnClose>
                <Form form={form} layout="vertical" onFinish={handleSave}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                        <Form.Item name="name" label="设备名称" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="device_type" label="设备类型" rules={[{ required: true }]}>
                            <Select>
                                <Option value="服务器">服务器</Option>
                                <Option value="PC">PC</Option>
                                <Option value="笔记本">笔记本</Option>
                                <Option value="虚拟机">虚拟机</Option>
                            </Select>
                        </Form.Item>
                        <Form.Item name="ip_address" label="IP地址"><Input /></Form.Item>
                        <Form.Item name="mac_address" label="MAC地址"><Input /></Form.Item>
                        <Form.Item name="os_info" label="操作系统"><Input /></Form.Item>
                        <Form.Item name="department" label="归属部门"><Input /></Form.Item>
                        <Form.Item name="owner_id" label="负责人">
                            <Select allowClear placeholder="选择负责人">
                                {users.map(u => <Option key={u.id} value={u.id}>{u.full_name} ({u.department})</Option>)}
                            </Select>
                        </Form.Item>
                        <Form.Item name="status" label="状态">
                            <Select>
                                <Option value="online">在线</Option>
                                <Option value="offline">离线</Option>
                                <Option value="inactive">停用</Option>
                            </Select>
                        </Form.Item>
                    </div>
                </Form>
            </Modal>
        </div>
    );
}
