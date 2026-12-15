import { Card, Typography } from 'antd'

export default function PlaceholderPage({ title }) {
  return (
    <Card>
      <Typography.Title level={2}>{title}</Typography.Title>
      <Typography.Paragraph type="secondary">Bu bo'lim tez orada tayyor bo'ladi.</Typography.Paragraph>
    </Card>
  )
}
