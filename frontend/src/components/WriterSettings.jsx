import React, { useRef } from 'react';
import { Upload, FileText, Type } from 'lucide-react';

const WriterSettings = ({
  styles,
  selectedStyle,
  setSelectedStyle,
  wordCount,
  setWordCount,
  topic,
  setTopic,
  onUploadSamples,
  isUploading
}) => {
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      const name = prompt("Enter a name for this new style:");
      if (name) {
        onUploadSamples(name, Array.from(e.target.files));
      }
      e.target.value = null; // reset
    }
  };

  return (
    <div className="card">
      <div className="flex-row" style={{ justifyContent: 'space-between', marginBottom: '1rem' }}>
        <h2 style={{ fontSize: '1.5rem', margin: 0 }}>Writer Settings</h2>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button
            className="secondary"
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
            title="Upload .txt samples to create a new style"
          >
            {isUploading ? <span className="spinner" style={{ width: 14, height: 14, borderWidth: 1 }} /> : <Upload size={16} />}
            &nbsp;New Style
          </button>
          <input
            type="file"
            multiple
            accept=".txt"
            ref={fileInputRef}
            style={{ display: 'none' }}
            onChange={handleFileChange}
          />
        </div>
      </div>

      <div className="flex-col">
        <div className="grid-2">
          <div>
            <label>Writing Style</label>
            <select
              value={selectedStyle}
              onChange={(e) => setSelectedStyle(e.target.value)}
            >
              <option value="">-- Select a Style --</option>
              {styles.map(s => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

          <div>
            <label>Target Word Count</label>
            <input
              type="number"
              min="10"
              max="10000"
              step="10"
              value={wordCount}
              onChange={(e) => setWordCount(Number(e.target.value))}
            />
          </div>
        </div>

        <label>Topic / Content Description</label>
        <textarea
          rows={4}
          placeholder="Describe what you want to write about..."
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
        />
      </div>
    </div>
  );
};

export default WriterSettings;
