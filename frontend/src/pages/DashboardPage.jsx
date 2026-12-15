import { Card, Col, Row, Typography } from 'antd'

const stats = [
  ['Fuqarolar', '—'],
  ['Yuborilgan SMS', '—'],
  ['Yetkazilgan xabarlar', '—'],
]

export default function DashboardPage() {
  return (
    <div>
      <Typography.Title level={2}>Bosh sahifa</Typography.Title>
      <Typography.Paragraph type="secondary">
        EcoNotify boshqaruv paneliga xush kelibsiz.
      </Typography.Paragraph>
      <Row gutter={[16, 16]}>
        {stats.map(([label, value]) => (
          <Col xs={24} sm={12} lg={8} key={label}>
            <Card><Typography.Text type="secondary">{label}</Typography.Text><div className="stat-value">{value}</div></Card>
          </Col>
        ))}
      </Row>
    </div>
  )
}
