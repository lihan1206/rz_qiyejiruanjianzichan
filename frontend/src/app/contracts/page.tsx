'use client';
import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, DatePicker, message, Popconfirm, Space, Alert } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { contractAPI, softwareAPI } from '@/lib/api';
import dayjs from 'dayjs';

const { Option } = Select;

export default function ContractsPage() {
    const [data, setData] = useState<any[]>([]);
    const [software, setSoftware] = useState<any[]>([]);
    const [stats, setStats] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [open, setOpen] = useState(false);
    const [editing, setEditing] = useState<any>(null);
    const [form] = Form.useForm();

    const load = async () => {
        setLoading(true);
        try {
            const [ct, sw, st] = await Promise.all([contractAPI.getList(), softwareAPI.getList(), contractAPI.getStats()]);
            setData(ct.data); setSoftware(sw.data); setStats(st.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const openEdit = (record?: any) => {
        setEditing(record || null);
        if (record) {
            form.setFieldsValue({
                ...record,
                purchase_date: record.purchase_date ? dayjs(record.purchase_date) : null,
                support_period_end: record.support_period_end ? dayjs(record.support_period_end) : null,
            });
        } else {
            form.resetFields();
            form.setFieldsValue({ status: 'active', currency: 'CNY' });
        }
        setOpen(true);
    };

    const handleSave = async (values: any) => {
        const payload = {
            ...values,
            purchase_date: values.purchase_date?.toISOString(),
            support_period_end: values.support_period_end?.toISOString(),
        };
        try {
            if (editing) await contractAPI.update(editing.id, payload);
            else await contractAPI.create(payload);
            message.success(editing ? '更新成功' : '创建成功');
            setOpen(false);
            load();
        } catch (e: any) { message.error(e.response?.data?.detail || '操作失败'); }
    };

    const handleDelete = async (id: number) => {
        try { await contractAPI.delete(id); message.success('删除成功'); load(); }
        catch { message.error('删除失败'); }
    };

    const columns = [
        {
            title: '合同编号', dataIndex: 'contract_number', key: 'contract_number',
            render: (v: string) => <span style={{ fontWeight: 500, fontFamily: 'monospace' }}>{v}</span>
        },
        { title: '关联软件', dataIndex: ['software', 'name'], key: 'software' },
        { title: '供应商', dataIndex: 'vendor', key: 'vendor', width: 120 },
        {
            title: '合同金额', dataIndex: 'price', key: 'price', width: 120,
            render: (v: number) => <span style={{ color: '#1677ff', fontWeight: 500 }}>¥{v?.toLocaleString()}</span>
        },
        {
            title: '采购日期', dataIndex: 'purchase_date', key: 'purchase_date', width: 110,
            render: (v: string) => v ? dayjs(v).format('YYYY-MM-DD') : '-'
        },
        {
            title: '到期日期', dataIndex: 'support_period_end', key: 'support_period_end', width: 110,
            render: (v: string) => {
                if (!v) return '-';
                const d = dayjs(v);
                const daysLeft = d.diff(dayjs(), 'day');
                return <span style={{ color: daysLeft < 0 ? '#ff4d4f' : daysLeft < 30 ? '#fa8c16' : '#595959' }}>
                    {d.format('YYYY-MM-DD')}
                </span>;
            }
        },
        { title: '联系人', dataIndex: 'contact_person', key: 'contact_person', width: 90 },
        {
            title: '状态', dataIndex: 'status', key: 'status', width: 80,
            render: (v: string) => <span className={`badge ${v === 'active' ? 'badge-success' : v === 'expired' ? 'badge-error' : 'badge-default'}`}>
                {v === 'active' ? '有效' : v === 'expired' ? '已到期' : v === 'terminated' ? '已终止' : v}
            </span>
        },
        {
            title: '操作', key: 'action', width: 100,
            render: (_: any, record: any) => (
                <Space>
                    <Button size="small" icon={<EditOutlined />} onClick={() => openEdit(record)} />
                    <Popconfirm title="确认删除该合同？" onConfirm={() => handleDelete(record.id)} okText="确认" cancelText="取消">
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
                    <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>采购合同管理</h1>
                    <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>管理软件采购合同，跟踪合同有效期与供应商信息</p>
                </div>
                <Button type="primary" icon={<PlusOutlined />} onClick={() => openEdit()}>新增合同</Button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16, marginBottom: 20 }}>
                {[
                    { label: '合同总数', value: stats?.total || 0, color: '#1677ff' },
                    { label: '有效合同', value: stats?.active || 0, color: '#52c41a' },
                    { label: '已到期', value: stats?.expired || 0, color: '#ff4d4f' },
                    { label: '30天内到期', value: stats?.expiring_30 || 0, color: '#fa8c16' },
                ].map(s => (
                    <div key={s.label} className="stat-card">
                        <div className="value" style={{ color: s.color }}>{s.value}</div>
                        <div className="label">{s.label}</div>
                    </div>
                ))}
            </div>

            {stats?.expiring_30 > 0 && (
                <Alert type="warning" showIcon message={`⚠️ 有 ${stats.expiring_30} 个合同将在 30 天内到期，请及时处理！`} style={{ marginBottom: 16 }} />
            )}

            <div className="table-card">
                <Table columns={columns} dataSource={data} rowKey="id" loading={loading}
                    pagination={{ pageSize: 10, showTotal: t => `共 ${t} 条` }} />
            </div>

            <Modal title={editing ? '编辑合同' : '新增合同'} open={open} onCancel={() => setOpen(false)}
                onOk={() => form.submit()} width={600} destroyOnClose>
                <Form form={form} layout="vertical" onFinish={handleSave}>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                        <Form.Item name="contract_number" label="合同编号" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="software_id" label="关联软件" rules={[{ required: true }]}>
                            <Select showSearch optionFilterProp="children">
                                {software.map(s => <Option key={s.id} value={s.id}>{s.name}</Option>)}
                            </Select>
                        </Form.Item>
                        <Form.Item name="vendor" label="供应商" rules={[{ required: true }]}><Input /></Form.Item>
                        <Form.Item name="price" label="合同金额（元）" rules={[{ required: true }]}><Input type="number" /></Form.Item>
                        <Form.Item name="purchase_date" label="采购日期">
                            <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />
                        </Form.Item>
                        <Form.Item name="support_period_end" label="支持到期日">
                            <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />
                        </Form.Item>
                        <Form.Item name="contact_person" label="联系人"><Input /></Form.Item>
                        <Form.Item name="contact_phone" label="联系电话"><Input /></Form.Item>
                        <Form.Item name="status" label="状态">
                            <Select>
                                <Option value="active">有效</Option>
                                <Option value="expired">已到期</Option>
                                <Option value="terminated">已终止</Option>
                            </Select>
                        </Form.Item>
                    </div>
                    <Form.Item name="notes" label="备注"><Input.TextArea rows={3} /></Form.Item>
                </Form>
            </Modal>
        </div>
    );
}
