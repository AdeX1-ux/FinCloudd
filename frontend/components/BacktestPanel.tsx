'use client'

import { useState } from 'react'
import { backtestApi, BacktestRequest } from '@/lib/api'

export default function BacktestPanel() {
  const [formData, setFormData] = useState<BacktestRequest>({
    job_name: '',
    dataset_path: '',
    portfolio_weights: {},
    initial_capital: 100000,
    rebalance_frequency: 'monthly',
    transaction_cost: 0.001,
  })
  const [weightsInput, setWeightsInput] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  const handleWeightsChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setWeightsInput(e.target.value)
    try {
      const weights = JSON.parse(e.target.value)
      setFormData({ ...formData, portfolio_weights: weights })
      setError(null)
    } catch {
      // Invalid JSON, will validate on submit
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    try {
      const weights = JSON.parse(weightsInput)
      setFormData({ ...formData, portfolio_weights: weights })
    } catch {
      setError('Invalid JSON for portfolio weights')
      return
    }

    setSubmitting(true)
    setError(null)

    try {
      const response = await backtestApi.create(formData)
      setResult(response)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create backtest job')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Run Backtest</h2>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Job Name
            </label>
            <input
              type="text"
              required
              value={formData.job_name}
              onChange={(e) => setFormData({ ...formData, job_name: e.target.value })}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Dataset Path
            </label>
            <input
              type="text"
              required
              value={formData.dataset_path}
              onChange={(e) => setFormData({ ...formData, dataset_path: e.target.value })}
              placeholder="datasets/your-dataset-id.parquet"
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Portfolio Weights (JSON)
            </label>
            <textarea
              required
              value={weightsInput}
              onChange={handleWeightsChange}
              placeholder='{"AAPL": 0.3, "GOOGL": 0.4, "MSFT": 0.3}'
              rows={4}
              className="w-full border border-gray-300 rounded-md px-3 py-2 font-mono text-sm"
            />
            <p className="mt-1 text-sm text-gray-500">
              Enter portfolio weights as JSON object with symbol: weight pairs
            </p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Initial Capital
              </label>
              <input
                type="number"
                min="1000"
                value={formData.initial_capital}
                onChange={(e) => setFormData({ ...formData, initial_capital: parseFloat(e.target.value) })}
                className="w-full border border-gray-300 rounded-md px-3 py-2"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Transaction Cost
              </label>
              <input
                type="number"
                min="0"
                max="0.1"
                step="0.001"
                value={formData.transaction_cost}
                onChange={(e) => setFormData({ ...formData, transaction_cost: parseFloat(e.target.value) })}
                className="w-full border border-gray-300 rounded-md px-3 py-2"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Rebalance Frequency
            </label>
            <select
              value={formData.rebalance_frequency}
              onChange={(e) => setFormData({ ...formData, rebalance_frequency: e.target.value })}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
              <option value="quarterly">Quarterly</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full bg-primary-600 text-white py-2 px-4 rounded-md hover:bg-primary-700 disabled:opacity-50"
          >
            {submitting ? 'Starting Backtest...' : 'Start Backtest'}
          </button>
        </form>

        {error && (
          <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            {error}
          </div>
        )}

        {result && (
          <div className="mt-4 bg-green-50 border border-green-200 rounded-lg p-4">
            <h3 className="font-medium text-green-900 mb-2">Backtest Started!</h3>
            <div className="text-sm text-green-700 space-y-1">
              <p><strong>Job ID:</strong> {result.job_id}</p>
              <p><strong>Status:</strong> {result.status}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

