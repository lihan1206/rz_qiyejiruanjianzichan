'use client';
import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, Switch, message, Popconfirm, Space, Badge, List, Tag } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined, BellOutlined, CheckOutlined } from '@ant-design/icons';
import { alertAPI } from '@/lib/api';
import dayjs from 'dayjs';

const { Option } = Select;

export default function AlertsPage() {
    const [rules, setRules] = useState<any[]>([]);
    const [notifications, setNotifications] = useState<any[]>([]);
    const [ruleOpen, setRuleOpen] = useState(false);
    const [editingRule, setEditingRule] = useState<any>(null);
    const [ruleForm] = Form.useForm();
    const [loading, setLoading] = useState(false);

    const load = async () => {
        setLoading(true);
        try {
            const [r, n] = await Promise.all([alertAPI.getRules(), alertAPI.getNotifications()]);
            setRules(r.data);
            setNotifications(n.data);
        } catch { message.error('加载失败'); }
        finally { setLoading(false); }
    };

    useEffect(() => { load(); }, []);

    const openRuleEdit = (record?: any) => {
        setEditingRule(record || null);
        ruleForm.setFieldsValue(record || { is_active: true, condition_type: 'lt', notification_method: 'system' });
        setRuleOpen(true);
    };

    const handleSaveRule = async (values: any) => {
        try {
            if (editingRule) await alertAPI.updateRule(editingRule.id, values);
            else await alertAPI.createRule(values);
            message.success(editingRule ? '更新成功' : '创建成功');
            setRuleOpen(false);
            load();
        } catch (e: any) { message.error(e.response?.data?.detail || '操作失败'); }
    };

    const handleDeleteRule = async (id: number) => {
        try { await alertAPI.deleteRule(id); message.success('删除成功'); load(); }
        catch { message.error('删除失败'); }
    };

    const handleMarkRead = async (id: number) => {
        try { await alertAPI.markRead(id); load(); }
        catch { message.error('操作失败'); }
    };

    const handleMarkAllRead = async () => {
        try { await alertAPI.markAllRead(); message.success('已全部标记为已读'); load(); }
        catch { message.error('操作失败'); }
    };

    const typeConfig: Record<string, { label: string; cls: string }> = {
        warning: { label: '预警', cls: 'badge-warning' },
        error: { label: '告警', cls: 'badge-error' },
        info: { label: '通知', cls: 'badge-info' },
    };

    const ruleTypeLabels: Record<string, string> = {
        license_expiry: '许可到期', usage_rate: '使用率超限',
        unauthorized_use: '未授权使用', contract_expiry: '合同到期'
    };

    const ruleColumns = [
        { title: '规则名称', dataIndex: 'name', key: 'name', render: (v: string) => <span style={{ fontWeight: 500 }}>{v}</span> },
        {
            title: '规则类型', dataIndex: 'rule_type', key: 'rule_type',
            render: (v: string) => <Tag color="blue">{ruleTypeLabels[v] || v}</Tag>
        },
        {
            title: '触发条件', key: 'condition',
            render: (_: any, r: any) => `${r.condition_type === 'lt' ? '<' : r.condition_type === 'gt' ? '>' : '='} ${r.threshold}`
        },
        {
            title: '通知方式', dataIndex: 'notification_method', key: 'notification_method',
            render: (v: string) => ({ email: '📧 邮件', sms: '📱 短信', system: '🔔 系统' }[v] || v)
        },
        {
            title: '启用', dataIndex: 'is_active', key: 'is_active',
            render: (v: boolean) => <Badge status={v ? 'success' : 'default'} text={v ? '启用' : '停用'} />
        },
        {
            title: '操作', key: 'action', width: 100,
            render: (_: any, record: any) => (
                <Space>
                    <Button size="small" icon={<EditOutlined />} onClick={() => openRuleEdit(record)} />
                    <Popconfirm title="确认删除？" onConfirm={() => handleDeleteRule(record.id)} okText="确认" cancelText="取消">
                        <Button size="small" danger icon={<DeleteOutlined />} />
                    </Popconfirm>
                </Space>
            )
        },
    ];

    const unreadCount = notifications.filter(n => !n.is_read).length;

    return (
        <div className="page-content">
            <div style={{ marginBottom: 20 }}>
                <h1 style={{ fontSize: 22, fontWeight: 700, color: '#1a1a2e', margin: 0 }}>通知与预警</h1>
                <p style={{ color: '#8c8c8c', margin: '4px 0 0', fontSize: 13 }}>配置预警规则，查看系统通知与告警</p>
            </div>

            {/* Notifications */}
            <div className="table-card" style={{ marginBottom: 20 }}>
                <div className="table-card-header">
                    <h3 style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <BellOutlined />
                        消息通知
                        {unreadCount > 0 && (
                            <Badge count={unreadCount} size="small" style={{ marginLeft: 4 }} />
                        )}
                    </h3>
                    {unreadCount > 0 && (
                        <Button size="small" type="link" icon={<CheckOutlined />} onClick={handleMarkAllRead}>全部已读</Button>
                    )}
                </div>
                <List
                    loading={loading}
                    dataSource={notifications}
                    style={{ padding: '0 16px' }}
                    renderItem={(item: any) => {
                        const cfg = typeConfig[item.notification_type] || { label: item.notification_type, cls: 'badge-info' };
                        return (
                            <List.Item
                                key={item.id}
                                style={{
                                    background: item.is_read ? '#fff' : '#f0f7ff',
                                    padding: '12px 8px',
                                    borderRadius: 8,
                                    marginBottom: 4,
                                    borderLeft: item.is_read ? '3px solid transparent' : '3px solid #1677ff',
                                }}
                                actions={[
                                    !item.is_read && (
                                        <Button key="read" size="small" type="link" onClick={() => handleMarkRead(item.id)}>
                                            标记已读
                                        </Button>
                                    )
                                ].filter(Boolean)}
                            >
                                <List.Item.Meta
                                    title={
                                        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                                            <span className={`badge ${cfg.cls}`}>{cfg.label}</span>
                                            <span style={{ fontWeight: item.is_read ? 400 : 600 }}>{item.title}</span>
                                        </div>
                                    }
                                    description={
                                        <div>
                                            <div style={{ color: '#595959', marginBottom: 4 }}>{item.content}</div>
                                            <div style={{ color: '#bfbfbf', fontSize: 11 }}>{dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}</div>
                                        </div>
                                    }
                                />
                            </List.Item>
                        );
                    }}
                />
            </div>

            {/* Warning Rules */}
            <div className="table-card">
                <div className="table-card-header">
                    <h3>预警规则配置</h3>
                    <Button type="primary" size="small" icon={<PlusOutlined />} onClick={() => openRuleEdit()}>新建规则</Button>
                </div>
                <Table columns={ruleColumns} dataSource={rules} rowKey="id" loading={loading} pagination={false} />
            </div>

            <Modal title={editingRule ? '编辑规则' : '新建预警规则'} open={ruleOpen}
                onCancel={() => setRuleOpen(false)} onOk={() => ruleForm.submit()} destroyOnClose>
                <Form form={ruleForm} layout="vertical" onFinish={handleSaveRule}>
                    <Form.Item name="name" label="规则名称" rules={[{ required: true }]}><Input /></Form.Item>
                    <Form.Item name="rule_type" label="规则类型" rules={[{ required: true }]}>
                        <Select>
                            <Option value="license_expiry">许可到期</Option>
                            <Option value="usage_rate">使用率超限</Option>
                            <Option value="unauthorized_use">未授权使用</Option>
                            <Option value="contract_expiry">合同到期</Option>
                        </Select>
                    </Form.Item>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                        <Form.Item name="condition_type" label="条件">
                            <Select>
                                <Option value="lt">小于 (&lt;)</Option>
                                <Option value="gt">大于 (&gt;)</Option>
                                <Option value="eq">等于 (=)</Option>
                            </Select>
                        </Form.Item>
                        <Form.Item name="threshold" label="阈值" rules={[{ required: true }]}><Input type="number" /></Form.Item>
                    </div>
                    <Form.Item name="notification_method" label="通知方式">
                        <Select>
                            <Option value="system">系统通知</Option>
                            <Option value="email">邮件</Option>
                            <Option value="sms">短信</Option>
                        </Select>
                    </Form.Item>
                    <Form.Item name="is_active" label="启用" valuePropName="checked">
                        <Switch />
                    </Form.Item>
                </Form>
            </Modal>
        </div>
    );
}
