import React, { useState, useEffect } from 'react';
import { Save, RotateCcw, ChevronDown, ChevronUp, Edit } from 'lucide-react';

const API_BASE = "http://localhost:8000";

const PROMPT_LABELS = {
    "style_rules_extraction": "Style Extraction Prompt",
    "anchor_extraction": "Anchor Extraction Prompt",
    "anti_ai_guidelines": "Anti-AI Guidelines",
    "drafting_prompt": "Drafting Prompt",
    "critique_prompt": "Critic Prompt",
    "refinement_prompt": "Refinement Prompt"
};

const PromptEditor = () => {
    const [isOpen, setIsOpen] = useState(false);
    const [prompts, setPrompts] = useState({});
    const [isLoading, setIsLoading] = useState(false);
    const [message, setMessage] = useState(null);

    useEffect(() => {
        if (isOpen) {
            loadPrompts();
        }
    }, [isOpen]);

    const loadPrompts = async () => {
        setIsLoading(true);
        try {
            const res = await fetch(`${API_BASE}/prompts`);
            const data = await res.json();
            setPrompts(data);
        } catch (err) {
            console.error("Failed to load prompts", err);
        } finally {
            setIsLoading(false);
        }
    };

    const handleSave = async () => {
        setIsLoading(true);
        try {
            const res = await fetch(`${API_BASE}/prompts`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompts })
            });
            await res.json();
            setMessage("Prompts saved successfully!");
            setTimeout(() => setMessage(null), 3000);
        } catch (err) {
            setMessage("Failed to save prompts.");
        } finally {
            setIsLoading(false);
        }
    };

    const handleReset = async () => {
        if (!confirm("Are you sure you want to reset all prompts to defaults?")) return;

        setIsLoading(true);
        try {
            const res = await fetch(`${API_BASE}/prompts/reset`, { method: 'POST' });
            const data = await res.json();
            setPrompts(data.prompts);
            setMessage("Prompts reset to defaults.");
            setTimeout(() => setMessage(null), 3000);
        } catch (err) {
            setMessage("Failed to reset prompts.");
        } finally {
            setIsLoading(false);
        }
    };

    const handleChange = (key, value) => {
        setPrompts(prev => ({ ...prev, [key]: value }));
    };

    return (
        <div style={{ marginBottom: '2rem', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', overflow: 'hidden' }}>
            <div
                onClick={() => setIsOpen(!isOpen)}
                style={{
                    background: 'rgba(30, 30, 35, 0.95)',
                    padding: '1rem',
                    cursor: 'pointer',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center'
                }}
            >
                <div className="flex-row" style={{ gap: '0.5rem' }}>
                    <Edit size={18} color="var(--accent-color)" />
                    <span style={{ fontWeight: 600 }}>System Prompts Configuration</span>
                </div>
                {isOpen ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
            </div>

            {isOpen && (
                <div style={{ background: 'rgba(0,0,0,0.2)', padding: '1.5rem' }}>
                    {isLoading && !prompts.style_rules_extraction ? (
                        <div className="spinner" />
                    ) : (
                        <div className="flex-col" style={{ gap: '1.5rem' }}>
                            {Object.entries(prompts).map(([key, value]) => (
                                <div key={key}>
                                    <label style={{ display: 'block', marginBottom: '0.5rem', color: '#e4e4e7', fontSize: '0.9rem' }}>
                                        {PROMPT_LABELS[key] || key}
                                    </label>
                                    <textarea
                                        value={value}
                                        onChange={(e) => handleChange(key, e.target.value)}
                                        rows={6}
                                        style={{
                                            width: '100%',
                                            background: 'rgba(0,0,0,0.3)',
                                            border: '1px solid rgba(255,255,255,0.1)',
                                            color: '#e4e4e7',
                                            padding: '0.8rem',
                                            borderRadius: '6px',
                                            fontFamily: 'monospace',
                                            fontSize: '0.85rem',
                                            resize: 'vertical'
                                        }}
                                    />
                                </div>
                            ))}

                            <div className="flex-row" style={{ marginTop: '1rem', justifyContent: 'flex-end', gap: '1rem' }}>
                                {message && <span style={{ color: '#4ade80', fontSize: '0.9rem' }}>{message}</span>}

                                <button
                                    className="secondary"
                                    onClick={handleReset}
                                    style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
                                >
                                    <RotateCcw size={16} /> Reset Defaults
                                </button>

                                <button
                                    onClick={handleSave}
                                    style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
                                >
                                    <Save size={16} /> Save Changes
                                </button>
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

export default PromptEditor;
