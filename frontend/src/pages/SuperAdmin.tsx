import React, { useEffect, useState } from 'react'
import { fetchJson, postJson } from '../lib/api'
import AnalyticsCard from '../components/AnalyticsCard'

interface PlatformMetrics {
  total_customers: number
  active_merchants: number
  platform_revenue: number
  subscription_growth_last_30d: number
  merchant_churn: number
  top_performing_merchants: Array<{ merchant_name: string; revenue: number }>
}

interface Tenant {
  id: string
  name: string
  email: string
  phone: string
  status: string
  plan: string
  created_at: string
}

export default function SuperAdmin() {
  const [metrics, setMetrics] = useState<PlatformMetrics | null>(null)
  const [tenants, setTenants] = useState<Tenant[]>([])
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'analytics' | 'tenants' | 'billing'>('analytics')
  const [newTenantForm, setNewTenantForm] = useState({ name: '', email: '', phone: '', plan: 'basic' })
  const [showNewTenantForm, setShowNewTenantForm] = useState(false)

  useEffect(() => {
    fetchJson('/api/v1/analytics/platform')
      .then(setMetrics)
      .catch((err) => setError(err.message))
  }, [])

  const createTenant = async () => {
    try {
      const res = await postJson('/api/v1/onboarding/merchant/register', {
        business_name: newTenantForm.name,
        owner_email: newTenantForm.email,
        phone: newTenantForm.phone,
        subscription_plan: newTenantForm.plan,
      })
      setTenants([...tenants, { id: res.id, ...newTenantForm, status: 'active', created_at: new Date().toISOString() }])
      setNewTenantForm({ name: '', email: '', phone: '', plan: 'basic' })
      setShowNewTenantForm(false)
    } catch (err: any) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="mb-8 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Super Admin Dashboard</p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">Platform Control Center</h1>
          <p className="mt-3 max-w-2xl text-slate-500">
            Manage merchants, subscriptions, billing, and platform analytics.
          </p>
        </div>
      </div>

      {error ? <div className="rounded-3xl bg-rose-50 p-4 text-rose-700">{error}</div> : null}

      <div className="flex gap-3 border-b border-slate-200">
        <button onClick={() => setActiveTab('analytics')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'analytics' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Analytics
        </button>
        <button onClick={() => setActiveTab('tenants')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'tenants' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Merchants
        </button>
        <button onClick={() => setActiveTab('billing')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'billing' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Billing
        </button>
      </div>

      {activeTab === 'analytics' && (
        <>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            <AnalyticsCard label="Total Customers" value={metrics?.total_customers ?? '-'} />
            <AnalyticsCard label="Active Merchants" value={metrics?.active_merchants ?? '-'} />
            <AnalyticsCard label="Platform Revenue" value={metrics ? `Rs ${metrics.platform_revenue}` : '-'} />
            <AnalyticsCard label="New Subs (30d)" value={metrics?.subscription_growth_last_30d ?? '-'} />
            <AnalyticsCard label="Merchant Churn" value={metrics?.merchant_churn ?? '-'} />
          </div>

          <section className="mt-8 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-900">Top Performing Merchants</h2>
            <p className="mt-1 text-sm text-slate-500">Revenue leaders in the last 30 days.</p>
            <div className="mt-4 space-y-2">
              {metrics?.top_performing_merchants?.map((merchant) => (
                <div key={merchant.merchant_name} className="flex items-center justify-between rounded-lg border border-slate-100 p-3">
                  <p className="font-medium text-slate-900">{merchant.merchant_name}</p>
                  <p className="text-slate-600">Rs {merchant.revenue}</p>
                </div>
              ))}
            </div>
          </section>
        </>
      )}

      {activeTab === 'tenants' && (
        <div className="mt-8">
          <div className="mb-6 flex items-center justify-between">
            <h2 className="text-2xl font-semibold text-slate-900">Merchant Accounts</h2>
            <button onClick={() => setShowNewTenantForm(!showNewTenantForm)} className="rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700">
              {showNewTenantForm ? 'Cancel' : '+ Add Merchant'}
            </button>
          </div>

          {showNewTenantForm && (
            <div className="mb-6 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="text-lg font-semibold text-slate-900">Create New Merchant</h3>
              <div className="mt-6 grid gap-4 md:grid-cols-2">
                <div>
                  <label className="block text-sm font-medium text-slate-600">Business Name</label>
                  <input value={newTenantForm.name} onChange={(e) => setNewTenantForm({ ...newTenantForm, name: e.target.value })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-600">Email</label>
                  <input type="email" value={newTenantForm.email} onChange={(e) => setNewTenantForm({ ...newTenantForm, email: e.target.value })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-600">Phone</label>
                  <input value={newTenantForm.phone} onChange={(e) => setNewTenantForm({ ...newTenantForm, phone: e.target.value })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-600">Plan</label>
                  <select value={newTenantForm.plan} onChange={(e) => setNewTenantForm({ ...newTenantForm, plan: e.target.value })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3">
                    <option value="basic">Basic</option>
                    <option value="pro">Pro</option>
                    <option value="enterprise">Enterprise</option>
                  </select>
                </div>
              </div>
              <button onClick={createTenant} className="mt-6 rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700">
                Create Merchant
              </button>
            </div>
          )}

          <div className="space-y-3">
            {tenants.length > 0 ? (
              tenants.map((tenant) => (
                <div key={tenant.id} className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4">
                  <div>
                    <p className="font-semibold text-slate-900">{tenant.name}</p>
                    <p className="text-sm text-slate-500">{tenant.email}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-slate-900">{tenant.plan.toUpperCase()}</p>
                    <p className="mt-1 text-xs text-slate-500">{tenant.status}</p>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-slate-500">No merchants created yet.</p>
            )}
          </div>
        </div>
      )}

      {activeTab === 'billing' && (
        <div className="mt-8">
          <h2 className="text-2xl font-semibold text-slate-900">Subscription Billing</h2>
          <div className="mt-6 grid gap-6 md:grid-cols-3">
            <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <p className="text-sm font-semibold text-slate-400">Monthly Recurring Revenue</p>
              <p className="mt-4 text-3xl font-semibold text-slate-900">Rs {metrics?.platform_revenue || 0}</p>
            </div>
            <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <p className="text-sm font-semibold text-slate-400">Active Subscriptions</p>
              <p className="mt-4 text-3xl font-semibold text-slate-900">{metrics?.active_merchants || 0}</p>
            </div>
            <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
              <p className="text-sm font-semibold text-slate-400">Growth (30d)</p>
              <p className="mt-4 text-3xl font-semibold text-slate-900">+{metrics?.subscription_growth_last_30d || 0}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
