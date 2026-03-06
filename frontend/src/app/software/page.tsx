'use client';
import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, message, Popconfirm, Tag, Space, Tooltip, Upload } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, UploadOutlined, SearchOutlined } from '@ant-design/icons';
import { softwareAPI } from '@/lib/api';

const { Option } = Select;

const categoryColors: Record<string, string> = {
    '办公软件': 'blue', '开发工具': 'purple', '数据库': 'cyan',
    '安全软件': 'red', '设计软件': 'magenta', '企业管理': 'orange',
    '数据分析': 'geekblue', '协作工具': 'green', '操作系统': 'gold',
    '虚拟化': 'lime', '项目管理': 'volcano', '网络安全': 'red', '其他': 'default'
};

export default function SoftwarePage() {
    const [data, setData] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<any>(null);
    const [form] = Form.useForm();
    const [filters, setFilters] = useState({ name: '', category: '', status: '' });

    const load = async () => {
        setLoading(true);
        try {
            const res = await softwareAPI.getList({ ...filters });
            setData(res.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const openEdit = (record?: any) => {
        setEditing(record || null);
        form.setFieldsValue(record || { status: 'active', lifecycle_status: 'deployed' });
        setOpen(true);
    };

    const handleSave = async (values: any) => {
        try {
            if (editing) await softwareAPI.update(editing.id, values);
            else await softwareAPI.create(values);
            message.success(editing ? '更新成功' : '创建成功');
            setOpen(false);
            load();
        } catch (e: any) {
            message.error(e.response?.data?.detail || '操作失败');
        }
    };

    const handleDelete = async (id: number) => {
        try {
            await softwareAPI.delete(id);
            message.success('删除成功');
            load();
        } catch { message.error('删除失败'); }
    };

    const columns = [
        { title: '软件名称', dataIndex: 'name', key: 'name', render: (v: string) => <span style={{ fontWeight: 500 }}>{v}</span> },
        { title: '版本', dataIndex: 'version', key: 'version', width: 100 },
        { title: '厂商', dataIndex: 'vendor', key: 'vendor', width: 120 },
        {
            title: '分类', dataIndex: 'category', key: 'category', width: 110,
            render: (v: string) => <Tag color={categoryColors[v] || 'default'}>{v}</Tag>
        },
        {
            title: '状态', dataIndex: 'status', key: 'status', width: 90,
            render: (v: string) => (
                <span className={`badge ${v === 'active' ? 'badge-success' : 'badge-default'}`}>
                    {v === 'active' ? '启用' : '停用'}
                </span>
            )
        },
        {
            title: '生命周期', dataIndex: 'lifecycle_status', key: 'lifecycle_status', width: 100,
            render: (v: string) => {
                const map: Record<string, [string, string]> = {
                    procured: ['采购', 'badge-info'], deployed: ['部署', 'badge-success'],
                    retired: ['停用', 'badge-warning'], discontinued: ['下架', 'badge-error']
                };
                const [label, cls] = map[v] || [v, 'badge-default'];
                return <span className={`badge ${cls}`}>{label}</span>;
            }
        },
        {
            title: '操作', key: 'action', width: 100,
            render: (_: any, record: any) => (
                <Space>
                    <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)} />
                    <Popconfirm title="确认删除该软件？" onConfirm={() => handleDelete(record.id)} okText="确认" cancelText="取消">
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
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>企业级软件资产管理及许可合规系统</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>管理企业所有软件信息、版本与生命周期</p>
                </div>
                <Space>
                    <Upload
                        accept=".csv"
                        showUploadList={false}
                        customRequest={async ({ file }) => {
                            try {
                                await softwareAPI.importCsv(file as File);
                                message.success('导入成功');
                                load();
                            } catch { message.error('导入失败'); }
                        }}
                    >
                        <Button icon={<UploadOutlined />}>批量导入</Button>
                    </Upload>
                    <Button type="primary" icon={<PlusOutlined />} onClick={() => openEdit()}>新增软件</Button>
                </Space>
            </div>

            {/* Filters */}
            <div style={{ display: 'flex', gap: 12, marginBottom: 16 }}>
                <Input
                    placeholder="搜索软件名称"
                    prefix={<SearchOutlined />}
                    style={{ width: 200 }}
                    value={filters.name}
                    onChange={e => setFilters(f => ({ ...f, name: e.target.value }))}
                    onPressEnter={load}
                    allowClear
                    onClear={load}
                />
                <Select placeholder="软件分类" style={{ width: 140 }} allowClear onChange={v => setFilters(f => ({ ...f, category: v || '' }))} onClear={load}>
                    {Object.keys(categoryColors).map(c => <Option key={c} value={c}>{c}</Option>)}
                </Select>
                <Select placeholder="状态" style={{ width: 120 }} allowClear onChange={v => setFilters(f => ({ ...f, status: v || '' }))} onClear={load}>
                    <Option value="active">启用</Option>
                    <Option value="inactive">停用</Option>
                </Select>
                <Button type="primary" onClick={load} icon={<SearchOutlined />}>查询</Button>
            </div>

            <div className="table-card">
                <Table
                    columns={columns}
                    dataSource={data}
                    rowKey="id"
                    loading={loading}
                    pagination={{ pageSize: 10, showTotal: (t) => `共 ${t} 条` }}
                />
            </div>

            <Modal
                title={editing ? '编辑软件' : '新增软件'}
                open={open}
                onCancel={() => setOpen(false)}
                onOk={() => form.submit()}
                width={560}
                destroyOnClose
            >
                <Form form={form} layout="vertical" onFinish={handleSave}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                        <Form.Item name="name" label="软件名称" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="version" label="版本号" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="vendor" label="厂商" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="category" label="分类" rules={[{ required: true }]}>
                            <Select>
                                {Object.keys(categoryColors).map(c => <Option key={c} value={c}>{c}</Option>)}
                            </Select>
                        </Form.Item>
                        <Form.Item name="status" label="状态">
                            <Select><Option value="active">启用</Option><Option value="inactive">停用</Option></Select>
                        </Form.Item>
                        <Form.Item name="lifecycle_status" label="生命周期">
                            <Select>
                                <Option value="procured">采购中</Option>
                                <Option value="deployed">已部署</Option>
                                <Option value="retired">已停用</Option>
                                <Option value="discontinued">已下架</Option>
                            </Select>
                        </Form.Item>
                    </div>
                    <Form.Item name="description" label="功能描述">
                        <Input.TextArea rows={3} />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    );
}
