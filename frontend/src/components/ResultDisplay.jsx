import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Copy, Check, FileText, Activity } from 'lucide-react';

const CopyButton = ({ text }) => {
    const [copied, setCopied] = React.useState(false);
    const handleCopy = () => {
        navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    return (
        <button className="secondary" onClick={handleCopy} style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }}>
            {copied ? <div className="flex-row" style={{ gap: 4 }}><Check size={14} /> Copied</div> : <div className="flex-row" style={{ gap: 4 }}><Copy size={14} /> Copy</div>}
        </button>
    );
};

export const GuidelinesDisplay = ({ styleData, isLoading }) => {
    if (isLoading && !styleData) return null;

    if (!styleData) return (
        <div className="card" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#52525b' }}>
            <p>Select a style to view guidelines</p>
        </div>
    );

    return (
        <div className="card" style={{ height: '100%' }}>
            <h3>Derived Style Guidelines</h3>

            <h4 style={{ marginTop: '1.5rem', color: 'var(--accent-color)' }}>Rules</h4>
            <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: 8, fontSize: '0.9rem', marginBottom: '1rem' }}>
                <pre style={{ whiteSpace: 'pre-wrap', margin: 0 }}>{styleData.rules}</pre>
            </div>

            <h4 style={{ color: 'var(--accent-color)' }}>Anchors</h4>
            <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: 8, fontSize: '0.9rem', maxHeight: '400px', overflowY: 'auto' }}>
                <pre style={{ whiteSpace: 'pre-wrap', margin: 0 }}>{styleData.anchors}</pre>
            </div>
        </div>
    );
};

export const ArticleDisplay = ({ article, report, isLoading, error, status }) => {
    const [activeTab, setActiveTab] = useState('article'); // 'article' or 'report'

    if (isLoading && !status && !article) {
        return (
            <div className="card" style={{ textAlign: 'center', padding: '3rem', height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center' }}>
                <div className="spinner" style={{ width: 40, height: 40 }} />
                <p style={{ marginTop: '1rem', color: '#a1a1aa' }}>Initializing...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="card" style={{ borderColor: '#ef4444', backgroundColor: 'rgba(239, 68, 68, 0.1)', height: '100%' }}>
                <h3 style={{ color: '#ef4444' }}>Error</h3>
                <p>{error}</p>
            </div>
        )
    }

    if (!article && !isLoading) return (
        <div className="card" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#52525b' }}>
            <p>Generated article will appear here</p>
        </div>
    );

    return (
        <div className="card" style={{ height: '100%' }}>
            <div className="flex-row" style={{ justifyContent: 'space-between', marginBottom: '1rem', borderBottom: '1px solid rgba(255,255,255,0.1)', paddingBottom: '0.5rem' }}>
                <div className="flex-row" style={{ gap: '1rem' }}>
                    <button
                        onClick={() => setActiveTab('article')}
                        style={{
                            background: activeTab === 'article' ? 'var(--accent-color)' : 'transparent',
                            border: 'none',
                            color: activeTab === 'article' ? 'white' : '#a1a1aa',
                            cursor: 'pointer',
                            padding: '0.5rem 1rem',
                            borderRadius: '6px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '6px'
                        }}
                    >
                        <FileText size={16} /> Generated Article
                    </button>

                    {report && (
                        <button
                            onClick={() => setActiveTab('report')}
                            style={{
                                background: activeTab === 'report' ? 'var(--accent-color)' : 'transparent',
                                border: 'none',
                                color: activeTab === 'report' ? 'white' : '#a1a1aa',
                                cursor: 'pointer',
                                padding: '0.5rem 1rem',
                                borderRadius: '6px',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '6px'
                            }}
                        >
                            <Activity size={16} /> Process Log
                        </button>
                    )}
                </div>

                <div className="flex-row">
                    {isLoading && status && (
                        <div className="badge" style={{ background: 'var(--accent-color)', color: 'white', marginBottom: 0, display: 'flex', alignItems: 'center' }}>
                            <span className="spinner" style={{ width: 12, height: 12, borderWidth: 1, marginRight: 6 }} />
                            {status}
                        </div>
                    )}
                    {article && !isLoading && activeTab === 'article' && <CopyButton text={article} />}
                    {report && !isLoading && activeTab === 'report' && <CopyButton text={report} />}
                </div>
            </div>

            <div style={{ color: '#e4e4e7' }}>
                {activeTab === 'article' ? (
                    !article && isLoading ? (
                        <div style={{ height: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#a1a1aa' }}>
                            <p>Thinking...</p>
                        </div>
                    ) : (
                        <ReactMarkdown>{article}</ReactMarkdown>
                    )
                ) : (
                    <div style={{ fontSize: '0.9rem', color: '#d4d4d8' }}>
                        <ReactMarkdown>{report}</ReactMarkdown>
                    </div>
                )}
            </div>
        </div>
    );
};
