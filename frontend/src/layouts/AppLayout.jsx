import {
  BarChartOutlined,
  FileExcelOutlined,
  FileTextOutlined,
  HomeOutlined,
  MessageOutlined,
  SendOutlined,
  SettingOutlined,
  TeamOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { Layout, Menu, Typography } from 'antd'
import { Link, Outlet, useLocation } from 'react-router-dom'

const { Header, Sider, Content } = Layout

const menuItems = [
  ['/', 'Bosh sahifa', <HomeOutlined />],
  ['/fuqarolar', 'Fuqarolar', <UserOutlined />],
  ['/excel-yuklash', 'Excel yuklash', <FileExcelOutlined />],
  ['/sms-yuborish', 'SMS yuborish', <SendOutlined />],
  ['/sms-shablonlari', 'SMS shablonlari', <MessageOutlined />],
  ['/xabarlar-tarixi', 'Xabarlar tarixi', <FileTextOutlined />],
  ['/hisobotlar', 'Hisobotlar', <BarChartOutlined />],
  ['/xodimlar', 'Xodimlar', <TeamOutlined />],
  ['/sozlamalar', 'Sozlamalar', <SettingOutlined />],
].map(([key, label, icon]) => ({ key, icon, label: <Link to={key}>{label}</Link> }))

export default function AppLayout() {
  const location = useLocation()
  return (
    <Layout className="app-shell">
      <Sider breakpoint="lg" collapsedWidth="0" width={250} className="sidebar">
        <div className="brand">Eco<span>Notify</span></div>
        <Menu theme="dark" mode="inline" selectedKeys={[location.pathname]} items={menuItems} />
      </Sider>
      <Layout>
        <Header className="topbar">
          <Typography.Text type="secondary">Chiqindi yig'ish xizmati boshqaruvi</Typography.Text>
        </Header>
        <Content className="content"><Outlet /></Content>
      </Layout>
    </Layout>
  )
}
