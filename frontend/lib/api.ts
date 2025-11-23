import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface DataUploadResponse {
  dataset_id: string
  dataset_path: string
  symbols: string[]
  rows: number
  columns: number
}

export interface OptimizationRequest {
  job_name: string
  user_id?: string
  dataset_path: string
  objective_type?: string
  n_iterations?: number
  n_initial_points?: number
  acquisition_func?: string
  constraints?: Record<string, any>
}

export interface OptimizationResponse {
  job_id: number
  job_name: string
  status: string
  task_id?: string
}

export interface BacktestRequest {
  job_name: string
  user_id?: string
  dataset_path: string
  portfolio_weights: Record<string, number>
  start_date?: string
  end_date?: string
  initial_capital?: number
  rebalance_frequency?: string
  transaction_cost?: number
}

export interface BacktestResponse {
  job_id: number
  job_name: string
  status: string
  result_id?: number
  task_id?: string
}

export const dataApi = {
  upload: async (file: File): Promise<DataUploadResponse> => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post<DataUploadResponse>('/data/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}

export const optimizationApi = {
  create: async (request: OptimizationRequest): Promise<OptimizationResponse> => {
    const response = await api.post<OptimizationResponse>('/optimization/create', request)
    return response.data
  },
  get: async (jobId: number) => {
    const response = await api.get(`/optimization/${jobId}`)
    return response.data
  },
  list: async (userId: string = 'default') => {
    const response = await api.get(`/optimization/?user_id=${userId}`)
    return response.data
  },
}

export const backtestApi = {
  create: async (request: BacktestRequest): Promise<BacktestResponse> => {
    const response = await api.post<BacktestResponse>('/backtest/create', request)
    return response.data
  },
  get: async (jobId: number) => {
    const response = await api.get(`/backtest/${jobId}`)
    return response.data
  },
  list: async (userId: string = 'default') => {
    const response = await api.get(`/backtest/?user_id=${userId}`)
    return response.data
  },
}

