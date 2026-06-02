import React from 'react'
import { Routes, Route, Link } from 'react-router-dom'
import Home from './pages/Home'
import SuperAdmin from './pages/SuperAdmin'
import Merchant from './pages/Merchant'
import Staff from './pages/Staff'
import Customer from './pages/Customer'

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="p-4 bg-white shadow">
        <div className="container mx-auto flex gap-4">
          <Link to="/">Home</Link>
          <Link to="/super-admin">Super Admin</Link>
          <Link to="/merchant">Merchant</Link>
          <Link to="/staff">Staff</Link>
          <Link to="/customer">Customer</Link>
        </div>
      </header>
      <main className="container mx-auto p-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/super-admin" element={<SuperAdmin />} />
          <Route path="/merchant" element={<Merchant />} />
          <Route path="/staff" element={<Staff />} />
          <Route path="/customer" element={<Customer />} />
        </Routes>
      </main>
    </div>
  )
}
