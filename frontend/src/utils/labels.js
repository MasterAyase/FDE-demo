// 角色首页、标签与格式化工具

export const ROLE_HOME = {
  park: '/',
  demander: '/demand',
  provider: '/orders',
  admin: '/admin',
}

export const ROLE_LABEL = {
  park: '门户展示',
  admin: '系统管理员',
  demander: '需求方',
  provider: '接单方',
}

export const DEMAND_STATUS = {
  pending: { label: '待跟进', type: 'info' },
  following: { label: '跟进中', type: 'warning' },
  matched: { label: '已匹配', type: 'success' },
  closed: { label: '已关闭', type: 'info' },
}

export const ORDER_STATUS = {
  open: { label: '待接单', type: 'info' },
  in_progress: { label: '进行中', type: 'warning' },
  completed: { label: '待验收', type: 'warning' },
  accepted: { label: '已验收', type: 'success' },
}

export function formatMoney(v) {
  return '¥' + Number(v || 0).toLocaleString('zh-CN')
}

export function formatBudget(min, max) {
  const a = min != null ? Number(min) : null
  const b = max != null ? Number(max) : null
  if (a == null && b == null) return '预算面议'
  if (a != null && b == null) return `¥${a.toLocaleString('zh-CN')} 起`
  if (a == null && b != null) return `不超过 ¥${b.toLocaleString('zh-CN')}`
  return `¥${a.toLocaleString('zh-CN')} - ¥${b.toLocaleString('zh-CN')}`
}

export function formatDate(s) {
  return s ? String(s).slice(0, 10) : '—'
}
