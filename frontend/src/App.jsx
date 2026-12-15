import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './layouts/AppLayout'
import DashboardPage from './pages/DashboardPage'
import PlaceholderPage from './pages/PlaceholderPage'

const pages = [
  ['fuqarolar', 'Fuqarolar'],
  ['excel-yuklash', 'Excel yuklash'],
  ['sms-yuborish', 'SMS yuborish'],
  ['sms-shablonlari', 'SMS shablonlari'],
  ['xabarlar-tarixi', 'Xabarlar tarixi'],
  ['hisobotlar', 'Hisobotlar'],
  ['xodimlar', 'Xodimlar'],
  ['sozlamalar', 'Sozlamalar'],
]

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<DashboardPage />} />
        {pages.map(([path, title]) => (
          <Route key={path} path={`/${path}`} element={<PlaceholderPage title={title} />} />
        ))}
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
