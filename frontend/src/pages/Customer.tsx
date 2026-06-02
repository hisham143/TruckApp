import React, { useState } from 'react'
import { fetchJson } from '../lib/api'

export default function Customer() {
  const [customerId, setCustomerId] = useState('')
  const [qrUrl, setQrUrl] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const fetchQr = async () => {
    setError(null)
    setQrUrl(null)
    try {
      const res = await fetchJson(`/api/v1/qr/customer/${customerId}/qr`)
      setQrUrl(res.data_url)
    } catch (err: any) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="mb-6">
        <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Customer App</p>
        <h1 className="mt-2 text-3xl font-semibold text-slate-900">Digital membership and rewards</h1>
        <p className="mt-3 text-slate-500">View your membership QR code, points balance, and referral rewards.</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-xl font-semibold text-slate-900">Membership QR Code</h2>
          <label className="mt-5 block text-sm font-medium text-slate-600">Customer ID</label>
          <input value={customerId} onChange={(e) => setCustomerId(e.target.value)} className="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3" />
          <button onClick={fetchQr} className="mt-4 rounded-2xl bg-slate-900 px-5 py-3 text-white transition hover:bg-slate-700">
            Load QR Code
          </button>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-xl font-semibold text-slate-900">QR Preview</h2>
          <div className="mt-5 min-h-[220px] rounded-3xl border border-slate-100 bg-slate-50 p-4 flex items-center justify-center">
            {error ? <p className="text-rose-600">{error}</p> : qrUrl ? <img src={qrUrl} alt="Membership QR" className="max-h-[200px]" /> : <p className="text-slate-500">Enter your customer ID to preview the QR code.</p>}
          </div>
        </div>
      </div>
    </div>
  )
}
