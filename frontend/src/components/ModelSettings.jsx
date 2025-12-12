import React from 'react';
import { Key, Cpu } from 'lucide-react';

const ModelSettings = ({
    apiKey,
    setApiKey,
    targetModel,
    setTargetModel,
    imitationModel,
    setImitationModel
}) => {
    const models = [
        "qwen/qwen3-32b",
        "meta-llama/llama-4-maverick-17b-128e-instruct",
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "moonshotai/kimi-k2-instruct-0905"
    ];

    return (
        <div className="card">
            <div className="flex-row" style={{ marginBottom: '1rem' }}>
                <Cpu size={20} style={{ color: 'var(--accent-color)' }} />
                <h2 style={{ fontSize: '1.2rem', margin: 0 }}>Model Configuration</h2>
            </div>

            <div className="flex-col">
                <label>Groq API Key</label>
                <div className="flex-row">
                    <Key size={16} />
                    <input
                        type="password"
                        placeholder="gsk_... (Leave empty to use server .env)"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                    />
                </div>

                <div className="grid-2">
                    <div>
                        <label>Style Derivation Model</label>
                        <select
                            value={imitationModel}
                            onChange={(e) => setImitationModel(e.target.value)}
                        >
                            {models.map(m => <option key={m} value={m}>{m}</option>)}
                        </select>
                    </div>
                    <div>
                        <label>Writing Model</label>
                        <select
                            value={targetModel}
                            onChange={(e) => setTargetModel(e.target.value)}
                        >
                            {models.map(m => <option key={m} value={m}>{m}</option>)}
                        </select>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ModelSettings;
