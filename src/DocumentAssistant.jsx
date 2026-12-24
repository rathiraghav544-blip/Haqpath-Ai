
import { useState, useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'

const API_URL = (import.meta.env.VITE_API_URL || 'https://haqpath-ai-backend.onrender.com').replace(/\/$/, '')
const MAX_FILE_SIZE = 15 * 1024 * 1024

async function readApiResponse(response) {
  const text = await response.text()
  let data = {}
  try {
    data = text ? JSON.parse(text) : {}
  } catch {
    throw new Error(`Server returned an invalid response (${response.status}). Please try again.`)
  }
  if (!response.ok) throw new Error(data.detail || data.message || `Request failed (${response.status})`)
  return data
}

function getSessionId() {
  const storageKey = 'suvidha_document_session'
  try {
    let existingId = sessionStorage.getItem(storageKey)
    if (!existingId) {
      existingId = crypto.randomUUID()
      sessionStorage.setItem(storageKey, existingId)
    }
    return existingId
  } catch {
    return crypto.randomUUID()
  }
}

function DocumentAssistant({ language, setLanguage }) {
  const [sessionId] = useState(getSessionId)
  const [files, setFiles] = useState([])
  const [uploaded, setUploaded] = useState([])
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState([])
  const [loading, setLoading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState('')
  const [error, setError] = useState('')
  const abortController = useRef(null)
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true

    fetch(`${API_URL}/session-files/${encodeURIComponent(sessionId)}`)
      .then(readApiResponse)
      .then(data => {
        if (mounted.current && Array.isArray(data.files)) {
          setUploaded(data.files.map(file => ({
            name: file.name,
            chunks: file.chunks || 0
          })))
        }
      })
      .catch(() => {})

    return () => {
      mounted.current = false
      abortController.current?.abort()
    }
  }, [sessionId])

  function handleFileSelection(event) {
    const selectedFiles = Array.from(event.target.files || [])
    const validFiles = []
    const rejectedFiles = []

    for (const file of selectedFiles) {
      const isPDF = file.type === 'application/pdf' ||
        file.name.toLowerCase().endsWith('.pdf')

      if (!isPDF) {
        rejectedFiles.push(`${file.name}: Not a PDF file`)
        continue
      }

      if (file.size > MAX_FILE_SIZE) {
        rejectedFiles.push(`${file.name}: Maximum file size is 15 MB`)
        continue
      }

      const alreadySelected =
        files.some(existing =>
          existing.name === file.name && existing.size === file.size
        ) ||
        validFiles.some(existing =>
          existing.name === file.name && existing.size === file.size
        )

      if (!alreadySelected) validFiles.push(file)
    }

    setFiles(previous => [...previous, ...validFiles])
    setError(rejectedFiles.join('\n'))
    event.target.value = ''
  }

  function removeSelectedFile(index) {
    setFiles(previous => previous.filter((_, i) => i !== index))
  }

  async function uploadFiles() {
    if (!files.length || loading) return

    setLoading(true)
    setError('')
    setAnswer('')
    setSources([])

    const selectedFiles = [...files]
    const successfulUploads = []
    const failedUploads = []

    try {
      for (let index = 0; index < selectedFiles.length; index++) {
        const file = selectedFiles[index]

        if (mounted.current) {
          setUploadProgress(
            `Uploading ${index + 1} of ${selectedFiles.length}: ${file.name}`
          )
        }

        try {
          const formData = new FormData()
          formData.append('file', file)
          formData.append('session_id', sessionId)

          const response = await fetch(`${API_URL}/upload-pdf`, {
            method: 'POST',
            body: formData
          })

          const data = await readApiResponse(response)

          successfulUploads.push({
            name: data.filename || file.name,
            chunks: data.stored_chunks || 0
          })
        } catch (uploadError) {
          failedUploads.push({
            name: file.name,
            reason: uploadError.message
          })
        }
      }

      if (!mounted.current) return

      if (successfulUploads.length) {
        setUploaded(previous => {
          const byName = new Map(previous.map(file => [file.name, file]))
          successfulUploads.forEach(file => byName.set(file.name, file))
          return Array.from(byName.values())
        })
      }

      setFiles(previous =>
        previous.filter(file =>
          !successfulUploads.some(success => success.name === file.name)
        )
      )

      if (failedUploads.length) {
        setError(
          failedUploads.map(file => `${file.name}: ${file.reason}`).join('\n')
        )
      }

      setAnswer(
        successfulUploads.length
          ? `${successfulUploads.length} document(s) uploaded successfully. You can now ask questions about them.`
          : ''
      )
    } finally {
      if (mounted.current) {
        setLoading(false)
        setUploadProgress('')
      }
    }
  }

  async function clearDocuments() {
    if (loading || uploaded.length === 0) return

    const confirmed = window.confirm(
      'Are you sure you want to delete all uploaded PDFs from this session?'
    )

    if (!confirmed) return

    setLoading(true)
    setError('')
    setAnswer('')

    try {
      const response = await fetch(
        `${API_URL}/clear-session/${encodeURIComponent(sessionId)}`,
        { method: 'DELETE' }
      )

      await readApiResponse(response)

      if (!mounted.current) return

      setUploaded([])
      setFiles([])
      setSources([])
      setAnswer('All uploaded documents have been cleared successfully.')
    } catch (requestError) {
      if (mounted.current) setError(requestError.message)
    } finally {
      if (mounted.current) setLoading(false)
    }
  }

  async function askQuestion() {
    if (!question.trim() || loading) return

    setLoading(true)
    setError('')
    setAnswer('')
    setSources([])

    const controller = new AbortController()
    abortController.current = controller

    try {
      const response = await fetch(`${API_URL}/ask-document`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        signal: controller.signal,
        body: JSON.stringify({
          question: question.trim(),
          session_id: sessionId,
          top_k: 10,
          language
        })
      })

      const data = await readApiResponse(response)

      if (!mounted.current) return

      setAnswer(
        data.answer || 'I could not find a relevant answer in your documents.'
      )

      setSources(Array.isArray(data.sources) ? data.sources : [])
    } catch (requestError) {
      if (requestError.name === 'AbortError') return
      if (mounted.current) setError(requestError.message)
    } finally {
      if (mounted.current) {
        setLoading(false)
        abortController.current = null
      }
    }
  }

  return (
    <section className="documents-section" id="my-documents">
      <div className="documents-heading">
        <span className="eyebrow">YOUR PERSONAL KNOWLEDGE SPACE</span>
        <h2>My Documents</h2>
        <p>
          Upload your PDFs and get clear answers from your documents.
          Compare information across multiple files with Suvidha AI.
        </p>
      </div>

      <div className="document-panel">
        <div className="upload-area">
          <div className="upload-icon">↑</div>
          <h3>Upload your PDFs</h3>
          <p>
            Select one or multiple PDF documents for AI-powered assistance.
          </p>

          <label className="upload-label">
            Choose PDF files
            <input
              type="file"
              accept=".pdf,application/pdf"
              multiple
              disabled={loading}
              onChange={handleFileSelection}
            />
          </label>

          {files.length > 0 && (
            <div className="selected-files">
              {files.map((file, index) => (
                <div
                  className="selected-file"
                  key={`${file.name}-${file.size}-${index}`}
                >
                  <span>📄</span>
                  <span className="selected-file-name">{file.name}</span>
                  <button
                    type="button"
                    className="remove-file"
                    disabled={loading}
                    onClick={() => removeSelectedFile(index)}
                    aria-label={`Remove ${file.name}`}
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          )}

          {uploadProgress && (
            <p className="upload-progress" role="status">
              {uploadProgress}
            </p>
          )}

          <button
            type="button"
            className="primary-button"
            onClick={uploadFiles}
            disabled={loading || !files.length}
          >
            {loading ? 'Processing...' : `Upload documents ↑ (${files.length})`}
          </button>

          <small>PDF files only · Maximum 15 MB per file</small>
        </div>

        <div className="uploaded-list">
          <div className="uploaded-list-heading">
            <h3>Uploaded documents ({uploaded.length})</h3>

            {uploaded.length > 0 && (
              <button
                type="button"
                className="clear-documents-button"
                onClick={clearDocuments}
                disabled={loading}
              >
                Clear documents
              </button>
            )}
          </div>

          {uploaded.length === 0 ? (
            <p className="empty-message">
              Your uploaded PDFs will appear here.
            </p>
          ) : (
            uploaded.map((file, index) => (
              <div
                className="uploaded-file"
                key={`${file.name}-${index}`}
              >
                <span>📕</span>
                <div>
                  <strong>{file.name}</strong>
                  <small>{file.chunks} sections processed</small>
                </div>
              </div>
            ))
          )}
        </div>

        <div className="document-chat">
          <h3>Ask your documents</h3>
          <p>
            Ask questions, summarize PDFs, or compare information across
            your uploaded documents.
          </p>

          <div className="language-selector">
            <label htmlFor="document-language">Response language:</label>
            <select
              id="document-language"
              value={language}
              onChange={event => setLanguage(event.target.value)}
              disabled={loading}
            >
              <option value="English">English</option>
              <option value="Hindi">हिन्दी</option>
            </select>
          </div>

          <div className="suggested-questions">
            <span>Try asking</span>
            <button
              type="button"
              onClick={() => setQuestion('Summarize all uploaded documents')}
            >
              Summarize my PDFs
            </button>
            <button
              type="button"
              onClick={() =>
                setQuestion('Compare the main points across my uploaded PDFs')
              }
            >
              Compare documents
            </button>
            <button
              type="button"
              onClick={() =>
                setQuestion('What are the most important points in my documents?')
              }
            >
              Key takeaways
            </button>
          </div>

          <textarea
            placeholder="Example: Compare the main points in my uploaded PDFs..."
            value={question}
            disabled={loading}
            onChange={event => setQuestion(event.target.value)}
          />

          <button
            type="button"
            className="primary-button"
            onClick={askQuestion}
            disabled={loading || !question.trim()}
          >
            {loading ? 'Finding your answer...' : 'Ask Suvidha AI →'}
          </button>

          {error && (
            <div className="document-error" role="alert">
              <strong>Something went wrong</strong>
              <p>{error}</p>
            </div>
          )}

          {answer && (
            <div className="document-answer">
              <ReactMarkdown>{answer}</ReactMarkdown>

              {sources.length > 0 && (
                <div className="document-sources">
                  <strong>Sources</strong>
                  <ul>
                    {sources.map((source, index) => (
                      <li key={`${source}-${index}`}>{source}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  )
}

export default DocumentAssistant
