'use client'

import { useState } from 'react'
import { optimizationApi, OptimizationRequest } from '@/lib/api'

export default function OptimizationPanel() {
  const [formData, setFormData] = useState<OptimizationRequest>({
    job_name: '',
    dataset_path: '',
    objective_type: 'sharpe',
    n_iterations: 100,
    n_initial_points: 10,
    acquisition_func: 'EI',
  })
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)
    setError(null)

    try {
      const response = await optimizationApi.create(formData)
      setResult(response)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create optimization job')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Portfolio Optimization</h2>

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
            <p className="mt-1 text-sm text-gray-500">
              Enter the dataset path from your upload
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Objective Function
            </label>
            <select
              value={formData.objective_type}
              onChange={(e) => setFormData({ ...formData, objective_type: e.target.value })}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="sharpe">Sharpe Ratio</option>
              <option value="sortino">Sortino Ratio</option>
              <option value="return">Annual Return</option>
              <option value="min_volatility">Minimum Volatility</option>
            </select>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Iterations
              </label>
              <input
                type="number"
                min="10"
                max="500"
                value={formData.n_iterations}
                onChange={(e) => setFormData({ ...formData, n_iterations: parseInt(e.target.value) })}
                className="w-full border border-gray-300 rounded-md px-3 py-2"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Initial Points
              </label>
              <input
                type="number"
                min="5"
                max="50"
                value={formData.n_initial_points}
                onChange={(e) => setFormData({ ...formData, n_initial_points: parseInt(e.target.value) })}
                className="w-full border border-gray-300 rounded-md px-3 py-2"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Acquisition Function
            </label>
            <select
              value={formData.acquisition_func}
              onChange={(e) => setFormData({ ...formData, acquisition_func: e.target.value })}
              className="w-full border border-gray-300 rounded-md px-3 py-2"
            >
              <option value="EI">Expected Improvement (EI)</option>
              <option value="PI">Probability of Improvement (PI)</option>
              <option value="LCB">Lower Confidence Bound (LCB)</option>
            </select>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full bg-primary-600 text-white py-2 px-4 rounded-md hover:bg-primary-700 disabled:opacity-50"
          >
            {submitting ? 'Starting Optimization...' : 'Start Optimization'}
          </button>
        </form>

        {error && (
          <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            {error}
          </div>
        )}

        {result && (
          <div className="mt-4 bg-green-50 border border-green-200 rounded-lg p-4">
            <h3 className="font-medium text-green-900 mb-2">Optimization Started!</h3>
            <div className="text-sm text-green-700 space-y-1">
              <p><strong>Job ID:</strong> {result.job_id}</p>
              <p><strong>Status:</strong> {result.status}</p>
              <p><strong>Task ID:</strong> {result.task_id}</p>
            </div>
            <p className="mt-2 text-sm text-gray-600">
              Monitor the progress in the Monitor tab
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

