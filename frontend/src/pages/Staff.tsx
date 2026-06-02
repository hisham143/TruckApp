import React, { useState } from 'react'
import { postJson } from '../lib/api'

interface VisitRecord {
  id: string
  customer_id: string
  amount: number
  points_earned: number
  timestamp: string
}

export default function Staff() {
  const [qrCode, setQrCode] = useState('')
  const [merchantId, setMerchantId] = useState('')
  const [amount, setAmount] = useState(0)
  const [scanResult, setScanResult] = useState<any | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [visitHistory, setVisitHistory] = useState<VisitRecord[]>([])
  const [activeTab, setActiveTab] = useState<'scan' | 'history'>('scan')

  const onScan = async () => {
    setError(null)
    setScanResult(null)
    try {
      const res = await postJson('/api/v1/qr/scan', {
        merchant_id: merchantId,
        qr_code: qrCode,
        amount,
      })
      setScanResult(res)
      const newVisit: VisitRecord = {
        id: Date.now().toString(),
        customer_id: qrCode,
        amount,
        points_earned: Math.floor(amount / 10),
        timestamp: new Date().toISOString(),
      }
      setVisitHistory([newVisit, ...visitHistory])
      setQrCode('')
      setAmount(0)
    } catch (err: any) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="mb-6">
        <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Staff Portal</p>
        <h1 className="mt-2 text-3xl font-semibold text-slate-900">Counter Operations</h1>
        <p className="mt-3 text-slate-500">Scan customer QR codes, register visits, and track daily rewards.</p>
      </div>

      <div className="flex gap-3 border-b border-slate-200 mb-8">
        <button onClick={() => setActiveTab('scan')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'scan' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          QR Scan
        </button>
        <button onClick={() => setActiveTab('history')} className={`px-6 py-4 text-sm font-medium ${activeTab === 'history' ? 'border-b-2 border-slate-900 text-slate-900' : 'text-slate-600 hover:text-slate-900'}`}>
          Visit History ({visitHistory.length})
        </button>
      </div>

      {activeTab === 'scan' && (
        <div className="grid gap-6 md:grid-cols-2">
          <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-900">Scan & Register Visit</h2>
            <div className="mt-5 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-600">Merchant ID</label>
                <input className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" value={merchantId} onChange={(e) => setMerchantId(e.target.value)} placeholder="Enter merchant ID" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-600">Customer QR Code</label>
                <input className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" value={qrCode} onChange={(e) => setQrCode(e.target.value)} placeholder="Scan or paste QR code" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-600">Purchase Amount (₹)</label>
                <input type="number" className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" value={amount} onChange={(e) => setAmount(Number(e.target.value))} placeholder="0" />
              </div>
              <button onClick={onScan} disabled={!qrCode || !merchantId || amount === 0} className="mt-2 w-full rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed">
                Record Visit & Award Points
              </button>
            </div>
          </div>

          <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-xl font-semibold text-slate-900">Scan Result</h2>
            {scanResult ? (
              <div className="mt-5 space-y-3 rounded-2xl bg-green-50 p-4">
                <p className="text-sm font-medium text-green-900">✓ Visit recorded successfully!</p>
                <p className="text-2xl font-semibold text-green-700">{Math.floor(amount / 10)} points awarded</p>
                <p className="text-xs text-green-600">Customer ID: {qrCode}</p>
              </div>
            ) : error ? (
              <div className="mt-5 rounded-2xl bg-rose-50 p-4">
                <p className="text-sm font-medium text-rose-900">Error: {error}</p>
              </div>
            ) : (
              <div className="mt-5 rounded-2xl bg-slate-100 p-4 text-center">
                <p className="text-sm text-slate-500">Scan a QR code to see results</p>
              </div>
            )}
          </div>
        </div>
      )}

      {activeTab === 'history' && (
        <div>
          <h2 className="mb-6 text-2xl font-semibold text-slate-900">Today's Visits</h2>
          {visitHistory.length > 0 ? (
            <div className="space-y-3">
              {visitHistory.map((visit) => (
                <div key={visit.id} className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-4">
                  <div>
                    <p className="font-semibold text-slate-900">Customer: {visit.customer_id.slice(0, 8)}...</p>
                    <p className="text-xs text-slate-500">{new Date(visit.timestamp).toLocaleTimeString()}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold text-slate-900">₹{visit.amount}</p>
                    <p className="text-xs text-green-600">+{visit.points_earned} pts</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="rounded-3xl border border-slate-200 bg-white p-8 text-center">
              <p className="text-slate-500">No visits recorded yet today.</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
