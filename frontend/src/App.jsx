import { useState, useEffect } from 'react'
import WriterSettings from './components/WriterSettings'
import ModelSettings from './components/ModelSettings'
import { ArticleDisplay, GuidelinesDisplay } from './components/ResultDisplay'
import PromptEditor from './components/PromptEditor'
import Toast from './components/Toast'
import { Sparkles } from 'lucide-react'

const API_BASE = "http://localhost:8000"

function App() {
  // State
  const [styles, setStyles] = useState([])
  const [selectedStyle, setSelectedStyle] = useState("")
  const [wordCount, setWordCount] = useState(200)
  const [topic, setTopic] = useState("")

  const [apiKey, setApiKey] = useState("")
  const [targetModel, setTargetModel] = useState("qwen/qwen3-32b")
  const [imitationModel, setImitationModel] = useState("qwen/qwen3-32b")

  const [generatedArticle, setGeneratedArticle] = useState("")
  const [generationStatus, setGenerationStatus] = useState("")
  const [generationReport, setGenerationReport] = useState("")
  const [styleData, setStyleData] = useState(null)

  const [isGenerating, setIsGenerating] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState(null)
  const [toast, setToast] = useState(null)

  // Initialization
  useEffect(() => {
    fetchStyles()
  }, [])

  // When selected style changes, fetch style data
  useEffect(() => {
    if (selectedStyle) {
      fetchStyleData(selectedStyle)
    } else {
      setStyleData(null)
    }
  }, [selectedStyle])

  const fetchStyles = async () => {
    try {
      const res = await fetch(`${API_BASE}/styles`)
      const data = await res.json()
      setStyles(data.styles || [])
    } catch (err) {
      console.error("Failed to load styles", err)
      setError("Failed to load styles. Backend might be offline.")
    }
  }

  const fetchStyleData = async (name) => {
    try {
      let url = `${API_BASE}/styles/${name}`
      const params = new URLSearchParams()
      if (apiKey) params.append("api_key", apiKey)
      if (imitationModel) params.append("model", imitationModel)

      const res = await fetch(`${url}?${params.toString()}`)
      if (!res.ok) {
        if (res.status === 400) throw new Error("API Key required to update style (hash changed)")
        throw new Error("Failed to load style data")
      }
      const data = await res.json()
      setStyleData(data)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleUploadSamples = async (name, files) => {
    setIsUploading(true)
    setError(null)
    try {
      const formData = new FormData()
      files.forEach(f => formData.append("files", f))
      if (apiKey) formData.append("api_key", apiKey)

      const res = await fetch(`${API_BASE}/styles/${name}?api_key=${apiKey || ''}`, {
        method: 'POST',
        body: formData
      })

      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || "Upload failed")

      await fetchStyles()
      setSelectedStyle(name)
      if (data.data) {
        setStyleData(data.data)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setIsUploading(false)
    }
  }

  const handleGenerate = async () => {
    if (!selectedStyle) return setError("Please select a style")
    if (!topic) return setError("Please enter a topic")

    setIsGenerating(true)
    setGeneratedArticle("")
    setGenerationStatus("Starting...")
    setError(null)

    // Request notification permission if needed
    if ("Notification" in window && Notification.permission === "default") {
      try {
        await Notification.requestPermission()
      } catch (err) {
        console.warn("Could not request notification permission", err)
      }
    }

    try {
      const res = await fetch(`${API_BASE}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic,
          word_count: wordCount,
          style_name: selectedStyle,
          target_model: targetModel,
          imitation_model: imitationModel,
          api_key: apiKey || null
        })
      })

      if (!res.ok) {
        const data = await res.json()
        throw new Error(data.detail || "Generation failed")
      }

      // Handle streaming response
      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        // Process all complete lines
        buffer = lines.pop() // Keep incomplete line in buffer

        for (const line of lines) {
          if (!line.trim()) continue
          try {
            const update = JSON.parse(line)
            if (update.status) setGenerationStatus(update.status)
            if (update.article) {
              setGeneratedArticle(update.article)
            }
            if (update.report) {
              setGenerationReport(update.report)
            }
          } catch (e) {
            console.error("Failed to parse stream line", line, e)
          }
        }
      }

      // Success Notification
      setToast({ message: "Article generated successfully!", type: 'success' })

      if ("Notification" in window && Notification.permission === "granted") {
        new Notification("Article Ready", {
          body: "Your article generation is complete.",
          icon: "/copy-writing.svg"
        })
      }

    } catch (err) {
      console.error(err)
      setError(err.message)
    } finally {
      setIsGenerating(false)
      setGenerationStatus("")
    }
  }

  return (
    <div>
      <h1 className="flex-row" style={{ justifyContent: 'center', marginBottom: '2rem' }}>
        <Sparkles color="#f472b6" size={40} style={{ marginRight: 10 }} />
        Style Writer
      </h1>

      <div className="flex-col" style={{ gap: '2rem' }}>
        <PromptEditor />

        {/* Row 1: Settings */}
        <div className="grid-2">
          <WriterSettings
            styles={styles}
            selectedStyle={selectedStyle}
            setSelectedStyle={setSelectedStyle}
            wordCount={wordCount}
            setWordCount={setWordCount}
            topic={topic}
            setTopic={setTopic}
            onUploadSamples={handleUploadSamples}
            isUploading={isUploading}
          />

          <div className="flex-col" style={{ justifyContent: 'space-between' }}>
            <ModelSettings
              apiKey={apiKey}
              setApiKey={setApiKey}
              targetModel={targetModel}
              setTargetModel={setTargetModel}
              imitationModel={imitationModel}
              setImitationModel={setImitationModel}
            />

            <button
              onClick={handleGenerate}
              disabled={isGenerating || !selectedStyle || !topic}
              style={{ fontSize: '1.2rem', padding: '1rem', marginTop: 'auto' }}
            >
              {isGenerating ? <div className="flex-row" style={{ justifyContent: 'center' }}><span className="spinner" /> {generationStatus}</div> : "✨ Generate Article"}
            </button>
          </div>
        </div>

        {/* Row 2: Output */}
        <div className="grid-2" style={{ alignItems: 'stretch' }}>
          <div>
            <GuidelinesDisplay styleData={styleData} isLoading={isGenerating} />
          </div>
          <div>
            <ArticleDisplay article={generatedArticle} report={generationReport} isLoading={isGenerating} error={error} status={generationStatus} />
          </div>
        </div>
      </div>

      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      )}
    </div>
  )
}

export default App
