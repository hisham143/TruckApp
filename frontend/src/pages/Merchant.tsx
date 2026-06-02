import React, { useEffect, useState } from 'react'
import { fetchJson, postJson } from '../lib/api'
import AnalyticsCard from '../components/AnalyticsCard'

interface MerchantMetrics {
  total_customers: number
  active_customers: number
  returning_customers: number
  total_visits: number
  revenue_generated: number
  reward_redemptions: number
  loyalty_participation_rate: number
  reward_redemption_rate: number
}

interface LoyaltyTier {
  name: string
  min_points: number
  discount_percentage: number
}

const MERCHANT_ID = 'demo-merchant-id'

export default function Merchant() {
  const [metrics, setMetrics] = useState<MerchantMetrics | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'analytics' | 'loyalty' | 'campaigns' | 'staff'>('analytics')
  const [loyaltyTiers, setLoyaltyTiers] = useState<LoyaltyTier[]>([
    { name: 'Bronze', min_points: 0, discount_percentage: 5 },
    { name: 'Silver', min_points: 100, discount_percentage: 10 },
    { name: 'Gold', min_points: 500, discount_percentage: 15 },
  ])
  const [newTier, setNewTier] = useState({ name: '', min_points: 0, discount_percentage: 0 })
  const [campaigns, setCampaigns] = useState<Array<{ id: string; name: string; points_reward: number; discount: number; active: boolean }>>([])
  const [newCampaign, setNewCampaign] = useState({ name: '', points_reward: 0, discount: 0 })

  useEffect(() => {
    fetchJson(`/api/v1/analytics/merchant/${MERCHANT_ID}`)
      .then(setMetrics)
      .catch((err) => setError(err.message))
  }, [])

  const addLoyaltyTier = () => {
    if (!newTier.name) {
      return
    }

    setLoyaltyTiers([...loyaltyTiers, newTier])
    setNewTier({ name: '', min_points: 0, discount_percentage: 0 })
  }

  const createCampaign = async () => {
    if (!newCampaign.name) {
      return
    }

    try {
      await postJson(`/api/v1/campaigns/${MERCHANT_ID}`, {
        campaign_name: newCampaign.name,
        points_reward: newCampaign.points_reward,
        discount_value: newCampaign.discount,
      })
      setCampaigns([...campaigns, { id: Date.now().toString(), ...newCampaign, active: true }])
      setNewCampaign({ name: '', points_reward: 0, discount: 0 })
    } catch (err: any) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="mb-8 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Merchant Owner</p>
          <h1 className="mt-2 text-3xl font-semibold text-slate-900">Restaurant Management Dashboard</h1>
          <p className="mt-3 max-w-2xl text-slate-500">
            Manage loyalty programs, campaigns, customer rewards, and business analytics.
          </p>
        </div>
      </div>

      {error ? <div className="rounded-3xl bg-rose-50 p-4 text-rose-700">{error}</div> : null}

      <div className="flex gap-3 border-b border-slate-200">
        <button onClick={() => setActiveTab('analytics')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'analytics' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Analytics
        </button>
        <button onClick={() => setActiveTab('loyalty')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'loyalty' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Loyalty Tiers
        </button>
        <button onClick={() => setActiveTab('campaigns')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'campaigns' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Campaigns
        </button>
        <button onClick={() => setActiveTab('staff')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'staff' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Staff
        </button>
      </div>

      {activeTab === 'analytics' && (
        <>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            <AnalyticsCard label="Total Customers" value={metrics?.total_customers ?? '-'} />
            <AnalyticsCard label="Active Customers" value={metrics?.active_customers ?? '-'} />
            <AnalyticsCard label="Returning Customers" value={metrics?.returning_customers ?? '-'} />
            <AnalyticsCard label="Total Visits" value={metrics?.total_visits ?? '-'} />
            <AnalyticsCard label="Revenue Generated" value={metrics ? `Rs ${metrics.revenue_generated}` : '-'} />
            <AnalyticsCard label="Redemptions" value={metrics?.reward_redemptions ?? '-'} />
          </div>

          <section className="mt-8 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-xl font-semibold text-slate-900">Loyalty Health</h2>
                <p className="mt-1 text-sm text-slate-500">Customer engagement and reward redemption data.</p>
              </div>
            </div>

            <div className="mt-6 grid gap-4 md:grid-cols-2">
              <div className="rounded-3xl border border-slate-100 bg-slate-50 p-5">
                <p className="text-sm font-semibold text-slate-500">Participation Rate</p>
                <p className="mt-3 text-3xl font-semibold text-slate-900">{metrics ? `${metrics.loyalty_participation_rate}%` : '-'}</p>
              </div>
              <div className="rounded-3xl border border-slate-100 bg-slate-50 p-5">
                <p className="text-sm font-semibold text-slate-500">Redemption Rate</p>
                <p className="mt-3 text-3xl font-semibold text-slate-900">{metrics ? `${metrics.reward_redemption_rate}%` : '-'}</p>
              </div>
            </div>
          </section>
        </>
      )}

      {activeTab === 'loyalty' && (
        <div className="mt-8">
          <h2 className="text-2xl font-semibold text-slate-900">Loyalty Tier Configuration</h2>
          <div className="mt-6 grid gap-4">
            {loyaltyTiers.map((tier) => (
              <div key={tier.name} className="rounded-2xl border border-slate-200 bg-white p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-slate-900">{tier.name}</p>
                    <p className="text-sm text-slate-500">Min {tier.min_points} points | {tier.discount_percentage}% discount</p>
                  </div>
                  <button className="rounded-2xl bg-slate-100 px-4 py-2 text-sm font-medium text-slate-900 hover:bg-slate-200">Edit</button>
                </div>
              </div>
            ))}
          </div>
          <div className="mt-8 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-slate-900">Create New Tier</h3>
            <div className="mt-6 grid gap-4 md:grid-cols-3">
              <div>
                <label className="block text-sm font-medium text-slate-600">Tier Name</label>
                <input value={newTier.name} onChange={(e) => setNewTier({ ...newTier, name: e.target.value })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-600">Min Points</label>
                <input type="number" value={newTier.min_points} onChange={(e) => setNewTier({ ...newTier, min_points: Number(e.target.value) })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-600">Discount %</label>
                <input type="number" value={newTier.discount_percentage} onChange={(e) => setNewTier({ ...newTier, discount_percentage: Number(e.target.value) })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
              </div>
            </div>
            <button onClick={addLoyaltyTier} className="mt-6 rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700">
              Add Tier
            </button>
          </div>
        </div>
      )}

      {activeTab === 'campaigns' && (
        <div className="mt-8">
          <h2 className="text-2xl font-semibold text-slate-900">Promotions & Campaigns</h2>
          <div className="mt-6 space-y-3">
            {campaigns.length > 0 ? (
              campaigns.map((campaign) => (
                <div key={campaign.id} className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4">
                  <div>
                    <p className="font-semibold text-slate-900">{campaign.name}</p>
                    <p className="text-sm text-slate-500">{campaign.points_reward} pts | Rs {campaign.discount} discount</p>
                  </div>
                  <span className={`rounded-full px-3 py-1 text-xs font-medium ${campaign.active ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-700'}`}>
                    {campaign.active ? 'Active' : 'Inactive'}
                  </span>
                </div>
              ))
            ) : (
              <p className="text-slate-500">No campaigns yet.</p>
            )}
          </div>
          <div className="mt-8 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-slate-900">Create Campaign</h3>
            <div className="mt-6 grid gap-4 md:grid-cols-3">
              <div>
                <label className="block text-sm font-medium text-slate-600">Campaign Name</label>
                <input value={newCampaign.name} onChange={(e) => setNewCampaign({ ...newCampaign, name: e.target.value })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-600">Points to Reward</label>
                <input type="number" value={newCampaign.points_reward} onChange={(e) => setNewCampaign({ ...newCampaign, points_reward: Number(e.target.value) })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-600">Discount (Rs)</label>
                <input type="number" value={newCampaign.discount} onChange={(e) => setNewCampaign({ ...newCampaign, discount: Number(e.target.value) })} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
              </div>
            </div>
            <button onClick={createCampaign} className="mt-6 rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700">
              Create Campaign
            </button>
          </div>
        </div>
      )}

      {activeTab === 'staff' && (
        <div className="mt-8">
          <h2 className="text-2xl font-semibold text-slate-900">Staff Members</h2>
          <div className="mt-6 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <p className="text-slate-500">Manage staff access and permissions. Staff members can scan QR codes and register visits.</p>
            <button className="mt-6 rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700">+ Add Staff Member</button>
          </div>
        </div>
      )}
    </div>
  )
}
