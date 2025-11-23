'use client'

import { useState } from 'react'
import { dataApi, DataUploadResponse } from '@/lib/api'

export default function DataUpload() {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<DataUploadResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setError(null)
      setResult(null)
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file')
      return
    }

    setUploading(true)
    setError(null)

    try {
      const response = await dataApi.upload(file)
      setResult(response)
      setFile(null)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Upload Dataset</h2>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select File (CSV or Parquet)
            </label>
            <input
              type="file"
              accept=".csv,.parquet"
              onChange={handleFileChange}
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary-50 file:text-primary-700 hover:file:bg-primary-100"
            />
          </div>

          {file && (
            <div className="text-sm text-gray-600">
              Selected: {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
            </div>
          )}

          <button
            onClick={handleUpload}
            disabled={!file || uploading}
            className="w-full bg-primary-600 text-white py-2 px-4 rounded-md hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {uploading ? 'Uploading...' : 'Upload'}
          </button>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
              {error}
            </div>
          )}

          {result && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <h3 className="font-medium text-green-900 mb-2">Upload Successful!</h3>
              <div className="text-sm text-green-700 space-y-1">
                <p><strong>Dataset ID:</strong> {result.dataset_id}</p>
                <p><strong>Path:</strong> {result.dataset_path}</p>
                <p><strong>Symbols:</strong> {result.symbols.join(', ')}</p>
                <p><strong>Rows:</strong> {result.rows.toLocaleString()}</p>
                <p><strong>Columns:</strong> {result.columns}</p>
              </div>
              <div className="mt-4 p-3 bg-white rounded border">
                <p className="text-xs text-gray-600 font-mono break-all">
                  Save this dataset path for optimization: <strong>{result.dataset_path}</strong>
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

