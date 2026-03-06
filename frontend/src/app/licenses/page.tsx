'use client';
import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, DatePicker, message, Popconfirm, Space, Progress, Tag, Alert } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { licenseAPI, softwareAPI } from '@/lib/api';
import dayjs from 'dayjs';

const { Option } = Select;

export default function LicensesPage() {
    const [data, setData] = useState<any[]>([]);
    const [software, setSoftware] = useState<any[]>([]);
    const [expiring, setExpiring] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<any>(null);
    const [form] = Form.useForm();
    const [stats, setStats] = useState<any>(null);

    const load = async () => {
        setLoading(true);
        try {
            const [lic, sw, exp, st] = await Promise.all([
                licenseAPI.getList(),
                softwareAPI.getList(),
                licenseAPI.getExpiring(30),
                licenseAPI.getStats(),
            ]);
            setData(lic.data);
            setSoftware(sw.data);
            setExpiring(exp.data);
            setStats(st.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const openEdit = (record?: any) => {
        setEditing(record || null);
        if (record) {
            form.setFieldsValue({ ...record, expiry_date: record.expiry_date ? dayjs(record.expiry_date) : null });
        } else {
            form.resetFields();
            form.setFieldsValue({ status: 'valid', license_type: '浮动许可', used_quantity: 0 });
        }
        setOpen(true);
    };

    const handleSave = async (values: any) => {
        const payload = { ...values, expiry_date: values.expiry_date?.toISOString() };
        try {
            if (editing) await licenseAPI.update(editing.id, payload);
            else await licenseAPI.create(payload);
            message.success(editing ? '更新成功' : '创建成功');
            setOpen(false);
            load();
        } catch (e: any) { message.error(e.response?.data?.detail || '操作失败'); }
    };

    const handleDelete = async (id: number) => {
        try { await licenseAPI.delete(id); message.success('删除成功'); load(); }
        catch { message.error('删除失败'); }
    };

    const getUsageColor = (rate: number) => rate >= 95 ? '#ff4d4f' : rate >= 80 ? '#faad14' : '#52c41a';

    const columns = [
        {
            title: '关联软件', dataIndex: ['software', 'name'], key: 'software',
            render: (v: string) => <span style={{ fontWeight: 500 }}>{v || '-'}</span>
        },
        {
            title: '许可类型', dataIndex: 'license_type', key: 'license_type',
            render: (v: string) => <Tag color="blue">{v}</Tag>
        },
        { title: '授权数量', dataIndex: 'quantity', key: 'quantity', width: 90 },
        {
            title: '使用情况', key: 'usage', width: 160,
            render: (_: any, r: any) => {
                const rate = r.quantity > 0 ? (r.used_quantity / r.quantity * 100) : 0;
                return (
                    <div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#8c8c8c', marginBottom: 3 }}>
                            <span>{r.used_quantity}/{r.quantity}</span>
                            <span style={{ color: getUsageColor(rate) }}>{rate.toFixed(0)}%</span>
                        </div>
                        <Progress percent={rate} showInfo={false} strokeColor={getUsageColor(rate)} size="small" />
                    </div>
                );
            }
        },
        { title: '授权方式', dataIndex: 'auth_method', key: 'auth_method', width: 90 },
        {
            title: '到期日期', dataIndex: 'expiry_date', key: 'expiry_date', width: 120,
            render: (v: string) => {
                if (!v) return '-';
                const d = dayjs(v);
                const daysLeft = d.diff(dayjs(), 'day');
                return (
                    <span style={{ color: daysLeft < 0 ? '#ff4d4f' : daysLeft < 30 ? '#fa8c16' : '#595959' }}>
                        {d.format('YYYY-MM-DD')}
                    </span>
                );
            }
        },
        {
            title: '状态', dataIndex: 'status', key: 'status', width: 80,
            render: (v: string) => <span className={`badge ${v === 'valid' ? 'badge-success' : v === 'expired' ? 'badge-error' : 'badge-default'}`}>
                {v === 'valid' ? '有效' : v === 'expired' ? '已过期' : '已撤销'}
            </span>
        },
        {
            title: '操作', key: 'action', width: 100,
            render: (_: any, record: any) => (
                <Space>
                    <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)} />
                    <Popconfirm title="确认删除？" onConfirm={() => handleDelete(record.id)} okText="确认" cancelText="取消">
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
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>许可证管理</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>管理软件许可证授权、到期预警与使用状态</p>
                </div>
                <Button type="primary" icon={<PlusOutlined />} onClick={() => openEdit()}>新增许可证</Button>
            </div>

            {/* Stats */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 20 }}>
                {[
                    { label: '总许可数', value: stats?.total || 0, color: '#1677ff' },
                    { label: '有效许可', value: stats?.valid || 0, color: '#52c41a' },
                    { label: '已过期', value: stats?.expired || 0, color: '#ff4d4f' },
                    { label: '30天内到期', value: stats?.expiring_30 || 0, color: '#fa8c16' },
                ].map(s => (
                    <div key={s.label} className="stat-card">
                        <div className="value" style={{ color: s.color }}>{s.value}</div>
                        <div className="label">{s.label}</div>
                    </div>
                ))}
            </div>

            {/* Expiring Alert */}
            {expiring.length > 0 && (
                <Alert
                    type="warning"
                    showIcon
                    message={`⚠️ 有 ${expiring.length} 个许可证将在 30 天内到期，请尽快处理！`}
                    style={{ marginBottom: 16 }}
                />
            )}

            <div className="table-card">
                <Table columns={columns} dataSource={data} rowKey="id" loading={loading}
                    pagination={{ pageSize: 10, showTotal: t => `共 ${t} 条` }} />
            </div>

            <Modal title={editing ? '编辑许可证' : '新增许可证'} open={open} onCancel={() => setOpen(false)}
                onOk={() => form.submit()} width={600} destroyOnClose>
                <Form form={form} layout="vertical" onFinish={handleSave}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                        <Form.Item name="software_id" label="关联软件" rules={[{ required: true }]}>
                            <Select showSearch optionFilterProp="children" placeholder="选择软件">
                                {software.map(s => <Option key={s.id} value={s.id}>{s.name}</Option>)}
                            </Select>
                        </Form.Item>
                        <Form.Item name="license_type" label="许可类型" rules={[{ required: true }]}>
                            <Select>
                                <Option value="浮动许可">浮动许可</Option>
                                <Option value="单机许可">单机许可</Option>
                                <Option value="浮动授权池">浮动授权池</Option>
                            </Select>
                        </Form.Item>
                        <Form.Item name="quantity" label="授权数量" rules={[{ required: true }]}><Input type="number" /></Form.Item>
                        <Form.Item name="used_quantity" label="已用数量"><Input type="number" /></Form.Item>
                        <Form.Item name="auth_method" label="授权方式">
                            <Select>
                                <Option value="用户">用户</Option>
                                <Option value="设备">设备</Option>
                                <Option value="IP">IP地址</Option>
                                <Option value="MAC地址">MAC地址</Option>
                            </Select>
                        </Form.Item>
                        <Form.Item name="expiry_date" label="到期日期">
                            <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />
                        </Form.Item>
                        <Form.Item name="status" label="状态">
                            <Select>
                                <Option value="valid">有效</Option>
                                <Option value="expired">已过期</Option>
                                <Option value="revoked">已撤销</Option>
                            </Select>
                        </Form.Item>
                    </div>
                    <Form.Item name="license_key" label="许可证密钥"><Input.TextArea rows={2} /></Form.Item>
                    <Form.Item name="serial_number" label="序列号"><Input /></Form.Item>
                    <Form.Item name="notes" label="备注"><Input.TextArea rows={2} /></Form.Item>
                </Form>
            </Modal>
        </div>
    );
}
