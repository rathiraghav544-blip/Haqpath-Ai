
import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
const API_URL = import.meta.env.VITE_API_URL || "";

function DocumentAssistant({ language, setLanguage }) {
  const [files, setFiles] = useState([])
  const [uploaded, setUploaded] = useState([])
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)

  async function uploadFiles() {
    if (!files.length) return

    setLoading(true)
    setAnswer('')

    try {
      const newUploads = []

      for (const file of files) {
        const formData = new FormData()
        formData.append('file', file)

        const response = await fetch(
          `${API_URL}/upload-pdf`,
          {
            method: 'POST',
            body: formData
          }
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Upload failed')
        }

        newUploads.push({
          name: data.filename,
          chunks: data.stored_chunks
        })
      }

      setUploaded(previous => [...previous, ...newUploads])
      setFiles([])
      setAnswer('Your documents have been uploaded successfully!')
    } catch (error) {
      setAnswer(error.message)
    } finally {
      setLoading(false)
    }
  }

  async function askQuestion() {
    if (!question.trim()) return

    setLoading(true)
    setAnswer('')

    try {
      const response = await fetch(
        `${API_URL}/ask-document`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            question,
            top_k: 5,
            language
          })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Search failed')
      }

      const sourceText = data.sources?.length
  ? `\n\nSources: ${data.sources.join(', ')}`
  : ''

setAnswer((data.answer || 'No answer found in your documents.') + sourceText)
    } catch (error) {
      setAnswer(error.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="documents-section" id="my-documents">
      <div className="documents-heading">
        <span className="eyebrow">YOUR PERSONAL KNOWLEDGE SPACE</span>
        <h2>My Documents</h2>
        <p>Upload your PDFs and ask questions across all your documents.</p>
      </div>

      <div className="document-panel">
        <div className="upload-area">
          <div className="upload-icon">↑</div>

          <h3>Upload your PDFs</h3>
          <p>Choose one or multiple PDF documents for AI-powered assistance.</p>

          <label className="upload-label">
            Choose PDF files
            <input
              type="file"
              accept=".pdf,application/pdf"
              multiple
              onChange={event => setFiles(Array.from(event.target.files))}
            />
          </label>

          
{files.length > 0 && (
  <div className="selected-files">
    {files.map((file, index) => (
      <div className="selected-file" key={`${file.name}-${index}`}>
        <span>📄</span>
        <span className="selected-file-name">{file.name}</span>

        <button
          type="button"
          className="remove-file"
          onClick={() => setFiles(current =>
            current.filter((_, i) => i !== index)
          )}
          aria-label={`Remove ${file.name}`}
        >
          ×
        </button>
      </div>
    ))}
  </div>
)}

          <button
            className="primary-button"
            onClick={uploadFiles}
            disabled={loading || !files.length}
          >
            {loading ? 'Uploading...' : 'Upload documents ↑'}
          </button>
        </div>

        <div className="uploaded-list">
          <h3>Uploaded documents ({uploaded.length})</h3>

          {uploaded.length === 0 ? (
            <p className="empty-message">Your uploaded PDFs will appear here.</p>
          ) : (
            uploaded.map((file, index) => (
              <div className="uploaded-file" key={`${file.name}-${index}`}>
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
          <div className="language-selector">
            <label>Response language:</label>

            <select
              value={language}
              onChange={event => setLanguage(event.target.value)}
            >
              <option value="English">English</option>
              <option value="Hindi">हिन्दी</option>
            </select>
          </div>

          <textarea
            placeholder="Example: Explain the important topics in my syllabus..."
            value={question}
            onChange={event => setQuestion(event.target.value)}
          />

          <button
            className="primary-button"
            onClick={askQuestion}
            disabled={loading || !question.trim()}
          >
            Ask question →
          </button>

          {answer && (
            <div className="document-answer">
              <ReactMarkdown>{answer}</ReactMarkdown>
            </div>
          )}
        </div>
      </div>
    </section>
  )
}

export default DocumentAssistant
