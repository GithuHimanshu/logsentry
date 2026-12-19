'use client'

import { useRef, useState } from 'react'
import useSWR from 'swr'
import { AlertCircle, ArrowUpRight, CheckCircle2, FileText, LoaderCircle, RefreshCw, UploadCloud } from 'lucide-react'
import { getApiError, getLogBatches, uploadLogFile, type LogBatch } from '@/lib/logs-api'

const allowedExtensions = ['.log', '.txt', '.pdf', '.docx']

function formatDate(value: string) {
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(date)
}

export default function Page() {
  const inputRef = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [feedback, setFeedback] = useState<{ kind: 'success' | 'error'; text: string } | null>(null)
  const { data: batches, error, isLoading, mutate } = useSWR<LogBatch[]>('/api/logs/batches', getLogBatches, { revalidateOnFocus: false })

  async function handleUpload(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!file) {
      setFeedback({ kind: 'error', text: 'Choose a file before uploading.' })
      return
    }
    setUploading(true)
    setFeedback(null)
    try {
      const result = await uploadLogFile(file)
      const successMessage = `${result.filename} uploaded. Status: ${result.processing_status}.`
      setFeedback({ kind: 'success', text: successMessage })
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      try {
        await mutate()
      } catch {
        setFeedback({ kind: 'success', text: `${successMessage} The list could not refresh; use Refresh to try again.` })
      }
    } catch (cause) {
      setFeedback({ kind: 'error', text: getApiError(cause) })
    } finally {
      setUploading(false)
    }
  }

  function selectFile(next: File | undefined) {
    setFeedback(null)
    if (!next) { setFile(null); return }
    const extension = next.name.slice(next.name.lastIndexOf('.')).toLowerCase()
    if (!allowedExtensions.includes(extension)) {
      setFile(null)
      setFeedback({ kind: 'error', text: 'Unsupported file type. Choose a .log, .txt, .pdf, or .docx file.' })
      if (inputRef.current) inputRef.current.value = ''
      return
    }
    setFile(next)
  }

  return (
    <main className="workspace">
      <header className="topbar"><a className="brand" href="#top" aria-label="LogSentry home"><span className="brand-mark"><FileText size={18} strokeWidth={2.2} /></span><span>LogSentry</span></a><span className="topbar-label">DOCUMENT INTAKE</span></header>
      <div className="content" id="top">
        <section className="intro"><p className="eyebrow">LOG MANAGEMENT / FILES</p><h1>Keep your logs<br />in one place.</h1><p className="intro-copy">Upload a log or document to add it to your processing queue.</p></section>
        <section className="upload-panel" aria-labelledby="upload-title">
          <div className="section-heading"><div><p className="eyebrow">NEW UPLOAD</p><h2 id="upload-title">Add a document</h2></div><span className="supported">LOG · TXT · PDF · DOCX</span></div>
          <form onSubmit={handleUpload}>
            <label className={`dropzone ${file ? 'has-file' : ''}`} htmlFor="log-file">
              <span className="upload-icon"><UploadCloud size={22} /></span>
              <span className="file-copy"><strong>{file ? file.name : 'Choose a file to upload'}</strong><span>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB · Ready to upload` : 'Browse your device · Maximum size depends on server settings'}</span></span>
              <span className="browse-link">Browse <ArrowUpRight size={15} /></span>
              <input ref={inputRef} id="log-file" type="file" accept=".log,.txt,.pdf,.docx" onChange={(event) => selectFile(event.target.files?.[0])} />
            </label>
            <div className="upload-actions"><p>Files are sent securely to your LogSentry API.</p><button type="submit" className="upload-button" disabled={uploading || !file}>{uploading ? <><LoaderCircle className="spin" size={16} /> Uploading</> : <>Upload file <ArrowUpRight size={16} /></>}</button></div>
          </form>
          {feedback && <div className={`feedback ${feedback.kind}`} role="status"><span>{feedback.kind === 'success' ? <CheckCircle2 size={17} /> : <AlertCircle size={17} />}</span><p>{feedback.text}</p></div>}
        </section>
        <section className="batches-section" aria-labelledby="batches-title">
          <div className="list-heading"><div><p className="eyebrow">YOUR WORKSPACE</p><h2 id="batches-title">Uploaded documents <span className="count">{batches?.length ?? '—'}</span></h2></div><button type="button" className="refresh-button" onClick={() => void mutate()} disabled={isLoading} aria-label="Refresh document list"><RefreshCw size={15} className={isLoading ? 'spin' : ''} /><span>Refresh</span></button></div>
          <div className="table-wrap">
            <table><thead><tr><th>DOCUMENT ID</th><th>FILENAME</th><th>FILE TYPE</th><th>UPLOAD DATE</th><th>STATUS</th></tr></thead>
              <tbody>
                {isLoading && <tr><td colSpan={5} className="state-cell"><LoaderCircle className="spin" size={18} /> Loading your documents…</td></tr>}
                {!isLoading && error && <tr><td colSpan={5} className="state-cell error-state"><AlertCircle size={18} /><span>{getApiError(error)}</span><button type="button" onClick={() => void mutate()}>Try again</button></td></tr>}
                {!isLoading && !error && batches?.length === 0 && <tr><td colSpan={5} className="state-cell empty-state"><FileText size={19} /><span>No documents uploaded yet. Your files will appear here.</span></td></tr>}
                {!isLoading && !error && batches?.map((batch) => <tr key={batch.id}><td className="id-cell">{batch.id}</td><td className="filename-cell">{batch.filename}</td><td><span className="type-tag">{batch.file_type}</span></td><td className="date-cell">{formatDate(batch.uploaded_at)}</td><td><span className={`status-tag ${batch.processing_status.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`}>{batch.processing_status}</span></td></tr>)}
              </tbody>
            </table>
          </div>
          <p className="list-note">Showing all uploaded batches</p>
        </section>
      </div>
      <footer className="footer"><span>LogSentry</span><span>File processing workspace</span></footer>
    </main>
  )
}
