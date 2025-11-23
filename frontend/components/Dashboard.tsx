'use client'

import { useEffect, useState } from 'react'
import { optimizationApi, backtestApi } from '@/lib/api'

export default function Dashboard() {
  const [stats, setStats] = useState({
    optimizations: 0,
    backtests: 0,
    running: 0,
    completed: 0,
  })

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const [optJobs, btJobs] = await Promise.all([
          optimizationApi.list(),
          backtestApi.list(),
        ])
        
        const running = [...optJobs, ...btJobs].filter(j => j.status === 'running').length
        const completed = [...optJobs, ...btJobs].filter(j => j.status === 'completed').length

        setStats({
          optimizations: optJobs.length,
          backtests: btJobs.length,
          running,
          completed,
        })
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }

    fetchStats()
    const interval = setInterval(fetchStats, 5000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-gray-900">Dashboard</h2>
        <p className="mt-2 text-gray-600">Overview of your portfolio optimization platform</p>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl font-bold text-gray-900">{stats.optimizations}</div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Optimization Jobs</dt>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl font-bold text-gray-900">{stats.backtests}</div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Backtest Jobs</dt>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl font-bold text-blue-600">{stats.running}</div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Running</dt>
                </dl>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="text-2xl font-bold text-green-600">{stats.completed}</div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">Completed</dt>
                </dl>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Start</h3>
        <div className="space-y-4">
          <div className="border-l-4 border-primary-500 pl-4">
            <h4 className="font-medium text-gray-900">1. Upload Dataset</h4>
            <p className="text-sm text-gray-600">Upload your historical price data (CSV or Parquet format)</p>
          </div>
          <div className="border-l-4 border-primary-500 pl-4">
            <h4 className="font-medium text-gray-900">2. Run Optimization</h4>
            <p className="text-sm text-gray-600">Use Bayesian Optimization to find optimal portfolio weights</p>
          </div>
          <div className="border-l-4 border-primary-500 pl-4">
            <h4 className="font-medium text-gray-900">3. Backtest Portfolio</h4>
            <p className="text-sm text-gray-600">Test your optimized portfolio on historical data</p>
          </div>
        </div>
      </div>
    </div>
  )
}

