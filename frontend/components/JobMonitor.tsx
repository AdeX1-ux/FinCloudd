'use client'

import { useEffect, useState } from 'react'
import { optimizationApi, backtestApi } from '@/lib/api'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function JobMonitor() {
  const [optimizations, setOptimizations] = useState<any[]>([])
  const [backtests, setBacktests] = useState<any[]>([])
  const [selectedJob, setSelectedJob] = useState<any>(null)

  useEffect(() => {
    const fetchJobs = async () => {
      try {
        const [optJobs, btJobs] = await Promise.all([
          optimizationApi.list(),
          backtestApi.list(),
        ])
        setOptimizations(optJobs)
        setBacktests(btJobs)
      } catch (error) {
        console.error('Error fetching jobs:', error)
      }
    }

    fetchJobs()
    const interval = setInterval(fetchJobs, 3000)
    return () => clearInterval(interval)
  }, [])

  const handleJobClick = async (type: 'optimization' | 'backtest', jobId: number) => {
    try {
      const job = type === 'optimization'
        ? await optimizationApi.get(jobId)
        : await backtestApi.get(jobId)
      setSelectedJob({ type, ...job })
    } catch (error) {
      console.error('Error fetching job details:', error)
    }
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-900">Job Monitor</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Optimization Jobs</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {optimizations.map((job) => (
              <div
                key={job.job_id}
                onClick={() => handleJobClick('optimization', job.job_id)}
                className="p-3 border rounded cursor-pointer hover:bg-gray-50"
              >
                <div className="flex justify-between items-center">
                  <div>
                    <p className="font-medium">{job.job_name}</p>
                    <p className="text-sm text-gray-500">ID: {job.job_id}</p>
                  </div>
                  <span className={`px-2 py-1 text-xs rounded ${
                    job.status === 'completed' ? 'bg-green-100 text-green-800' :
                    job.status === 'running' ? 'bg-blue-100 text-blue-800' :
                    job.status === 'failed' ? 'bg-red-100 text-red-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {job.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Backtest Jobs</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {backtests.map((job) => (
              <div
                key={job.job_id}
                onClick={() => handleJobClick('backtest', job.job_id)}
                className="p-3 border rounded cursor-pointer hover:bg-gray-50"
              >
                <div className="flex justify-between items-center">
                  <div>
                    <p className="font-medium">{job.job_name}</p>
                    <p className="text-sm text-gray-500">ID: {job.job_id}</p>
                  </div>
                  <span className={`px-2 py-1 text-xs rounded ${
                    job.status === 'completed' ? 'bg-green-100 text-green-800' :
                    job.status === 'running' ? 'bg-blue-100 text-blue-800' :
                    job.status === 'failed' ? 'bg-red-100 text-red-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {job.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {selectedJob && selectedJob.result && (
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Results</h3>
          
          {selectedJob.type === 'backtest' && selectedJob.result.equity_curve && (
            <div className="mb-6">
              <h4 className="font-medium mb-2">Equity Curve</h4>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={selectedJob.result.equity_curve.slice(0, 100)}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="value" stroke="#0ea5e9" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {selectedJob.result.sharpe_ratio !== undefined && (
              <div className="p-3 bg-gray-50 rounded">
                <p className="text-sm text-gray-600">Sharpe Ratio</p>
                <p className="text-lg font-bold">{selectedJob.result.sharpe_ratio.toFixed(3)}</p>
              </div>
            )}
            {selectedJob.result.annualized_return !== undefined && (
              <div className="p-3 bg-gray-50 rounded">
                <p className="text-sm text-gray-600">Annual Return</p>
                <p className="text-lg font-bold">{(selectedJob.result.annualized_return * 100).toFixed(2)}%</p>
              </div>
            )}
            {selectedJob.result.max_drawdown !== undefined && (
              <div className="p-3 bg-gray-50 rounded">
                <p className="text-sm text-gray-600">Max Drawdown</p>
                <p className="text-lg font-bold">{(selectedJob.result.max_drawdown * 100).toFixed(2)}%</p>
              </div>
            )}
            {selectedJob.result.volatility !== undefined && (
              <div className="p-3 bg-gray-50 rounded">
                <p className="text-sm text-gray-600">Volatility</p>
                <p className="text-lg font-bold">{(selectedJob.result.volatility * 100).toFixed(2)}%</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

